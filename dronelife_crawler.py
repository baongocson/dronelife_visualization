#!/usr/bin/env python3
"""
DRONELIFE Dataset Crawler & Processor (WordPress REST API v2)
Research Topic: Trend Analysis of Drone Applications in Transportation and Logistics

Key Principles:
- Official WordPress REST API JSON only (/wp-json/wp/v2/); no HTML scraping.
- Original English language preserved across all fields and mapped labels.
- No personal data collected (_fields omits author/yoast_head; any inline emails redacted).
- Strict sequential rate limiting, exponential backoff on 429/5xx (max 3 retries),
  immediate halt on 401/403/CAPTCHA, checkpointing for resumable execution, and full CSV logging.
- Evidence-based metric extraction only (zero hallucination or unit guessing).
"""

import argparse
import csv
import datetime as dt
import html
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Set, Tuple

API_BASE = "https://dronelife.com/wp-json/wp/v2"
USER_AGENT = "AcademicResearchCollector/2.0 (DataVisualizationProject; +https://dronelife.com/wp-json/)"

# Request only non-personal fields from the WordPress REST API
POST_API_FIELDS = (
    "id,date_gmt,modified_gmt,slug,status,type,link,title,excerpt,content,categories,class_list"
)
CATEGORY_API_FIELDS = "id,name,slug,parent,count,link,description"

# Purely editorial / layout / author-column category slugs (not specific drone application domains)
GENERIC_EDITORIAL_SLUGS: Set[str] = {
    "recent-posts",
    "drone-news-feeds",
    "drone-news",
    "drones-in-the-news",
    "applications",
    "industries",
    "featured",
    "feature-1",
    "featured-homepage",
    "highlighted",
    "dronelife-exclusive",
    "uncategorized",
    "commentary",
    "sponsored-content",
    "guest-posts",
    "podcast",
    "top-5",
    "meet-the-players",
    "dawn-of-drones",
    "video",
    "video-amazing-footage",
    "video-news-reports",
    "video-helpful-hints",
    "before-you-buy-a-drone",
    "ready-to-fly",
    "insights-into-the-drone-industrys-companies-people-and-products",
    "guest-contribution-from-mike-winn-ceo-dronedeploy",
    "jonathan-evans",
    "sebastian-barbiarz",
}

# English Research Domain Taxonomy: (domain_name, category_slugs, tag_slugs)
DOMAIN_RULES: List[Tuple[str, Set[str], Set[str]]] = [
    (
        "Delivery & Logistics",
        {
            "delivery",
            "delivery-2",
            "logistics",
            "cargo",
            "supply-chains",
            "medical-delivery",
            "heavy-lift",
            "walmart",
        },
        {
            "drone-delivery",
            "commercial-drone-delivery",
            "cargo-drones",
            "cargo-drone",
            "last-mile-delivery",
            "medical-drone-delivery",
            "package-delivery",
            "retail-drone-delivery",
            "residential-drone-delivery",
            "drone-logistics",
            "food-delivery",
            "zipline",
            "wing",
            "amazon-prime-air",
        },
    ),
    (
        "Traffic & Airspace Management (UTM/AAM)",
        {
            "transportation",
            "utm",
            "urban-air-mobility",
            "advanced-air-mobility",
            "air-taxi",
            "evtol",
            "passenger",
            "ports",
            "autonomous-cars",
            "smart-cities",
            "atc",
            "remote-id",
            "airmap",
            "honda-self-driving-car",
            "honda-concept-car",
            "ces-honda",
        },
        {
            "traffic-monitoring",
            "traffic-management",
            "utm",
            "unmanned-traffic-management",
            "urban-air-mobility",
            "advanced-air-mobility",
            "airspace-integration",
            "airspace-management",
            "highway-monitoring",
            "department-of-transportation",
            "usdot",
            "evtol",
            "air-taxi",
            "remote-id",
        },
    ),
    (
        "Surveying, Mapping & Infrastructure Inspection",
        {
            "surveying",
            "featured-surveying",
            "survey",
            "mapping",
            "mapping-technology",
            "lidar",
            "photogrammetry",
            "scanning",
            "digital-twins",
            "inspection",
            "inspection-applications",
            "infrastructure",
            "construction",
            "mining-and-aggregates",
            "mining-and-construction",
            "mining",
            "featured-mining",
            "utilities",
            "energy",
            "energ",
        },
        {
            "land-surveying",
            "drone-mapping",
            "drone-surveying",
            "lidar",
            "photogrammetry",
            "3d-mapping",
            "topographic-mapping",
            "gis",
            "digital-twin",
            "digital-twins",
            "infrastructure-inspection",
            "bridge-inspection",
            "drone-inspection",
            "utility-inspection",
            "pipeline-inspection",
        },
    ),
    (
        "Search, Rescue & Public Safety",
        {
            "search-and-rescue",
            "rescue",
            "emergency-response",
            "disaster-response",
            "first-responder",
            "dfr",
            "dispatch",
            "fire-and-police",
            "firefighter",
            "fire",
            "wildfire",
            "public-safety",
            "public-safety-2",
            "law-enforcement",
            "police",
        },
        {
            "search-and-rescue",
            "disaster-relief",
            "disaster-response",
            "emergency-response",
            "public-safety-drones",
            "public-safety",
            "drone-as-first-responder",
            "dfr",
            "first-responders",
            "firefighting-drones",
            "law-enforcement-drones",
        },
    ),
    (
        "Market Trends, Business & Regulation",
        {
            "business-and-finance",
            "featured-business",
            "corporate-news",
            "netcapital",
            "droneii",
            "drone-manufacturing",
            "services",
            "europe-drone-industry",
            "european-union",
            "japan-drone-industry",
            "japan-drone-news",
            "uk-drone-industry",
            "uk-drone-space",
            "canadian-drone-industry",
            "india-drone-industry",
            "india-drone-news",
            "australian-drone-industry",
            "korea-drone-industry",
            "legal",
            "faa",
            "featured-faa-and-regulations",
            "selected-faa-and-regulations",
            "policy",
            "regulation",
            "state-policy",
            "state-legislation",
            "state-government",
            "congress",
            "white-house",
            "bvlos",
        },
        {
            "drone-market",
            "drone-industry",
            "drone-industry-growth",
            "market-report",
            "2026-drone-trends",
            "drone-trends",
            "drone-funding",
            "drone-investment",
            "drone-acquisitions",
            "drone-regulations",
            "drone-laws",
            "faa",
            "bvlos",
            "part-107",
            "part-108",
            "part-135",
        },
    ),
    (
        "Agriculture & Environment",
        {
            "agriculture",
            "featured-agriculture",
            "selected-agriculture",
            "farming-drones",
            "sprayer-drones",
            "conservation",
            "environmental-research",
            "environmental-science",
            "ecology",
            "weather",
            "ocean",
            "oceans",
            "arctic",
        },
        {
            "agricultural-drones",
            "precision-agriculture",
            "crop-spraying-drones",
            "environmental-monitoring",
        },
    ),
    (
        "Healthcare & Medical",
        {"healthcare", "medical", "pharmaceutical", "coronavirus"},
        {"medical-drones", "healthcare-drones"},
    ),
    (
        "Defense, Security & Dual-Use",
        {
            "defense",
            "defense-2",
            "military",
            "dual-use",
            "c-uas",
            "anti-drone-technology",
            "security",
            "drone-security",
            "safety-and-security",
            "featured-safety-and-security",
            "selected-safety-and-security",
            "blue-uas",
            "ndaa-compliant",
            "us-government",
            "dhs",
            "dcma",
            "ukraine-drones",
        },
        {"counter-uas", "c-uas", "defense-technology", "military-drones"},
    ),
    (
        "Technology & Drone Hardware",
        {
            "droneproducts",
            "featured-products",
            "selected-products",
            "technology",
            "drone-technology",
            "indian-drone-technology",
            "vtol",
            "vtol-droneproducts",
            "fixed-wing",
            "multi-rotor",
            "hybrid",
            "hybrid-powertrains",
            "tethered-drone",
            "underwater-drones",
            "seadrones",
            "robots",
            "sensors",
            "sensors-2",
            "teax",
            "imaging",
            "thermal-imaging",
            "cameras",
            "8k",
            "fpv",
            "pov-drones",
            "ai",
            "artificial-intelligence",
            "autonomous",
            "battery-technology",
            "propulsion-systems",
            "brushless-motors",
            "drone-parts",
            "launch-technology",
            "launching",
            "drone-swarms",
            "drone-fleets",
            "fleet-management",
            "long-range",
            "gnss-technology",
            "gnss-antennas",
            "satellite-technology",
            "radar",
            "networking",
            "communications",
            "connectivity",
            "cellular-networks",
            "software",
            "data-analytics",
            "testing",
            "dji",
            "juida",
        },
        {"drone-technology", "drone-flight-endurance", "drone-batteries"},
    ),
    (
        "Media, Education & Other Applications",
        {
            "entertainment",
            "media",
            "journalism",
            "photography",
            "film-drones",
            "drone-shows",
            "drone-shows-2",
            "expos-and-drone-shows",
            "drone-racing",
            "drone-contests",
            "recreation",
            "outdoors",
            "hunting",
            "world-cup",
            "enthusiasts",
            "featured-enthusiasts",
            "selected-enthusiasts",
            "education",
            "education-2",
            "training",
            "research",
            "real-estate",
            "featured-real-estate",
            "selected-real-estate",
            "insurance",
            "telecommuniocations",
            "chemical",
            "auto",
            "aerospace",
        },
        set(),
    ),
]

