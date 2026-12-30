"""Chạy python src/01_clean.py với Python 3.10+ và pandas >= 2."""

from pathlib import Path
import argparse
from clean_rules import read_posts
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/clean"

SEED = 2026
WORDS = dict(
    zip("one two three four five six seven eight nine ten".split(), range(1, 11))
)
UNITS = {}
for names, unit, factor in [
    ("kg kilogram kilograms", "kg", 1),
    ("g gram grams", "kg", 0.001),
    ("pound pounds lb lbs", "kg", 0.45359237),
    ("tonne tonnes", "kg", 1000),
    ("ounce ounces", "kg", 0.028349523125),
    ("mile miles", "km", 1.609344),
    ("nautical_mile nautical_miles", "km", 1.852),
    ("km kilometer kilometers kilometre kilometres", "km", 1),
    ("hour hours", "minutes", 60),
    ("min minute minutes", "minutes", 1),
    ("usd_per_hour usd_per_flight_hour", "USD_per_hour", 1),
    ("usd_per_delivery", "USD_per_delivery", 1),
    ("usd_per_mile", "USD_per_mile", 1),
]:
    for name in names.split():
        UNITS[name.replace("_", " ")] = unit, factor


def convert(row, override=None):
    raw = (override or row.value_original).strip().lower()
    parts = re.split(r"\s*(?:to|[-–—])\s*", raw)
    unit, factor = UNITS.get(row.unit_original.strip().lower(), ("", 1))
    expected = {
        "flight_time": "minutes",
        "delivery_time": "minutes",
        "payload": "kg",
        "flight_range": "km",
        "operating_cost": "USD_",
    }
    if (
        not unit
        or not unit.startswith(expected.get(row.metric_type, "?"))
        or len(parts) > 2
    ):
        return None, None, None, "", "Đơn vị hoặc khoảng không phù hợp"
    nums = []
    for part in parts:
        if part in WORDS:
            n = WORDS[part]
        elif re.fullmatch(r"(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", part):
            n = float(part.replace(",", ""))
        else:
            return None, None, None, "", "Không đọc được giá trị"
        nums.append(n * factor)
    lo, hi = nums[0], nums[-1]
    if lo <= 0 or hi < lo:
        return None, None, None, "", "Khoảng đảo hoặc giá trị không dương"
    return round(lo, 10), round(hi, 10), round((lo + hi) / 2, 10), unit, ""


MIL = re.compile(
    r"\b(?:military|army|navy|air force|combat|battlefield|armed forces|"
    r"loitering munition\w*|reconnaissance|warfare|soldiers?|pentagon|mq-9|rq-4)\b"
)
PAX = re.compile(
    r"\b(?:air taxis?|flying taxis?|volocopter|voloconnect|joby|vx4|"
    r"eh216-s|air one|skydrive|skyfly|lilium|emagic one|aska|skybus|zuri|"
    r"archer(?: aviation| evtol|.s midnight)|ehang.s 184|midnight|four passengers)\b|"
    r"(?:evtol|electric vertical).{0,150}(?:passenger|seater|piloted|personal)|"
    r"(?:passenger|seater|personal).{0,150}(?:evtol|electric vertical)",
    re.I,
)


def delivery_basis(text):
    t = text.lower()
    if re.search(r"survey|currently expect", t):
        return "survey"
    if re.search(r"expected to|likely|estimating|forecast|projected", t):
        return "forecast"
    if "average" in t or "on average" in t:
        return "mean"
    if "as little as" in t or "fastest" in t:
        return "best_case"
    if re.search(r"could be delivered|during the tests|testing", t):
        return "trial"
    if re.search(r"promis|at checkout|would deliver|guarantee|pledge", t):
        return "promise"
    if re.search(
        r"reports? delivery times|delivered in|were delivered|took .*minutes", t
    ):
        return "reported"
    return "unknown"


