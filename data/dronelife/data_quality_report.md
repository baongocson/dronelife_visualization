# DRONELIFE Data Quality & Verification Report (Stage 3 Full Dataset Crawl)

- **Generated at:** `2026-12-24 05:47:54 UTC`
- **Source Endpoint:** `https://dronelife.com/wp-json/wp/v2/` (Official WordPress REST API v2, JSON)
- **Language Policy:** Original English preserved across all text, categories, tags, domains, and metric evidence.
- **Privacy & PII Policy:** `author` / `yoast_head` excluded at API query level (`_fields`); email pattern scan found `0` leaks.

---

## 1. Crawl Execution & Integrity Summary

| Indicator | Value | Notes |
| :--- | :---: | :--- |
| Categories crawled (`dronelife_categories.csv`) | **235** | Full category hierarchy (`parent_id` preserved) |
| Articles crawled successfully (`dronelife_articles.csv`) | **11574** | 1 record per unique `post_id` & `url` |
| Failed / errored articles | **0** | Retries triggered: `0` |
| Extracted metric rows (`dronelife_metrics.csv`) | **1046** | Referential orphans: `0`, invalid types: `0` |
| Duplicate `post_id` / Duplicate `url` | **0 / 0** | Duplicate `metric_id`: `0` |
| Unescaped newlines / CSV column misalignments | **0 / 0** | RFC-4180 compliant UTF-8 CSV |
| Invalid UTC timestamp formats | **0** | Normalized to ISO-8601 `YYYY-MM-DDTHH:MM:SSZ` |

---

## 2. Field Completeness & Technical Metric Coverage

| Quality Metric | Count | Percentage (`N = 11574`) | Assessment |
| :--- | :---: | :---: | :--- |
| Missing `title` | 0 | **0.00%** | 100% complete |
| Missing `published_date_utc` | 0 | **0.00%** | 100% complete |
| Missing original `categories_all` | 0 | **0.00%** | 100% articles have WP categories |
| Editorial-only articles (empty `application_categories`) | 4238 | **36.62%** | General news/podcast posts without a vertical category |
| Articles mentioning **Payload** (`payload`) | 335 | **2.89%** | `367` total payload records extracted |
| Articles mentioning **Flight Range** (`flight_range`) | 200 | **1.73%** | `209` total flight range records extracted |
| Articles mentioning **Flight / Delivery Time** | 404 | **3.49%** | `448` flight_time + `17` delivery_time records |
| Articles mentioning **Operating Cost** (`operating_cost`) | 5 | **0.04%** | `5` unit operating cost records (excludes M&A/grants/MSRP) |

> **Methodological Note:** Only explicit, contextually verified specifications inside the article body (excluding trailing *Read more* links to unrelated articles, FAA 55-lb MTOW regulatory limits, radar detection ranges, and corporate grant/valuation figures) are extracted into `dronelife_metrics.csv`.

---

## 3. Distribution by Research Domain (Multi-Label)

*Note: One article may belong to multiple domains based on its original WordPress categories and tags. Article counts reflect media coverage volume on DRONELIFE, not the count of distinct real-world drone deployments.*

| Research Domain (English) | Article Count | Share of Articles |
| :--- | :---: | :---: |
| Market Trends, Business & Regulation | 3313 | 28.62% |
| (Unmapped / General Editorial Only) | 2869 | 24.79% |
| Technology & Drone Hardware | 2443 | 21.11% |
| Media, Education & Other Applications | 1783 | 15.41% |
| Defense, Security & Dual-Use | 1489 | 12.87% |
| Search, Rescue & Public Safety | 1142 | 9.87% |
| Delivery & Logistics | 944 | 8.16% |
| Traffic & Airspace Management (UTM/AAM) | 807 | 6.97% |
| Surveying, Mapping & Infrastructure Inspection | 790 | 6.83% |
| Agriculture & Environment | 470 | 4.06% |
| Healthcare & Medical | 151 | 1.30% |

### Core Topic Binary Flags Summary

| Binary Flag Column | Matching Articles | Share |
| :--- | :---: | :---: |
| `is_delivery_cargo` (Delivery & Logistics) | 944 | 8.16% |
| `is_traffic_utm` (Traffic & Airspace Management UTM/AAM) | 807 | 6.97% |
| `is_surveying_mapping` (Surveying, Mapping & Inspection) | 790 | 6.83% |
| `is_rescue_safety` (Search, Rescue & Public Safety) | 1142 | 9.87% |
| `is_market_trend` (Market Trends, Business & Regulation) | 3313 | 28.62% |

### Deployment Stage Breakdown (`deployment_stage` - Rule 4)