# CSV Schemas (Section 4)
CATEGORIES_COLUMNS = [
    "category_id",
    "category_name",
    "category_slug",
    "parent_id",
    "post_count_reported",
    "mapped_research_domain",
]

ARTICLES_COLUMNS = [
    "post_id",
    "url",
    "title",
    "published_date_utc",
    "published_year",
    "published_month",
    "modified_date_utc",
    "categories_all",
    "category_slugs_all",
    "application_categories",
    "parent_categories",
    "tags",
    "research_domains",
    "is_delivery_cargo",
    "is_traffic_utm",
    "is_surveying_mapping",
    "is_rescue_safety",
    "is_market_trend",
    "deployment_stage",
    "payload_mentioned",
    "flight_range_mentioned",
    "delivery_or_flight_time_mentioned",
    "operating_cost_mentioned",
    "excerpt_text",
    "word_count",
    "collected_at",
]

METRICS_COLUMNS = [
    "metric_id",
    "post_id",
    "metric_type",
    "value_original",
    "unit_original",
    "normalized_value",
    "normalized_unit",
    "evidence_text",
    "extraction_method",
    "confidence",
]

CRAWL_LOG_COLUMNS = [
    "log_id",
    "timestamp_utc",
    "phase",
    "endpoint_url",
    "page",
    "http_status",
    "attempt",
    "items_returned",
    "elapsed_ms",
    "status",
    "message",
]

RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Strip trailing "Read more:" / related-articles blocks before extracting metrics so links to other articles do not pollute post metrics
RE_RELATED_FOOTER = re.compile(
    r"<(?:p|h[2-6]|div)[^>]*>\s*(?:<[^>]+>\s*)*(?:Read\s+more|Related\s+posts?|See\s+also)\s*:?\s*(?:</[^>]+>\s*)*</(?:p|h[2-6]|div)>.*$",
    re.IGNORECASE | re.DOTALL,
)

# Number token: supports integers, decimals, comma thousands (e.g. 1,500 or 4.5),
# explicit ranges (e.g. 15-30 or 15 to 30), and AP-style English number words (one..ten)
WORD_TO_NUM: Dict[str, float] = {
    "one": 1.0,
    "two": 2.0,
    "three": 3.0,
    "four": 4.0,
    "five": 5.0,
    "six": 6.0,
    "seven": 7.0,
    "eight": 8.0,
    "nine": 9.0,
    "ten": 10.0,
}
DIGIT_NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
NUM_PAT = rf"(?:{DIGIT_NUM}(?:\s*(?:-|–|to)\s*{DIGIT_NUM})?|one|two|three|four|five|six|seven|eight|nine|ten)"