def measurement(row):
    """Return encoded endpoints plus relation. Do not infer a finite missing bound."""
    t = row.evidence_text.lower()
    raw = row.value_original.lower().strip()
    unit = (
        row.unit_original.lower()
        .removeprefix("usd ")
        .replace("per flight hour", "per (?:flight )?hour")
    )
    match = re.search(r"(?<![\w.])" + re.escape(raw) + r"\s*[-–]?\s*" + unit + r"\b", t)
    pre = t[: match.start()] if match else ""
    post = t[match.end() :] if match else ""
    if row.metric_type == "flight_time" and re.search(
        r"\d+:\d+\s*minutes? of flight time left|flight time (?:left|remaining)", t
    ):
        return (
            None,
            None,
            None,
            "",
            "Thời gian còn lại, không phải thời lượng bay",
            "invalid",
        )
    if row.metric_type == "payload" and re.search(
        r"\d+\s*-\s*\d+\s*pound .{0,25}missiles", t
    ):
        return (
            None,
            None,
            None,
            "",
            "Không rõ số lượng hay khoảng khối lượng",
            "invalid",
        )
    if row.metric_type == "flight_time":
        pair = re.search(r"\b(\w+)-\s*to\s+(\w+)-hour flight endurance", t)
        if pair and pair[2] == raw:
            raw = pair[1] + " to " + pair[2]
    nums = convert(row, raw)
    if nums[-1]:
        return *nums, "invalid"
    lo, hi, mid, u, error = nums
    if row.metric_type == "delivery_time" and (
        pair := re.search(r"^\s*to\s+(\w+)\s+hours?\b", post)
    ):
        end = WORDS.get(pair[1], int(pair[1]) if pair[1].isdigit() else 0) * 60
        if end < lo:
            return None, None, None, "", "Khoảng thời gian đảo", "invalid"
        return lo, end, (lo + end) / 2, u, "", "range"
    relation = "point"
    if lo != hi or re.search(r"\d\s*(?:to|[-–—])\s*\d", raw):
        relation = "range"
    elif re.search(r"\bas little as\s*$", pre):
        relation = "best_case"
    elif re.search(
        r"(?:up to|at most|within|no more than|maximum(?: \w+){0,4}|max(?: \w+){0,3})\s*\$?\s*$",
        pre,
    ) or re.search(r"^\s+maximum\b", post):
        relation = "le"
    elif re.search(r"\b(?:less than|under|below)\s*\$?\s*$", pre):
        relation = "lt"
    elif re.search(r"\b(?:more than|over|exceeding|greater than)\s*\$?\s*$", pre):
        relation = "gt"
    elif re.search(r"\b(?:at least|minimum of)\s*\$?\s*$", pre) or post.startswith(
        " or greater"
    ):
        relation = "ge"
    elif re.search(
        r"\b(?:about|approximately|approx\.?|around|roughly|almost|nearly|closer to)\s*\$?\s*$",
        pre,
    ):
        relation = "approx"
    return *nums, relation


def military_scope(text, title, excerpt):
    def clean(s):
        return re.sub(
            r"\b(?:swiss army knife|army of drones|non[- ]military|pentagon performance|combat (?:wildfires?|illegal fishing|drone incursions?|the deadliest animal))\b",
            " ",
            s.lower(),
        )

    sentence = clean(text)
    article = clean(title + " " + excerpt)
    if MIL.search(sentence):
        return "explicit"
    if not MIL.search(article):
        return "unflagged"
    if re.search(
        r"\bcivilian work\b|for civilian use|in civilian operations", sentence
    ):
        return "civil_evidence"
    return "article_only"


# A name in both excerpts must identify the same model before merging.
MODEL = re.compile(
    r"\b(?:[a-z]{1,8}[- ]?\d{1,4}(?:[a-z])?\s+v\d+|[a-z]{2,8}-\d{1,4}|matrice \d+|phantom \d+|mavic \d+(?: pro)?|dragonfish|[a-z]{1,4}\d{2,4})\b",
    re.I,
)