| Deployment Stage | Article Count | Share |
| :--- | :---: | :---: |
| `unspecified_or_general` | 10732 | 92.73% |
| `pilot_or_testing` | 486 | 4.20% |
| `commercial_deployment` | 223 | 1.93% |
| `planned_or_concept` | 133 | 1.15% |

---

## 4. Distribution by Publication Year & Month

| Year | Article Count | Share |
| :---: | :---: | :---: |
| 2014 | 1191 | 10.29% |
| 2015 | 1170 | 10.11% |
| 2016 | 1180 | 10.20% |
| 2017 | 1120 | 9.68% |
| 2018 | 830 | 7.17% |
| 2019 | 769 | 6.64% |
| 2020 | 786 | 6.79% |
| 2021 | 569 | 4.92% |
| 2022 | 640 | 5.53% |
| 2023 | 701 | 6.06% |
| 2024 | 818 | 7.07% |
| 2025 | 875 | 7.56% |
| 2026 | 925 | 7.99% |

---

## 5. Random 20-Article Cross-Verification Against Original Source (`seed=2026`)

- **Verification Result:** **20/20 PASS** (`0` mismatches).
- Checked: exact `title`, `url`, `published_date_utc` (`date_gmt`), full `categories_all` list, `tags` (`class_list`), domain/stage classification, and verbatim presence of `evidence_text` in original article content.