# Contextual Metric Regexes (with value & unit capture groups)
# 1. Payload: requires explicit payload/cargo/carrying/lifting context (avoids FAA 55-lb MTOW limit false positives)
RE_PAYLOAD_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (
        re.compile(
            rf"\b(?:max(?:imum)?\s+payload(?:\s+capacity)?(?:\s+of)?|payload\s+capacity(?:\s+of)?|payloads?\s+(?:weighing|of)|"
            rf"deliver(?:s|ing)?\s+payloads?(?:\s+weighing|\s+of)?|"
            rf"carry(?:ing)?(?:\s+(?:a\s+)?payloads?(?:\s+weighing|\s+of)?|\s+cargo(?:\s+weighing|\s+of)?|\s+packages?(?:\s+weighing|\s+of)?)?|"
            rf"lift(?:ing)?\s+capacity\s+of)"
            rf"(?:\s+(?:up\s+to|more\s+than|over|approximately|about|around))?"
            rf"\s+({NUM_PAT})\s*(kilograms?|kg|grams?|g|pounds?|lbs?|lb|ounces?|oz|metric\s+tons?|tonnes?)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
    (
        re.compile(
            rf"\btransport(?:s|ing)?(?:\s+(?:up\s+to|more\s+than|over|approximately|about|around))?"
            rf"\s+({NUM_PAT})\s*(kilograms?|kg|grams?|g|pounds?|lbs?|lb|metric\s+tons?|tonnes?)\s+of\s+(?:cargo|payload|supplies|packages?)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
    (
        re.compile(
            rf"\b({NUM_PAT})\s*(?:-|\s+)(kilograms?|kg|grams?|g|pounds?|lbs?|lb|ounces?|oz|metric\s+tons?|tonnes?)"
            rf"\s+(?:max(?:imum)?\s+)?(?:payload|cargo\s+capacity|cargo\s+load|lifting\s+capacity)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
]

# 2. Flight Range: requires explicit flight range / operational radius / flying distance context;
#    excludes speed (/h, per hour, mph), radar detection range, spectral wavelength (nm), and radio/video transmission link range.
RE_RANGE_EXC_CONTEXT = re.compile(
    r"\b(?:detection|instrumented|radar|jamming|tracking|spectral|wavelength|dynamic|temperature|frequency|transmission|video\s+transmission|ocusync|lightbridge)\s+(?:system|range)?\b",
    re.IGNORECASE,
)
RE_RANGE_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (
        re.compile(
            rf"\b(?:max(?:imum)?\s+(?:flight\s+)?range\s+(?:of|exceeding)|flight\s+range\s+(?:of|exceeding)|"
            rf"operational\s+range\s+(?:of|exceeding)|tactical\s+range\s+of|delivery\s+range\s+of|"
            rf"(?:delivery|service|operating|operational)\s+radius\s+of|"
            rf"observation\s+flight\s+range\s+of|range\s+(?:of|exceeding)|"
            rf"flying\s+distances?\s+of|fly\s+distances?\s+of|over\s+distances?\s+of)"
            rf"(?:\s+(?:up\s+to|over|more\s+than|approximately|about|around))?"
            rf"\s+({NUM_PAT})\s*(kilometers?|kilometres?|km|miles?|nautical\s+miles?)\b"
            rf"(?!\s*(?:per\s+hour|/h|/hr|ph\b|squared|sq\b))",
            re.IGNORECASE,
        ),
        "high",
    ),
    (
        re.compile(
            rf"\b({NUM_PAT})\s*(?:-|\s+)(kilometer|kilometre|km|mile|nautical\s+mile)s?"
            rf"\s+(?:flight\s+range|operational\s+range|tactical\s+range|delivery\s+range|delivery\s+radius|service\s+radius|operating\s+radius)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
]

# 3. Flight Time / Endurance
RE_FLIGHT_TIME_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (
        re.compile(
            rf"\b(?:max(?:imum)?\s+flight\s+time\s+of|flight\s+time\s+of|"
            rf"flight\s+endurance\s+of|endurance\s+of|"
            rf"stay\s+airborne\s+for|fly\s+continuously\s+for|hover\s+time\s+of)"
            rf"(?:\s+(?:up\s+to|over|more\s+than|approximately|about|around))?"
            rf"\s+({NUM_PAT})\s*(minutes?|mins?|hours?|hrs?)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
    (
        re.compile(
            rf"\b({NUM_PAT})\s*(?:-|\s+)(minutes?|mins?|hours?|hrs?)"
            rf"\s+(?:of\s+(?:continuous\s+)?)?(?:max(?:imum)?\s+)?(?:flight\s+time|flight\s+endurance|hover\s+time)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
]

# 4. Delivery Time (physical drone package/medical/order delivery; excludes software/report/project deliverable turnaround)
RE_DELIVERY_EXC_CONTEXT = re.compile(
    r"\b(?:custom\s+reports?|project\s+delivery|generated\s+maps|data\s+delivery|software)\b",
    re.IGNORECASE,
)
RE_DELIVERY_TIME_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (
        re.compile(
            rf"\b(?:deliver(?:ed|ing|ies|y)?\s+(?:packages?\s+|orders?\s+|items?\s+|supplies\s+|medications?\s+|goods\s+)?"
            rf"(?:in|within)|(?:orders?|packages?|deliveries)\s+(?:can\s+)?arrive\s+by\s+drone\s+(?:in|within)|"
            rf"(?:average|median|order-to-delivery)\s+(?:order-to-)?delivery\s+time\s+of|delivery\s+times?\s+of)"
            rf"(?:\s+(?:under|less\s+than|as\s+little\s+as|just|about|around|approximately))?"
            rf"\s+({NUM_PAT})\s*(minutes?|mins?|hours?|hrs?)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
    (
        re.compile(
            rf"\b({NUM_PAT})\s*(?:-|\s+)(minute|min|hour|hr)s?"
            rf"\s+(?:drone\s+)?(?:delivery\s+time|delivery\s+window)\b",
            re.IGNORECASE,
        ),
        "high",
    ),
]

# 5. Operating Cost (strictly drone operational / unit delivery / flight-hour / per-mile inspection cost;
#    excludes crewed helicopter comparison figures, pilot training tuition, repair labor rates, and M&A/grants)
COST_NUM_PAT = rf"(?:{DIGIT_NUM}(?:\s*(?:-|–|to)\s*\$?\s*{DIGIT_NUM})?|one|two|three|four|five|six|seven|eight|nine|ten)"
RE_COST_EXC_CONTEXT = re.compile(
    r"\b(?:training\s+sessions?|labor\s+rate|repairs?\b|on-demand\s+insurance|^between\s+\$\d+)",
    re.IGNORECASE,
)
RE_OPERATING_COST_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (
        re.compile(
            rf"\b(?:drone(?:-based)?\s+(?:inspection|delivery|operating|operational)\s+costs?(?:\s+of|\s+closer\s+to|\s+at)?|"
            rf"operating\s+costs?\s+(?:of|at)|operational\s+costs?,?\s*\(?|"
            rf"(?:drone\s+)?deliver(?:y|ies)\s+[^.;:\n]{{0,45}}?(?:expensive,?\s*|pay\s+|pricing\s+the\s+service\s+at\s+|fee\s+of\s+)|"
            rf"yours\s+for\s+just)"
            rf"(?:\s*(?:under|around|about|approximately|roughly))?"
            rf"\s*\$\s*({COST_NUM_PAT})\s*(per\s+(?:flight\s+hour|delivery|flight|mile|kilometer|km|hour|package|order))\b",
            re.IGNORECASE,
        ),
        "high",
    ),
]


class CrawlAccessBlockedError(RuntimeError):
    """Raised on HTTP 401, 403, CAPTCHA, or bot-block response requiring immediate stop."""


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_wp_utc(ts_str: Optional[str]) -> Tuple[str, str, str]:
    """Normalize WordPress GMT timestamp (e.g., 2026-12-23T15:29:34) to ISO-8601 UTC + year + month."""
    if not ts_str:
        return "", "", ""
    s = ts_str.strip()
    if not s or s.startswith("0000"):
        return "", "", ""
    if not s.endswith("Z") and "+" not in s[10:]:
        s_utc = s + "Z"
    else:
        s_utc = s
    try:
        parsed = dt.datetime.fromisoformat(s_utc.replace("Z", "+00:00")).astimezone(dt.timezone.utc)
        return (
            parsed.strftime("%Y-%m-%dT%H:%M:%SZ"),
            str(parsed.year),
            str(parsed.month),
        )
    except ValueError:
        year = s[:4] if len(s) >= 4 and s[:4].isdigit() else ""
        month = str(int(s[5:7])) if len(s) >= 7 and s[5:7].isdigit() else ""
        return s_utc, year, month


def clean_html_to_text(raw_html: Optional[str], strip_related_footer: bool = False) -> str:
    if not raw_html:
        return ""
    src = raw_html
    if strip_related_footer:
        src = RE_RELATED_FOOTER.sub(" ", src)
    text = re.sub(r"<script[^>]*>.*?</script>", " ", src, flags=re.I | re.S)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.I | re.S)
    # Insert sentence break after block tags so paragraphs/list items do not run together
    text = re.sub(r"</(?:p|li|h[1-6]|div|blockquote|tr)>", ". ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = RE_EMAIL.sub("[redacted]", text)
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\.\s*\.", ".", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def sanitize_raw_post(post: Dict[str, Any]) -> Dict[str, Any]:
    """Keep only non-personal original API data needed for source verification."""
    title_raw = ((post.get("title") or {}).get("rendered")) or ""
    excerpt_raw = ((post.get("excerpt") or {}).get("rendered")) or ""
    content_raw = ((post.get("content") or {}).get("rendered")) or ""
    return {
        "id": post.get("id"),
        "date_gmt": post.get("date_gmt"),
        "modified_gmt": post.get("modified_gmt"),
        "slug": post.get("slug"),
        "status": post.get("status"),
        "type": post.get("type"),
        "link": post.get("link"),
        "title_rendered": RE_EMAIL.sub("[redacted]", title_raw),
        "excerpt_rendered": RE_EMAIL.sub("[redacted]", excerpt_raw),
        "content_rendered": RE_EMAIL.sub("[redacted]", content_raw),
        "categories": post.get("categories") or [],
        "class_list": post.get("class_list") or [],
    }


class CrawlLogger:
    def __init__(self, log_csv_path: str):
        self.log_csv_path = log_csv_path
        os.makedirs(os.path.dirname(os.path.abspath(log_csv_path)), exist_ok=True)
        self.next_id = 1
        if os.path.exists(log_csv_path) and os.path.getsize(log_csv_path) > 0:
            with open(log_csv_path, "r", encoding="utf-8", newline="") as f:
                self.next_id = max(1, sum(1 for _ in f))
        else:
            with open(log_csv_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=CRAWL_LOG_COLUMNS)
                writer.writeheader()

    def log(
        self,
        phase: str,
        endpoint_url: str,
        page: Any,
        http_status: Any,
        attempt: int,
        items_returned: int,
        elapsed_ms: int,
        status: str,
        message: str = "",
    ) -> None:
        row = {
            "log_id": self.next_id,
            "timestamp_utc": utc_now_iso(),
            "phase": phase,
            "endpoint_url": endpoint_url,
            "page": page,
            "http_status": http_status,
            "attempt": attempt,
            "items_returned": items_returned,
            "elapsed_ms": elapsed_ms,
            "status": status,
            "message": message,
        }
        self.next_id += 1
        with open(self.log_csv_path, "a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CRAWL_LOG_COLUMNS)
            writer.writerow(row)


class SequentialAPIClient:
    def __init__(self, logger: CrawlLogger, min_delay: float = 3.5, max_retries: int = 3, timeout: int = 30):
        if min_delay < 2.0:
            raise ValueError("min_delay must be >= 2.0 seconds to respect polite access rules.")
        self.logger = logger
        self.min_delay = min_delay
        self.max_retries = max_retries
        self.timeout = timeout
        self.last_req_monotonic = 0.0
        self.total_requests = 0
        self.failed_requests = 0

    def fetch_json(self, url: str, phase: str, page: Any = "") -> Tuple[Any, Dict[str, str]]:
        for attempt in range(1, self.max_retries + 1):
            if self.last_req_monotonic > 0:
                elapsed = time.monotonic() - self.last_req_monotonic
                # Add subtle jitter (0.1 - 0.4s) to avoid robotic burst patterns
                target_wait = self.min_delay + random.uniform(0.1, 0.4)
                if elapsed < target_wait:
                    time.sleep(target_wait - elapsed)

            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "application/json",
                },
            )
            t0 = time.monotonic()
            self.last_req_monotonic = t0
            self.total_requests += 1

            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    elapsed_ms = int((time.monotonic() - t0) * 1000)
                    status_code = resp.status
                    headers = {k.lower(): v for k, v in resp.headers.items()}
                    body_text = resp.read().decode("utf-8", errors="replace")

                    ctype = headers.get("content-type", "").lower()
                    if "application/json" not in ctype:
                        snippet = body_text[:600].lower()
                        if any(w in snippet for w in ("captcha", "cloudflare", "challenge", "access denied")):
                            self.logger.log(
                                phase, url, page, status_code, attempt, 0, elapsed_ms, "stopped",
                                f"Bot challenge/CAPTCHA suspected (Content-Type={ctype})"
                            )
                            raise CrawlAccessBlockedError(
                                f"Bot challenge or non-JSON block detected at {url}. Halting immediately."
                            )

                    data = json.loads(body_text)
                    count = len(data) if isinstance(data, list) else (1 if isinstance(data, dict) else 0)
                    self.logger.log(phase, url, page, status_code, attempt, count, elapsed_ms, "success", "OK")
                    return data, headers

            except urllib.error.HTTPError as e:
                elapsed_ms = int((time.monotonic() - t0) * 1000)
                code = e.code
                err_body = ""
                try:
                    err_body = e.read().decode("utf-8", errors="replace")[:400].lower()
                except Exception:
                    pass

                if code in (401, 403) or any(w in err_body for w in ("captcha", "cloudflare", "challenge")):
                    self.failed_requests += 1
                    self.logger.log(
                        phase, url, page, code, attempt, 0, elapsed_ms, "stopped",
                        f"HTTP {code} authorization/access block. Stopping immediately."
                    )
                    raise CrawlAccessBlockedError(
                        f"HTTP {code} encountered at {url}. Halting per compliance rules."
                    ) from e

                if code == 429 or 500 <= code < 600:
                    if attempt < self.max_retries:
                        retry_hdr = e.headers.get("Retry-After") if e.headers else None
                        backoff = (
                            max(float(retry_hdr), self.min_delay * (2 ** attempt))
                            if (retry_hdr and retry_hdr.isdigit())
                            else self.min_delay * (2 ** attempt) + 3.0
                        )
                        self.logger.log(
                            phase, url, page, code, attempt, 0, elapsed_ms, "retry",
                            f"HTTP {code}; backing off {backoff:.1f}s"
                        )
                        time.sleep(backoff)
                        continue
                    self.failed_requests += 1
                    self.logger.log(
                        phase, url, page, code, attempt, 0, elapsed_ms, "error",
                        f"HTTP {code} persisted after {self.max_retries} attempts"
                    )
                    raise

                self.failed_requests += 1
                self.logger.log(phase, url, page, code, attempt, 0, elapsed_ms, "error", f"HTTP {code}")
                raise

            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                elapsed_ms = int((time.monotonic() - t0) * 1000)
                if attempt < self.max_retries:
                    backoff = self.min_delay * (2 ** attempt) + 3.0
                    self.logger.log(
                        phase, url, page, "NET_ERR", attempt, 0, elapsed_ms, "retry",
                        f"{type(e).__name__}: {e}; backing off {backoff:.1f}s"
                    )
                    time.sleep(backoff)
                    continue
                self.failed_requests += 1
                self.logger.log(
                    phase, url, page, "NET_ERR", attempt, 0, elapsed_ms, "error",
                    f"Failed after {self.max_retries} attempts: {e}"
                )
                raise

        raise RuntimeError(f"Unreachable state fetching {url}")


def map_slug_to_research_domain(slug: str) -> str:
    for domain_name, cat_slugs, _ in DOMAIN_RULES:
        if slug in cat_slugs:
            return domain_name
    return ""


def normalize_numeric_metric(
    metric_type: str, value_orig: str, unit_orig: str
) -> Tuple[Any, str]:
    """
    Convert single unambiguous numeric value + known unit to standard unit.
    Do NOT guess or average ranges (e.g., '15-30') or ambiguous units.
    """
    cleaned_val = value_orig.strip().replace(",", "")
    if cleaned_val.lower() in WORD_TO_NUM:
        num = WORD_TO_NUM[cleaned_val.lower()]
    else:
        # If value is a range (contains '-', '–', or 'to'), keep normalized fields blank rather than inventing a midpoint
        if re.search(r"(?:-|–|\bto\b)", cleaned_val, re.IGNORECASE):
            return "", ""
        try:
            num = float(cleaned_val)
        except ValueError:
            return "", ""

    u = re.sub(r"\s+", " ", unit_orig.strip().lower())

    if metric_type == "payload":
        if u in ("kg", "kilogram", "kilograms"):
            return round(num, 4), "kg"
        if u in ("g", "gram", "grams"):
            return round(num * 0.001, 4), "kg"
        if u in ("lb", "lbs", "pound", "pounds"):
            return round(num * 0.45359237, 4), "kg"
        if u in ("oz", "ounce", "ounces"):
            return round(num * 0.02834952, 4), "kg"
        if u in ("metric ton", "metric tons", "tonne", "tonnes"):
            return round(num * 1000.0, 4), "kg"
        return "", ""

    if metric_type == "flight_range":
        if u in ("km", "kilometer", "kilometers", "kilometre", "kilometres"):
            return round(num, 4), "km"
        if u in ("mile", "miles"):
            return round(num * 1.609344, 4), "km"
        if u in ("nm", "nautical mile", "nautical miles"):
            return round(num * 1.852, 4), "km"
        return "", ""

    if metric_type in ("flight_time", "delivery_time"):
        if u in ("minute", "minutes", "min", "mins"):
            return round(num, 4), "minutes"
        if u in ("hour", "hours", "hr", "hrs"):
            return round(num * 60.0, 4), "minutes"
        return "", ""

    if metric_type == "operating_cost":
        per_match = re.search(r"per\s+(flight\s+hour|delivery|flight|mile|kilometer|km|hour|package|order)", u)
        if per_match:
            basis = per_match.group(1)
            if basis == "kilometer":
                basis = "km"
            elif "flight" in basis and "hour" in basis:
                basis = "hour"
            return round(num, 4), f"USD_per_{basis}"
        if "delivery fee" in u:
            return round(num, 4), "USD_per_delivery"
        return "", ""

    return "", ""


def split_into_sentences(text: str) -> List[str]:
    if not text:
        return []
    # Split on sentence-ending punctuation followed by whitespace and capital/quote/number
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“‘])", text)
    return [p.strip() for p in parts if p and len(p.strip()) >= 12]


def extract_post_metrics(post_id: int, title_text: str, body_text_no_footer: str) -> List[Dict[str, Any]]:
    """
    Extract evidence-backed metrics sentence-by-sentence.
    Avoid duplicate extraction when both metric and imperial equivalents appear in the same sentence
    (e.g. '400 kilograms (882 pounds)').
    """
    sentences = []
    if title_text:
        sentences.append(title_text)
    sentences.extend(split_into_sentences(body_text_no_footer))

    pattern_Registry: List[Tuple[str, List[Tuple[re.Pattern, str]]]] = [
        ("payload", RE_PAYLOAD_PATTERNS),
        ("flight_range", RE_RANGE_PATTERNS),
        ("flight_time", RE_FLIGHT_TIME_PATTERNS),
        ("delivery_time", RE_DELIVERY_TIME_PATTERNS),
        ("operating_cost", RE_OPERATING_COST_PATTERNS),
    ]

    extracted: List[Dict[str, Any]] = []
    seen_keys: Set[Tuple[str, str, str]] = set()
    seq = 1

    for sent in sentences:
        for mtype, pat_list in pattern_Registry:
            if mtype == "flight_range" and RE_RANGE_EXC_CONTEXT.search(sent):
                continue
            if mtype == "delivery_time" and RE_DELIVERY_EXC_CONTEXT.search(sent):
                continue
            if mtype == "operating_cost" and (
                RE_COST_EXC_CONTEXT.search(sent)
                or ("helicopter" in sent.lower() and "drone" not in sent.lower())
            ):
                continue
            matched_in_sentence = False
            for regex, conf in pat_list:
                for m in regex.finditer(sent):
                    val_orig = m.group(1).strip()
                    unit_orig = m.group(2).strip()
                    if mtype == "operating_cost" and not unit_orig.lower().startswith("usd"):
                        unit_orig_full = f"USD {unit_orig}"
                    else:
                        unit_orig_full = unit_orig

                    dedup_key = (mtype, val_orig.lower(), unit_orig_full.lower())
                    if dedup_key in seen_keys:
                        continue
                    seen_keys.add(dedup_key)

                    norm_val, norm_unit = normalize_numeric_metric(mtype, val_orig, unit_orig_full)
                    evidence = sent if len(sent) <= 450 else sent[:447] + "..."

                    extracted.append(
                        {
                            "metric_id": f"M_{post_id}_{seq:02d}",
                            "post_id": post_id,
                            "metric_type": mtype,
                            "value_original": val_orig,
                            "unit_original": unit_orig_full,
                            "normalized_value": norm_val,
                            "normalized_unit": norm_unit,
                            "evidence_text": evidence,
                            "extraction_method": "contextual_sentence_regex_v1",
                            "confidence": conf,
                        }
                    )
                    seq += 1
                    matched_in_sentence = True
                    # One primary measurement per metric_type per sentence avoids double-counting parenthetical conversions
                    break
                if matched_in_sentence:
                    break

    return extracted


def classify_deployment_stage(
    title_text: str, excerpt_text: str, body_lead_text: str, tag_slugs: List[str]
) -> str:
    """
    Rule 4: Distinguish articles about planned/concept projects, pilot/testing, and commercial/operational deployments.
    Uses explicit English textual/tag evidence in title, excerpt, opening paragraphs, and tags; returns '' when general/not applicable.
    """
    lead = f"{title_text}. {excerpt_text}. {body_lead_text[:600]}".lower()
    title_low = title_text.lower()
    tag_set = {t.lower() for t in tag_slugs}

    # 1. Patent / Concept / Pre-commercial preparation / Future plans & R&D proposals
    pre_commercial_cues = [
        r"\bpatent\s+application\b",
        r"\bprepar(?:es|ing)\s+for\s+commercial\s+operations?\b",
        r"\bwill\s+study\s+how\b",
        r"\bto\s+speed\s+up\s+.*\bcommercial\s+deployment\b",
        r"\bplans?\s+to\s+(?:launch|deploy|build|develop|introduce|begin)\b",
        r"\bproject\s+to\s+build\b",
        r"\bgrant\s+program\b",
        r"\bsolicitation\b",
        r"\bprocurement\s+plans?\b",
        r"\bfast[- ]tracks?\s+.*\bprocurement\b",
        r"\bconcept\s+(?:aircraft|drone|vehicle)\b",
        r"\benvisions\s+a\s+full[- ]scale\b",
    ]

    # 2. Explicit Pilot / Flight Testing / Prototype / Trial / Live Demonstration
    pilot_cues = [
        r"\b(?:successfully\s+)?tests?(?:\s+autonomous|\s+drone|\s+bvlos|\s+new|\s+the\s+limits)\b",
        r"\btesting\s+the\s+limits\b",
        r"\bflight\s+tests?\b",
        r"\btest\s+flights?\b",
        r"\bpilot\s+(?:program|project|study|initiative|deployment)\b",
        r"\bfield\s+trials?\b",
        r"\blive[- ]fire\s+competition\b",
        r"\bprototype\s+(?:aircraft|drone|flight|test)\b",
        r"\bdemonstration\s+flights?\b",
        r"\bproof[- ]of[- ]concept\b",
    ]
    if (
        any(re.search(p, lead) for p in pilot_cues)
        or "flight-testing" in tag_set
        or re.search(r"\btest(?:s|ed|ing)\b", title_low)
    ):
        return "pilot_or_testing"

    if any(re.search(p, lead) for p in pre_commercial_cues) or re.search(r"\bpatents?\b", title_low):
        return "planned_or_concept"

    # 3. Explicit Commercial / Active Operational Deployment
    commercial_cues = [
        r"(?<!prepares for )(?<!preparing for )\bcommercial\s+drone\s+(?:deliver(?:y|ies)|operations?|service)\b",
        r"\bapproves\s+commercial\s+drone\b",
        r"\bsupports\s+a\s+commercial\s+contract\b",
        r"\bcommercial\s+(?:launch|deployment|expansion)\b",
        r"\bexpand(?:s|ing)\s+drone\s+delivery\b",
        r"\bbring\s+drone\s+delivery\s+to\s+.*\bcustomers\b",
        r"\bpart\s+135\b",
        r"\bfaa\s+waiver\s+to\s+(?:fly|operate)\b",
        r"\boperational\s+(?:authorization|deployment)\b",
        r"\bwhat\s+people\s+ordered\s+by\s+drone\b",
        r"\bexisting\s+drone\s+delivery\s+operations\b",
        r"\bdeploys\s+uncrewed\b",
        r"\bestablishes\s+the\s+first\s+.*\bnetwork\b",
        r"\bwith\s+[a-z]+\s+county\s+deployment\b",
        r"\bdrone[- ]delivered\s+defibrillator\s+helps\s+save\b",
    ]
    if (
        any(re.search(p, lead) for p in commercial_cues)
        or "commercial-drone-delivery" in tag_set
        or "commercial-drone-operations" in tag_set
    ):
        return "commercial_deployment"

    return ""


def fetch_and_export_categories(
    client: SequentialAPIClient, out_dir: str, force_refresh: bool = False
) -> Dict[int, Dict[str, Any]]:
    cache_path = os.path.join(out_dir, "raw_categories.json")
    csv_path = os.path.join(out_dir, "dronelife_categories.csv")

    categories: Dict[int, Dict[str, Any]] = {}
    if os.path.exists(cache_path) and not force_refresh:
        with open(cache_path, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            categories = {int(k): v for k, v in loaded.items()}
    else:
        page = 1
        while True:
            url = f"{API_BASE}/categories?per_page=100&page={page}&_fields={CATEGORY_API_FIELDS}"
            data, headers = client.fetch_json(url, phase="categories", page=page)
            if not isinstance(data, list) or not data:
                break
            for item in data:
                cid = int(item["id"])
                categories[cid] = {
                    "category_id": cid,
                    "category_name": html.unescape(item.get("name") or "").strip(),
                    "category_slug": (item.get("slug") or "").strip(),
                    "parent_id": int(item.get("parent") or 0),
                    "post_count_reported": int(item.get("count") or 0),
                    "mapped_research_domain": map_slug_to_research_domain((item.get("slug") or "").strip()),
                }
            total_pages = int(headers.get("x-wp-totalpages", "1"))
            if page >= total_pages:
                break
            page += 1

        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(categories, f, ensure_ascii=False, indent=2)

    # Export dronelife_categories.csv preserving exact hierarchy
    sorted_cats = sorted(categories.values(), key=lambda c: (-c["post_count_reported"], c["category_id"]))
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CATEGORIES_COLUMNS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for c in sorted_cats:
            writer.writerow({col: c[col] for col in CATEGORIES_COLUMNS})

    return categories


def process_single_post(
    raw_post: Dict[str, Any],
    categories_map: Dict[int, Dict[str, Any]],
    collected_at_utc: str,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    post_id = int(raw_post["id"])
    url = (raw_post.get("link") or "").strip()
    title_html = ((raw_post.get("title") or {}).get("rendered")) if isinstance(raw_post.get("title"), dict) else (raw_post.get("title_rendered") or "")
    excerpt_html = ((raw_post.get("excerpt") or {}).get("rendered")) if isinstance(raw_post.get("excerpt"), dict) else (raw_post.get("excerpt_rendered") or "")
    content_html = ((raw_post.get("content") or {}).get("rendered")) if isinstance(raw_post.get("content"), dict) else (raw_post.get("content_rendered") or "")

    title_clean = clean_html_to_text(title_html, strip_related_footer=False)
    excerpt_clean = clean_html_to_text(excerpt_html, strip_related_footer=False)
    body_full_clean = clean_html_to_text(content_html, strip_related_footer=False)
    body_no_footer_clean = clean_html_to_text(content_html, strip_related_footer=True)

    pub_utc, pub_year, pub_month = normalize_wp_utc(raw_post.get("date_gmt"))
    mod_utc, _, _ = normalize_wp_utc(raw_post.get("modified_gmt"))

    cat_ids = [int(x) for x in (raw_post.get("categories") or []) if str(x).isdigit()]
    categories_all: List[str] = []
    category_slugs_all: List[str] = []
    application_categories: List[str] = []
    parent_categories: List[str] = []

    for cid in cat_ids:
        cobj = categories_map.get(cid)
        if not cobj:
            continue
        cname = cobj["category_name"]
        cslug = cobj["category_slug"]
        if cname and cname not in categories_all:
            categories_all.append(cname)
        if cslug and cslug not in category_slugs_all:
            category_slugs_all.append(cslug)

        is_generic = (
            cslug in GENERIC_EDITORIAL_SLUGS
            or (
                cslug.startswith("featured-")
                and cslug not in {
                    "featured-surveying",
                    "featured-agriculture",
                    "featured-mining",
                    "featured-real-estate",
                    "featured-business",
                    "featured-faa-and-regulations",
                    "featured-safety-and-security",
                    "featured-products",
                    "featured-enthusiasts",
                }
            )
        )
        if not is_generic and cname not in application_categories:
            application_categories.append(cname)

        pid = cobj["parent_id"]
        if pid and pid in categories_map:
            pname = categories_map[pid]["category_name"]
            if pname and pname not in parent_categories:
                parent_categories.append(pname)

    tag_slugs: List[str] = []
    for cls in (raw_post.get("class_list") or []):
        if isinstance(cls, str) and cls.startswith("tag-"):
            tslug = cls[4:].strip()
            if tslug and tslug not in tag_slugs:
                tag_slugs.append(tslug)

    cat_slug_set = set(category_slugs_all)
    tag_slug_set = set(tag_slugs)

    matched_domains: List[str] = []
    for domain_name, d_cats, d_tags in DOMAIN_RULES:
        if (cat_slug_set & d_cats) or (tag_slug_set & d_tags):
            matched_domains.append(domain_name)

    metrics = extract_post_metrics(post_id, title_clean, body_no_footer_clean)

    def summarize_metrics(types: Set[str]) -> str:
        items = [f"{m['value_original']} {m['unit_original']}" for m in metrics if m["metric_type"] in types]
        return "; ".join(items)

    word_count = len(body_full_clean.split()) if body_full_clean else 0
    deployment_stage = classify_deployment_stage(
        title_clean, excerpt_clean, body_no_footer_clean, tag_slugs
    )

    article_row = {
        "post_id": post_id,
        "url": url,
        "title": title_clean,
        "published_date_utc": pub_utc,
        "published_year": pub_year,
        "published_month": pub_month,
        "modified_date_utc": mod_utc,
        "categories_all": "; ".join(categories_all),
        "category_slugs_all": "; ".join(category_slugs_all),
        "application_categories": "; ".join(application_categories),
        "parent_categories": "; ".join(parent_categories),
        "tags": "; ".join(tag_slugs),
        "research_domains": "; ".join(matched_domains),
        "is_delivery_cargo": int("Delivery & Logistics" in matched_domains),
        "is_traffic_utm": int("Traffic & Airspace Management (UTM/AAM)" in matched_domains),
        "is_surveying_mapping": int("Surveying, Mapping & Infrastructure Inspection" in matched_domains),
        "is_rescue_safety": int("Search, Rescue & Public Safety" in matched_domains),
        "is_market_trend": int("Market Trends, Business & Regulation" in matched_domains),
        "deployment_stage": deployment_stage,
        "payload_mentioned": summarize_metrics({"payload"}),
        "flight_range_mentioned": summarize_metrics({"flight_range"}),
        "delivery_or_flight_time_mentioned": summarize_metrics({"flight_time", "delivery_time"}),
        "operating_cost_mentioned": summarize_metrics({"operating_cost"}),
        "excerpt_text": excerpt_clean,
        "word_count": word_count,
        "collected_at": collected_at_utc,
    }
    return article_row, metrics


def load_raw_checkpoint(raw_jsonl_path: str) -> Tuple[Dict[int, Tuple[Dict[str, Any], str]], Set[int]]:
    """Load previously saved sanitized raw posts and completed page numbers for idempotent resume."""
    posts_by_id: Dict[int, Tuple[Dict[str, Any], str]] = {}
    done_pages: Set[int] = set()
    if not os.path.exists(raw_jsonl_path):
        return posts_by_id, done_pages

    with open(raw_jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("_meta") == "page_done":
                done_pages.add(int(rec["page"]))
            elif "post" in rec and isinstance(rec["post"], dict) and "id" in rec["post"]:
                pid = int(rec["post"]["id"])
                posts_by_id[pid] = (rec["post"], rec.get("collected_at") or utc_now_iso())
    return posts_by_id, done_pages


def export_articles_and_metrics(
    posts_by_id: Dict[int, Tuple[Dict[str, Any], str]],
    categories_map: Dict[int, Dict[str, Any]],
    out_dir: str,
    logger: Optional[CrawlLogger] = None,
) -> Tuple[int, int]:
    articles_by_id: Dict[int, Dict[str, Any]] = {}
    seen_urls: Set[str] = set()
    all_metrics: List[Dict[str, Any]] = []

    # Sort descending by publication date, then post_id
    sorted_items = sorted(
        posts_by_id.values(),
        key=lambda item: ((item[0].get("date_gmt") or ""), int(item[0]["id"])),
        reverse=True,
    )

    for raw_p, collected_ts in sorted_items:
        pid = int(raw_p["id"])
        url = (raw_p.get("link") or "").strip()
        if pid in articles_by_id:
            continue
        if url and url in seen_urls:
            if logger:
                logger.log(
                    "post_transform", url, pid, "DEDUP", 1, 0, 0, "duplicate_url",
                    f"Skipped duplicate URL for post_id={pid}"
                )
            continue
        try:
            art_row, post_metrics = process_single_post(raw_p, categories_map, collected_ts)
            articles_by_id[pid] = art_row
            if url:
                seen_urls.add(url)
            all_metrics.extend(post_metrics)
        except Exception as exc:
            if logger:
                logger.log(
                    "post_transform", url or f"post_id:{pid}", pid, "PARSE_ERR", 1, 0, 0, "error",
                    f"{type(exc).__name__}: {exc}"
                )
            print(f"[ERROR] Post {pid} transform failed: {exc}", file=sys.stderr, flush=True)

    articles_csv = os.path.join(out_dir, "dronelife_articles.csv")
    metrics_csv = os.path.join(out_dir, "dronelife_metrics.csv")

    with open(articles_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ARTICLES_COLUMNS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for row in articles_by_id.values():
            writer.writerow(row)

    with open(metrics_csv, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=METRICS_COLUMNS, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for mrow in all_metrics:
            writer.writerow(mrow)

    return len(articles_by_id), len(all_metrics)


def run_trial(client: SequentialAPIClient, categories_map: Dict[int, Dict[str, Any]], out_dir: str, limit: int) -> None:
    """Stage 1: Trial crawl (~100 posts) via official WordPress REST API."""
    raw_trial_jsonl = os.path.join(out_dir, "raw_sanitized_trial.jsonl")
    posts_by_id: Dict[int, Tuple[Dict[str, Any], str]] = {}

    remaining = limit
    page = 1
    with open(raw_trial_jsonl, "w", encoding="utf-8") as raw_f:
        while remaining > 0:
            per_page = min(100, remaining)
            url = (
                f"{API_BASE}/posts?per_page={per_page}&page={page}"
                f"&orderby=date&order=desc&_fields={POST_API_FIELDS}"
            )
            data, headers = client.fetch_json(url, phase="trial_posts", page=page)
            if not isinstance(data, list) or not data:
                break
            ts = utc_now_iso()
            for p in data:
                sanitized = sanitize_raw_post(p)
                pid = int(sanitized["id"])
                if pid not in posts_by_id:
                    posts_by_id[pid] = (sanitized, ts)
                    raw_f.write(json.dumps({"post": sanitized, "collected_at": ts}, ensure_ascii=False) + "\n")
            raw_f.flush()
            remaining -= len(data)
            total_pages = int(headers.get("x-wp-totalpages", "1"))
            if page >= total_pages:
                break
            page += 1

    n_art, n_met = export_articles_and_metrics(posts_by_id, categories_map, out_dir)
    print(f"[TRIAL DONE] Exported {n_art} unique articles and {n_met} extracted metrics to {out_dir}")


def run_full(
    client: SequentialAPIClient,
    categories_map: Dict[int, Dict[str, Any]],
    out_dir: str,
    max_pages: int = 0,
) -> None:
    """Stage 3: Full resumable crawl ordered by ascending ID for stable pagination."""
    raw_full_jsonl = os.path.join(out_dir, "raw_sanitized_full.jsonl")
    posts_by_id, done_pages = load_raw_checkpoint(raw_full_jsonl)
    if posts_by_id:
        print(f"[RESUME] Loaded {len(posts_by_id)} unique posts across {len(done_pages)} completed pages.")

    probe_url = f"{API_BASE}/posts?per_page=100&page=1&orderby=id&order=asc&_fields={POST_API_FIELDS}"
    page1_data, headers = client.fetch_json(probe_url, phase="full_posts", page=1)
    total_pages = int(headers.get("x-wp-totalpages", "0"))
    total_reported = int(headers.get("x-wp-total", "0"))
    target_pages = min(total_pages, max_pages) if max_pages > 0 else total_pages
    print(f"[FULL] API reports {total_reported} posts across {total_pages} pages. Target pages: {target_pages}")

    with open(raw_full_jsonl, "a", encoding="utf-8") as raw_f:
        if 1 not in done_pages and isinstance(page1_data, list):
            ts = utc_now_iso()
            for p in page1_data:
                sanitized = sanitize_raw_post(p)
                pid = int(sanitized["id"])
                posts_by_id[pid] = (sanitized, ts)
                raw_f.write(json.dumps({"post": sanitized, "collected_at": ts}, ensure_ascii=False) + "\n")
            raw_f.write(json.dumps({"_meta": "page_done", "page": 1, "ts": ts}) + "\n")
            raw_f.flush()
            done_pages.add(1)

        for page in range(2, target_pages + 1):
            if page in done_pages:
                continue
            url = f"{API_BASE}/posts?per_page=100&page={page}&orderby=id&order=asc&_fields={POST_API_FIELDS}"
            data, _ = client.fetch_json(url, phase="full_posts", page=page)
            if not isinstance(data, list) or not data:
                break
            ts = utc_now_iso()
            for p in data:
                sanitized = sanitize_raw_post(p)
                pid = int(sanitized["id"])
                posts_by_id[pid] = (sanitized, ts)
                raw_f.write(json.dumps({"post": sanitized, "collected_at": ts}, ensure_ascii=False) + "\n")
            raw_f.write(json.dumps({"_meta": "page_done", "page": page, "ts": ts}) + "\n")
            raw_f.flush()
            done_pages.add(page)

            if page % 5 == 0 or page == target_pages:
                print(
                    f"[PROGRESS] Page {page}/{target_pages} complete ({len(posts_by_id)} unique posts)",
                    flush=True,
                )

    # Tail check for any newly published posts during the run
    if max_pages == 0:
        tail_url = f"{API_BASE}/posts?per_page=50&page=1&orderby=id&order=desc&_fields={POST_API_FIELDS}"
        tail_data, _ = client.fetch_json(tail_url, phase="full_posts_tail", page=1)
        if isinstance(tail_data, list):
            ts = utc_now_iso()
            with open(raw_full_jsonl, "a", encoding="utf-8") as raw_f:
                for p in tail_data:
                    sanitized = sanitize_raw_post(p)
                    pid = int(sanitized["id"])
                    if pid not in posts_by_id:
                        posts_by_id[pid] = (sanitized, ts)
                        raw_f.write(json.dumps({"post": sanitized, "collected_at": ts}, ensure_ascii=False) + "\n")
                raw_f.flush()

    n_art, n_met = export_articles_and_metrics(posts_by_id, categories_map, out_dir, logger=client.logger)
    print(f"[FULL DONE] Exported {n_art} unique articles and {n_met} extracted metrics to {out_dir}", flush=True)


def reprocess_only(out_dir: str, mode: str) -> None:
    """Re-run CSV transformation & metric extraction offline from saved sanitized JSONL without hitting API."""
    cache_path = os.path.join(out_dir, "raw_categories.json")
    with open(cache_path, "r", encoding="utf-8") as f:
        categories_map = {int(k): v for k, v in json.load(f).items()}
    raw_jsonl = os.path.join(out_dir, "raw_sanitized_trial.jsonl" if mode == "trial" else "raw_sanitized_full.jsonl")
    posts_by_id, _ = load_raw_checkpoint(raw_jsonl)
    n_art, n_met = export_articles_and_metrics(posts_by_id, categories_map, out_dir)
    print(f"[REPROCESS DONE] Exported {n_art} unique articles and {n_met} metrics from {raw_jsonl}")


def main() -> None:
    parser = argparse.ArgumentParser(description="DRONELIFE Official WP REST API Crawler & Dataset Builder")
    parser.add_argument(
        "--stage",
        choices=["trial", "full", "reprocess-trial", "reprocess-full"],
        default="trial",
        help="Execution stage: 'trial' (Stage 1: ~100 posts) or 'full' (Stage 3: all posts, after approval).",
    )
    parser.add_argument("--trial-limit", type=int, default=100, help="Number of posts for Stage 1 trial (default: 100).")
    parser.add_argument(
        "--delay",
        type=float,
        default=3.5,
        help="Minimum delay in seconds between sequential HTTP requests (must be >= 2.0, default: 3.5).",
    )
    parser.add_argument(
        "--output-dir",
        default="data/dronelife",
        help="Output directory for CSV datasets and logs (default: data/dronelife).",
    )
    parser.add_argument("--max-pages", type=int, default=0, help="Optional max pages cap for testing full mode.")
    parser.add_argument("--refresh-categories", action="store_true", help="Force re-fetching categories from API.")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    if args.stage in ("reprocess-trial", "reprocess-full"):
        reprocess_only(args.output_dir, "trial" if args.stage == "reprocess-trial" else "full")
        return

    logger = CrawlLogger(os.path.join(args.output_dir, "crawl_log.csv"))
    client = SequentialAPIClient(logger=logger, min_delay=args.delay, max_retries=3)

    categories_map = fetch_and_export_categories(
        client=client, out_dir=args.output_dir, force_refresh=args.refresh_categories
    )
    print(f"[CATEGORIES] {len(categories_map)} categories exported to {args.output_dir}/dronelife_categories.csv")

    if args.stage == "trial":
        run_trial(client, categories_map, args.output_dir, limit=args.trial_limit)
    elif args.stage == "full":
        run_full(client, categories_map, args.output_dir, max_pages=args.max_pages)


if __name__ == "__main__":
    main()