def device_key(text):
    names = {m.group().casefold() for m in MODEL.finditer(text)}
    return next(iter(names)) if len(names) == 1 else ""


def repeated_model(body):
    """Only use a repeated, unambiguous hyphenated model as a fallback."""
    names = [m.group().casefold() for m in MODEL.finditer(body)]
    if (
        len(names) >= 2
        and len(set(names)) == 1
        and re.fullmatch(r"[a-z]{2,8}-\d{1,4}", names[0])
    ):
        return names[0]
    return ""


def prior_sentence(row, body):
    start = body.find(row.evidence_text[:100])
    return body[max(0, start - 260) : start].lower() if start >= 0 else ""


def context(row):
    t = row.evidence_text.lower()
    k = row.metric_type
    if row.conversion_error:
        return "unclear", "Giá trị trích xuất không dùng được"
    if not t.strip():
        return "unclear", "Thiếu trích dẫn"
    if k == "payload" and re.search(
        r"required flight|must carry|requirements call for|if you have a|(?:seat|skybus).{0,180}cargo variant",
        t,
    ):
        return "unclear", "Yêu cầu, giả định hoặc biến thể hàng hóa chưa rõ thiết bị"
    if k == "flight_range" and "with vlos" in t and "radio line of sight" in t:
        return "unclear", "Câu có cả giới hạn VLOS và tầm vô tuyến"
    if k == "operating_cost" and "human courier" in row.previous_text:
        return "non_drone", "Chi phí giao hàng của người"
    if k == "flight_time":
        if re.search(
            r"flight time (?:requirement|rule)|pilot certification|commercial pilots|"
            r"students have at least|program will encompass.*drone pilots",
            t,
        ):
            return "pilot_requirement", "Điều kiện giờ bay của phi công"
        if re.search(
            r"logged|accumulated|total(?:l?ing|ed)|accounting for|cumulative|"
            r"combined flight time|over the course of|collectively|years of experience",
            t,
        ):
            return "cumulative_total", "Giờ bay cộng dồn"
    if re.search(
        r"semi-truck|anti-ship missiles|road range|fully-crewed|airspeeder mk4|"
        r"\bmanned aircraft\b",
        t,
    ):
        return "non_drone", "Phương tiện khác hoặc có người lái"
    if k == "flight_range":
        if re.search(
            r"loudspeaker|audible|jamm\w*|repulse|disable drones|auds\b|gatling gun|"
            r"communications? range|communication device|signal range|wi-fi signal|"
            r"radio[- ]link range|communicate across distances|radio line of sight|"
            r"control(?:ler)? (?:range|receiver|gives)|control link|antennae|video (?:link|"
            r"transmission|feed at|at a range|features at)|data links|ocusync|"
            r"unobstructed.{0,30}interference|aeroscope|zoom on|extended wireless|"
            r"detect, track|between units|skyhopper",
            t,
        ) or ("the system has a range" in t and "counter drone" in row.title.lower()):
            return "other_range", "Tầm của thiết bị, tín hiệu hoặc hệ thống phụ trợ"
    if row.is_passenger_evtol:
        return "non_drone", "eVTOL chở người hoặc taxi bay"
    if (
        re.search(
            r"waiver|authorized by the faa|faa certification|category ii, less sensitive|"
            r"consumers currently expect|demonstrating more than 100 hours",
            t,
        )
        or (
            k == "flight_range"
            and re.search(r"service radius|delivery radius|service area", t)
        )
        or (k == "payload" and "combined payload and fuel" in t)
    ):
        return "unclear", "Giới hạn, kỳ vọng hoặc đại lượng gộp"
    if k == "operating_cost":
        return "unclear", "Chi phí theo đơn vị, chưa xác nhận chi phí một chuyến"
    cues = {
        "flight_time": r"flight[- ]?times?|endurance|airborne|stay aloft|flight duration|flying time|can fly|fly for|fly continuously",
        "payload": r"payload|carry|carries|carried|cargo|lifting|load|transport|lift up",
        "flight_range": r"range|fly|flying|distances?|operating radius",
        "delivery_time": r"deliver|orders? can arrive",
    }
    if re.search(cues.get(k, r"(?!)"), t):
        return (
            "per_flight_spec",
            "Thông số thiết bị hoặc thời gian cho một lần giao hàng",
        )
    return "unclear", "Thiếu căn cứ quy về một drone hoặc chuyến"