| # | `post_id` | Status | Date (UTC) | Title & Source URL | Application Categories | Research Domains | Stage | Extracted Metrics |
| :-: | :-: | :-: | :-: | :--- | :--- | :--- | :-: | :--- |
| 1 | `104398` | **PASS** | 2024-10-27 | [Drones Aid Disaster Recovery: Mapping and Photogrammetry Support Hurricane Helene Relief Efforts](https://dronelife.com/2024/10/27/drones-aid-disaster-recovery-mapping-and-photogrammetry-support-hurricane-helene-relief-efforts/) | (Editorial only) | Surveying, Mapping & Infrastructure Inspection; Search, Rescue & Public Safety | `-` | None stated in source |
| 2 | `71344` | **PASS** | 2020-02-06 | [FAA Policy Could Redefine Drone Classifications](https://dronelife.com/2020/02/06/faa-policy-could-redefine-drone-classifications/) | Delivery | Delivery & Logistics; Market Trends, Business & Regulation | `-` | None stated in source |
| 3 | `43444` | **PASS** | 2016-10-24 | [Did Sweden Really Ban Camera Drones?](https://dronelife.com/2016/10/24/sweden-really-ban-camera-drones/) | Legal | Market Trends, Business & Regulation | `-` | None stated in source |
| 4 | `41750` | **PASS** | 2016-09-01 | [3DR Improves Overall Enterprise Drone Solution with Integration of Sony R10C Camera](https://dronelife.com/2016/09/01/3dr-improves-overall-enterprise-drone-solution-integration-sony-r10c-camera/) | Agriculture; Construction; Technology | Surveying, Mapping & Infrastructure Inspection; Agriculture & Environment; Technology & Drone Hardware | `-` | None stated in source |
| 5 | `8309` | **PASS** | 2014-10-20 | [Chris Anderson Talks About His New Company, GoPros, And The Future Of Drones](https://dronelife.com/2014/10/20/chris-anderson-talks-new-company-gopros-future-drones/) | (Editorial only) | (General) | `-` | None stated in source |
| 6 | `105412` | **PASS** | 2025-02-20 | [Drone Policy Shifts, Counter-UAS Tech and Market Disruptions on Weekly Wings](https://dronelife.com/2025/02/20/drone-policy-shifts-counter-uas-tech-and-market-disruptions-on-weekly-wings/) | (Editorial only) | Search, Rescue & Public Safety; Market Trends, Business & Regulation; Defense, Security & Dual-Use | `-` | None stated in source |
| 7 | `89694` | **PASS** | 2022-06-24 | [Drone News of the Week June 24: DRONELIFE Headlines, All in One Place to Read or Listen](https://dronelife.com/2022/06/24/drone-news-of-the-week-june-24-dronelife-headlines-all-in-one-place-to-read-or-listen/) | (Editorial only) | (General) | `-` | None stated in source |
| 8 | `12295` | **PASS** | 2015-06-08 | [PrecisionHawk Launches UAS Data App Store](https://dronelife.com/2015/06/08/precisionhawk-launches-uas-data-app-store/) | Agriculture | Agriculture & Environment | `-` | None stated in source |
| 9 | `10689` | **PASS** | 2015-03-22 | [How Drones Help Professionals Save Time and Money](https://dronelife.com/2015/03/22/how-farm-drones-help-professionals-save-time-and-money/) | Agriculture | Agriculture & Environment | `-` | None stated in source |
| 10 | `15924` | **PASS** | 2016-02-03 | [John Deere to offer Sentera’s Agricultural Drone Services](https://dronelife.com/2016/02/03/john-deere-to-offer-senteras-agriculltural-drone-services/) | Agriculture | Agriculture & Environment | `-` | None stated in source |
| 11 | `56004` | **PASS** | 2018-01-09 | [Intel CEO Demos the Volocopter: a Drone for Passenger Transport](https://dronelife.com/2018/01/09/intel-ceo-demos-volocopter-drone-passenger-transport/) | VTOL | Traffic & Airspace Management (UTM/AAM); Technology & Drone Hardware | `-` | None stated in source |
| 12 | `14449` | **PASS** | 2015-10-29 | [Miners Strike Drone Gold Down Under](https://dronelife.com/2015/10/29/miners-strikes-drone-gold-down-under/) | Mining and Aggregates | Surveying, Mapping & Infrastructure Inspection | `-` | None stated in source |
| 13 | `29859` | **PASS** | 2016-03-14 | [Drone Companies: the Four Big Chip Makers](https://dronelife.com/2016/03/14/drone-companies-the-four-big-chip-makers/) | Business and Finance | Market Trends, Business & Regulation | `-` | None stated in source |
| 14 | `45389` | **PASS** | 2016-12-29 | [Another Secret Patent Revealed for Amazon](https://dronelife.com/2016/12/29/another-secret-patent-revealed-amazon/) | Business and Finance | Delivery & Logistics; Market Trends, Business & Regulation | `planned_or_concept` | None stated in source |
| 15 | `13446` | **PASS** | 2015-08-10 | [Using an Ambulance to Enhance Cell Service for Drones](https://dronelife.com/2015/08/10/using-an-ambulance-to-enhance-cell-service-drones/) | Aerospace; Education | Media, Education & Other Applications | `-` | None stated in source |
| 16 | `53434` | **PASS** | 2017-09-21 | [AV News: Drone Hacking](https://dronelife.com/2017/09/21/av-news-drone-hacking/) | Anti-drone technology | Defense, Security & Dual-Use | `-` | None stated in source |
| 17 | `86128` | **PASS** | 2022-01-19 | [This New Co-Ed ESport Shoots for Big Goals: U.S. Drone Soccer Leagues Launched Today [VIDEO]](https://dronelife.com/2022/01/19/this-new-co-ed-esport-shoots-for-big-goals-u-s-drone-soccer-leagues-launched-today-video/) | (Editorial only) | (General) | `-` | None stated in source |
| 18 | `111911` | **PASS** | 2026-12-08 | [New Federal Drone Rule Puts Foreign Batteries in the Crosshairs](https://dronelife.com/2026/12/08/federal-drone-battery-restrictions/) | battery technology; Drone Manufacturing; Military; Policy; Public Safety; Supply Chains; US Government | Delivery & Logistics; Search, Rescue & Public Safety; Market Trends, Business & Regulation; Defense, Security & Dual-Use; Technology & Drone Hardware | `-` | None stated in source |
| 19 | `11183` | **PASS** | 2015-04-16 | [Drone Sales Numbers: Nobody Knows, So We Venture A Guess](https://dronelife.com/2015/04/16/drone-sales-numbers-nobody-knows-so-we-venture-a-guess/) | (Editorial only) | (General) | `-` | None stated in source |
| 20 | `106843` | **PASS** | 2025-07-22 | [DroneDeploy Launches Progress AI to Automate Construction Tracking](https://dronelife.com/2025/07/22/dronedeploy-launches-progress-ai-to-automate-construction-tracking/) | Construction | Surveying, Mapping & Infrastructure Inspection | `-` | None stated in source |

---

## 6. Compliance, Rate-Limit & Execution Summary

1. **Official API Usage:** All records were retrieved exclusively via `https://dronelife.com/wp-json/wp/v2/` JSON endpoints without HTML scraping, bypassing no authentication, paywall, or CAPTCHA.
2. **Crawl Log Audit (`crawl_log.csv`):** Total sequential requests logged: **`121`** (`121` HTTP `200 OK`, `0` retries, `0` errors).
3. **Terms of Service & Privacy Compliance:**
   - `dronelife.com/termsofservice/` permits personal, non-commercial use (academic analysis & data visualization) and prohibits unauthorized HTML scraping or harvesting personal contact information.
   - Author metadata (`author`, `author_info`, `yoast_head`) was excluded at the API query level (`_fields`), and inline email scanning confirmed `0` PII leaks across all exported CSVs.
   - Resumable page-level checkpoints (`raw_sanitized_full.jsonl`) ensure idempotent re-runs with zero duplicate records.