def audit(name, df, key, log):
    log.extend(
        [
            f"## {name} · {len(df)} dòng",
            "",
            f"Trùng nguyên dòng sau lần đầu {df.duplicated().sum()}. "
            f"Số dòng có {key} trùng kể cả lần đầu {df[key].duplicated(False).sum()}.",
            "",
            "| Cột | Kiểu kiểm tra | Thiếu | Sai kiểu khi có dữ liệu |",
            "|---|---|---:|---:|",
        ]
    )
    issues = pd.Series("", index=df.index)
    for col, s in df.items():
        missing = s.str.strip().eq("")
        kind, bad = "chuỗi", pd.Series(False, index=df.index)
        if col in {
            "post_id",
            "published_year",
            "published_month",
            "word_count",
            "category_id",
            "parent_id",
            "post_count_reported",
        }:
            kind, bad = "nguyên", ~s.str.fullmatch(r"\d+")
            if col == "published_month":
                bad |= ~pd.to_numeric(s, errors="coerce").between(1, 12)
        elif col.startswith("is_"):
            kind, bad = "0/1", ~s.isin(["0", "1"])
        elif col.endswith("_utc") or col == "collected_at":
            kind, bad = "ngày giờ", pd.to_datetime(s, utc=True, errors="coerce").isna()
        elif col == "normalized_value":
            kind, bad = "số", pd.to_numeric(s, errors="coerce").isna()
        bad &= ~missing
        issues.loc[bad] += "Sai kiểu " + col + " | "
        log.append(f"| {col} | {kind} | {missing.sum()} | {bad.sum()} |")
    issues.loc[df[key].eq("") | df[key].duplicated(False)] += "Khóa thiếu hoặc trùng | "
    log.append("")
    return issues


def main(out=OUT):
    a, m, c = [
        pd.read_csv(
            ROOT / f"data/dronelife/dronelife_{n}.csv",
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
        )
        for n in ("articles", "metrics", "categories")
    ]
    log = [
        "# Nhật ký làm sạch DroneLife",
        "",
        "Chạy lại bằng `python src/01_clean.py` tại thư mục repo với pandas >= 2. "
        "Đơn vị quan sát là bài báo hoặc trích dẫn. Số bài chỉ phản ánh mức độ đưa tin.",
        "",
        "## Số dòng theo quy tắc",
        "",
        "| Quy tắc | Dòng |",
        "|---|---:|",
    ]
    details = []
    ar = audit("Bài viết", a, "post_id", details)
    mr = audit("Thông số", m, "metric_id", details)
    audit("Danh mục", c, "category_id", details)

    def count(label, mask):
        log.append(f"| {label} | {int(mask.sum())} |")

    count(
        "Danh mục có parent_id khác 0 không tìm thấy",
        ~c.parent_id.isin(["0", *c.category_id]),
    )
    count("Bài thiếu post_id", a.post_id.eq(""))
    count("Bài không có thông số", ~a.post_id.isin(m.post_id))
    count("Thông số thiếu post_id", m.post_id.eq(""))
    count("Thông số không tìm thấy bài", ~m.post_id.isin(a.post_id))
    count(
        "Thông số có post_id xuất hiện nhiều lần (quan hệ 1:n)",
        m.post_id.duplicated(False),
    )
    title = a.title.str.casefold().str.split().str.join(" ")
    a["is_duplicate_title"] = title.ne("") & title.duplicated(False)
    a["is_short"] = pd.to_numeric(a.word_count, errors="coerce").lt(50)
    a["domain_missing"] = a.research_domains.str.strip().eq("")
    a.loc[a.domain_missing, "research_domains"] = "Chưa phân loại"
    for col, reason in [
        ("is_duplicate_title", "Tiêu đề trùng"),
        ("is_short", "Dưới 50 từ"),
        ("domain_missing", "Thiếu research_domains"),
    ]:
        ar.loc[a[col]] += reason + " | "
        count(reason, a[col])
    for col in ("word_count", "title", "excerpt_text"):
        ar.loc[a[col].str.strip().eq("")] += f"Thiếu {col} | "
    a["flag_reason"] = ar.str.rstrip(" |")
    a["needs_review"] = a.flag_reason.ne("")
    screened, bodies = read_posts(
        ROOT / "data/dronelife/raw_sanitized_full.jsonl", set(m.post_id)
    )
    if set(screened) != set(a.post_id):
        raise ValueError("JSONL/CSV post_id mismatch")
    a[
        [
            "road_evidence",
            "infrastructure_evidence",
            "indirect_evidence",
            "air_evidence",
            "logistics_evidence",
        ]
    ] = [screened[k] for k in a.post_id]
    a["is_road_traffic"] = a.road_evidence.ne("")
    a["is_road_infrastructure"] = a.infrastructure_evidence.ne("")
    a["is_road_indirect"] = (
        a.indirect_evidence.ne("") & ~a.is_road_traffic & ~a.is_road_infrastructure
    )
    a["is_utm_aam_candidate"] = a.air_evidence.ne("") & a.is_traffic_utm.eq("0")
    a["source_delivery_cargo"] = a.is_delivery_cargo
    suspect_delivery = (a.title + " " + a.excerpt_text).str.contains(
        r"\b(?:smuggl\w*|prisons?|contraband|illegal drugs|methamphetamine)\b",
        case=False,
    )
    a["is_delivery_cargo"] = (
        a.source_delivery_cargo.eq("1")
        | (a.logistics_evidence.str.startswith("title /") & ~suspect_delivery)
    ).astype(int)
    a["logistics_candidate"] = a.logistics_evidence.ne("") & a.is_delivery_cargo.eq(0)
    count("Hạ tầng đường bộ", a.is_road_infrastructure)
    count("Bối cảnh gián tiếp", a.is_road_indirect)
    count(
        "Logistics bổ sung từ tiêu đề",
        a.is_delivery_cargo.ne(a.source_delivery_cargo.astype(int)),
    )
    count("Logistics cần xác minh từ thân bài", a.logistics_candidate)
    count("Ứng viên UTM/AAM bổ sung", a.is_utm_aam_candidate)
    count("Giao thông đường bộ", a.is_road_traffic)
    count("UTM gốc", a.is_traffic_utm.eq("1"))
    count("Cả đường bộ và UTM", a.is_road_traffic & a.is_traffic_utm.eq("1"))

    lookup = a.loc[~a.post_id.duplicated(False) & a.post_id.ne("")].set_index("post_id")
    m["bad_post_id"] = ~m.post_id.isin(lookup.index)
    mr.loc[m.bad_post_id] += "Không nối được duy nhất một bài | "
    m["title"] = m.post_id.map(lookup.title).fillna("")
    text = (
        m.evidence_text
        + " "
        + m.title
        + " "
        + m.post_id.map(lookup.excerpt_text).fillna("")
    ).str.lower()
    m["scope_signal"] = [
        military_scope(
            r.evidence_text,
            r.title,
            lookup.at[r.post_id, "excerpt_text"] if r.post_id in lookup.index else "",
        )
        for r in m.itertuples()
    ]
    m["is_military"] = m.scope_signal.isin(["explicit", "article_only"])
    m["previous_text"] = [
        prior_sentence(r, bodies.get(r.post_id, ""))
        if r.metric_type == "operating_cost"
        else ""
        for r in m.itertuples()
    ]
    m["delivery_basis"] = [
        delivery_basis(r.evidence_text) if r.metric_type == "delivery_time" else ""
        for r in m.itertuples()
    ]
    fallback = {pid: repeated_model(text) for pid, text in bodies.items()}
    m["device_hint"] = [
        device_key(r.evidence_text) or fallback.get(r.post_id, "")
        for r in m.itertuples()
    ]
    cargo = m.evidence_text.str.contains(
        r"cargo variant|cargo evtol|elroy air|unpiloted cargo|food to feed|cargo drone",
        case=False,
    )
    m["is_passenger_evtol"] = text.str.contains(PAX) & ~cargo
    m = m.rename(
        columns={
            "normalized_value": "source_normalized_value",
            "normalized_unit": "source_normalized_unit",
        }
    )
    m[
        [
            "value_min",
            "value_max",
            "value_mid",
            "normalized_unit",
            "conversion_error",
            "value_relation",
        ]
    ] = [measurement(r) for r in m.itertuples()]
    m["normalized_value"] = m.value_mid
    m["is_range"] = m.value_relation.eq("range")
    count("Khoảng đã quy đổi", m.is_range & m.value_mid.notna())
    count("Không quy đổi được", m.value_mid.isna())
    for unit, g in m.groupby("normalized_unit"):
        if unit:
            count(f"Chuẩn hóa sang {unit}", g.value_mid.notna())
    m[["value_context", "context_reason"]] = [context(r) for r in m.itertuples()]
    for label in (
        "per_flight_spec",
        "cumulative_total",
        "pilot_requirement",
        "non_drone",
        "other_range",
        "unclear",
    ):
        count("Trước khử lặp · " + label, m.value_context.eq(label))
    for col in ("is_military", "is_passenger_evtol"):
        count("Trước khử lặp · " + col, m[col])
    invalid = m.value_context.ne("per_flight_spec")
    mr.loc[invalid] += m.loc[invalid, "context_reason"] + " | "
    mr += m.conversion_error.where(
        m.conversion_error.eq(""), m.conversion_error + " | "
    )
    m["is_valid"] = mr.eq("") & m.value_mid.notna() & ~m.is_passenger_evtol
    mr.loc[m.is_military] += "Có dấu hiệu quân sự | "
    mr.loc[m.scope_signal.eq("civil_evidence")] += (
        "Có bằng chứng dân sự trong bài nhắc quân sự | "
    )
    mr.loc[
        m.evidence_text.str.contains(
            r"\bscheduled\b|\bplanned to carry\b|\bcould offer an operational range\b",
            case=False,
        )
    ] += "Kế hoạch hoặc giả định | "
    mr.loc[m.delivery_basis.isin(["forecast", "promise", "best_case", "unknown"])] += (
        "Thời gian dự kiến, cam kết hoặc chưa đại diện | "
    )
    m["flag_reason"] = mr.str.strip(" |")
    m = m.drop(columns=["previous_text"])
    key = [
        "post_id",
        "metric_type",
        "normalized_unit",
        "value_min",
        "value_max",
        "value_relation",
        "device_hint",
        "value_context",
        "scope_signal",
        "delivery_basis",
        "is_passenger_evtol",
    ]
    eligible = m.normalized_value.notna() & ~m.bad_post_id & m.device_hint.ne("")
    original_ids = sorted(m.metric_id)
    groups = m.loc[eligible].groupby(key, sort=False)
    m["source_metric_ids"] = (
        groups.metric_id.transform(" | ".join).reindex(m.index).fillna(m.metric_id)
    )
    m["source_count"] = (
        groups.metric_id.transform("size").reindex(m.index, fill_value=1).astype(int)
    )
    repeated = m.normalized_value.notna() & m.duplicated(
        ["post_id", "metric_type", "normalized_unit", "normalized_value"], keep=False
    )
    m.loc[repeated, "flag_reason"] = (
        m.loc[repeated, "flag_reason"]
        + " | Trùng trị số, kiểm tra thiết bị và điều kiện"
    ).str.strip(" |")
    m["needs_review"] = m.flag_reason.ne("")
    drop = groups.cumcount().reindex(m.index).gt(0)
    count("Bản ghi lặp được gộp", drop)
    m = m.loc[~drop].copy()
    count("Thông số còn lại", m.metric_id.notna())
    count("Hợp lệ sau gộp", m.is_valid)
    count("Sau gộp · quân sự", m.is_military)
    count("Sau gộp · eVTOL chở khách", m.is_passenger_evtol)
    count("Sau gộp · cần kiểm tra", m.needs_review)
    for r in m.loc[m.conversion_error.ne("")].itertuples():
        details.extend(
            [
                f"- {r.metric_id} · {r.conversion_error}. Trích dẫn gốc «{r.evidence_text}»",
                "",
            ]
        )
    for label, g in m.groupby("value_context"):
        count("Sau gộp · " + label, g.metric_id.notna())

    cols = [
        "post_id",
        "title",
        "excerpt_text",
        "tags",
        "categories_all",
        "road_evidence",
        "is_road_traffic",
        "is_traffic_utm",
        "url",
    ]
    review = m[
        [
            "post_id",
            "metric_id",
            "metric_type",
            "value_original",
            "unit_original",
            "evidence_text",
            "value_context",
            "context_reason",
            "is_valid",
            "is_military",
            "is_passenger_evtol",
        ]
    ].join(lookup[cols[1:]], on="post_id")

    def draw(frame, n):
        return frame.sample(min(n, len(frame)), random_state=SEED)

    rare = pd.concat([draw(g, 3) for _, g in review.groupby("value_context")])
    specs = pd.concat([rare, draw(review.drop(rare.index), 35 - len(rare))])
    pool = a.loc[~a.post_id.isin(specs.post_id), cols]
    roads = draw(pool[pool.is_road_traffic], 10)
    utm = draw(pool[~pool.is_road_traffic & pool.is_traffic_utm.eq("1")], 5)
    sample = pd.concat(
        [
            specs.assign(review_type="metric"),
            pd.concat([roads, utm]).assign(review_type="article"),
        ],
        ignore_index=True,
    ).sample(frac=1, random_state=SEED)
    sample[["manual_context", "manual_road", "notes"]] = ""
    assert len(sample) == 50
    assert not m.loc[eligible.loc[m.index]].duplicated(key).any()
    assert m.source_count.sum() == len(drop)
    ids = m.source_metric_ids.str.split(" | ", regex=False).explode()
    assert sorted(ids) == original_ids
    assert m.loc[m.is_valid, "value_context"].eq("per_flight_spec").all()
    log.extend(
        [
            "",
            "## Định nghĩa",
            "Xem docs/data_dictionary.md và docs/cleaning_log.md. Mẫu sinh tự động tách khỏi phiếu thủ công.",
            "",
            *details,
        ]
    )
    out.mkdir(parents=True, exist_ok=True)
    previous = out / "review_generated.csv"
    if previous.exists():
        saved = pd.read_csv(
            previous, dtype=str, keep_default_na=False, encoding="utf-8-sig"
        )
        if (
            list(saved) != list(sample)
            or saved[["manual_context", "manual_road", "notes"]].ne("").any().any()
        ):
            raise ValueError(
                "Mẫu đã chỉnh sửa. Chọn --output-dir khác để bảo toàn phiếu."
            )
    for name, df in [
        ("articles_clean", a),
        ("metrics_clean", m),
        ("review_generated", sample),
    ]:
        df.to_csv(
            out / (name + ".csv"),
            index=False,
            encoding="utf-8-sig",
            lineterminator="\n",
        )
    (out / "cleaning_stats.md").write_text("\n".join(log), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=OUT)
    main(parser.parse_args().output_dir)
