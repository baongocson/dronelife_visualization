"""Chạy python src/01_clean.py với Python 3.10+ và pandas >= 2."""
from pathlib import Path
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/clean"
DOC = ROOT / "docs"
SEED = 2026
WORDS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
UNITS = {}
for names, unit, factor in [
    ("kg kilogram kilograms", "kg", 1), ("g gram grams", "kg", .001),
    ("pound pounds lb lbs", "kg", .45359237), ("tonne tonnes", "kg", 1000),
    ("ounce ounces", "kg", .028349523125), ("mile miles", "km", 1.609344),
    ("nautical_mile nautical_miles", "km", 1.852),
    ("km kilometer kilometers kilometre kilometres", "km", 1),
    ("hour hours", "minutes", 60), ("min minute minutes", "minutes", 1),
    ("usd_per_hour usd_per_flight_hour", "USD_per_hour", 1),
    ("usd_per_delivery", "USD_per_delivery", 1), ("usd_per_mile", "USD_per_mile", 1),
]:
    for name in names.split():
        UNITS[name.replace("_", " ")] = unit, factor


def convert(row):
    raw = row.value_original.strip().lower()
    parts = re.split(r"\s*(?:to|[-–—])\s*", raw)
    unit, factor = UNITS.get(row.unit_original.strip().lower(), ("", 1))
    expected = {"flight_time": "minutes", "delivery_time": "minutes",
                "payload": "kg", "flight_range": "km", "operating_cost": "USD_"}
    if not unit.startswith(expected.get(row.metric_type, "?")) or len(parts) > 2:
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


ROAD = re.compile(
    r"\b(?:road(?:way)?|street|vehicl[e]|vehicular|car|motor vehicle|freeway|highway|interstate)s? "
    r"(?:traffic|accidents?|crashes|crash|collisions?|congestion|safety|patrol|closures?)\b|"
    r"\b(?:highways?|freeways?|expressways?|motorways?|interstate \d+|traffic (?:jams?|lights?|"
    r"accidents?|collisions?|crashes|crash|flow(?:ing)?|congestion|violations?|enforcement|"
    r"monitoring|cameras?|stops?)|(?:monitor(?:ing)?|directing|managing|cut|reduce) traffic|"
    r"(?:crash|accident) (?:scene|reconstruction|investigation)s?|rush hour|traffic on roads?)\b")
MIL = re.compile(r"\b(?:military|army|navy|air force|combat|battlefield|armed forces|"
                 r"loitering munition\w*|reconnaissance|warfare|soldiers?|pentagon|mq-9|rq-4)\b")
PAX = re.compile(r"\b(?:air taxis?|flying taxis?|volocopter|voloconnect|joby|vx4|"
                 r"eh216-s|air one|skydrive|skyfly|lilium|emagic one|aska|skybus|zuri|"
                 r"archer(?: aviation| evtol|.s midnight)|ehang.s 184|midnight|four passengers)\b|"
                 r"(?:evtol|electric vertical).{0,150}(?:passenger|seater|piloted|personal)|"
                 r"(?:passenger|seater|personal).{0,150}(?:evtol|electric vertical)", re.I)


def road(text):
    text = re.sub(r"[-_/]+", " ", text.lower())
    text = re.sub(r"aerial vehicle (?:traffic|safety)|highways? in the (?:sky|air)|"
                  r"off interstate \d+|highway to the danger drone|highway patrol|"
                  r"north of the highway|super highway", " ", text)
    if re.search(r"drone highways?|net neutrality|drone air traffic control", text):
        text = re.sub(r"\bhighways?\b|traffic jams?", " ", text)
    text = re.sub(r"\b(?:air|aerial|airspace|sky|uas|suas|drone|uav|unmanned|urban air mobility|"
                  r"aviation|marine|maritime|vessel|airport|digital) (?:traffic|highways?)\b", " ", text)
    text = re.sub(r"\b(?:drone|aircraft|plane|aviation|helicopter|uav) (?:crash|accident)\b", " ", text)
    match = ROAD.search(text)
    return match.group() if match else ""


def context(row):
    t = row.evidence_text.lower()
    k = row.metric_type
    if row.conversion_error:
        return "unclear", "Giá trị trích xuất không dùng được"
    if not t.strip():
        return "unclear", "Thiếu trích dẫn"
    if k == "flight_time":
        if re.search(r"flight time (?:requirement|rule)|pilot certification|commercial pilots|"
                     r"students have at least|program will encompass.*drone pilots", t):
            return "pilot_requirement", "Điều kiện giờ bay của phi công"
        if re.search(r"logged|accumulated|total(?:l?ing|ed)|accounting for|cumulative|"
                     r"combined flight time|over the course of|collectively|years of experience", t):
            return "cumulative_total", "Giờ bay cộng dồn"
    if re.search(r"semi-truck|anti-ship missiles|road range|fully-crewed|airspeeder mk4|"
                 r"\bmanned aircraft\b", t):
        return "non_drone", "Phương tiện khác hoặc có người lái"
    if k == "flight_range":
        if re.search(r"loudspeaker|audible|jamm\w*|repulse|disable drones|auds\b|gatling gun|"
                     r"communications? range|communication device|signal range|wi-fi signal|"
                     r"radio[- ]link range|communicate across distances|radio line of sight|"
                     r"control(?:ler)? (?:range|receiver|gives)|control link|antennae|video (?:link|"
                     r"transmission|feed at|at a range|features at)|data links|ocusync|"
                     r"unobstructed.{0,30}interference|aeroscope|zoom on|extended wireless|"
                     r"detect, track|between units|skyhopper", t) or (
                "the system has a range" in t and "counter drone" in row.title.lower()):
            return "other_range", "Tầm của thiết bị, tín hiệu hoặc hệ thống phụ trợ"
    if row.is_passenger_evtol:
        return "non_drone", "eVTOL chở người hoặc taxi bay"
    if (re.search(r"waiver|authorized by the faa|faa certification|category ii, less sensitive|"
                  r"consumers currently expect|demonstrating more than 100 hours", t)
            or (k == "flight_range" and re.search(r"service radius|delivery radius|service area", t))
            or (k == "payload" and "combined payload and fuel" in t)):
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
        return "per_flight_spec", "Thông số thiết bị hoặc thời gian cho một lần giao hàng"
    return "unclear", "Thiếu căn cứ quy về một drone hoặc chuyến"


def audit(name, df, key, log):
    log.extend([f"## {name} · {len(df)} dòng", "",
                f"Trùng nguyên dòng sau lần đầu {df.duplicated().sum()}. "
                f"Số dòng có {key} trùng kể cả lần đầu {df[key].duplicated(False).sum()}.", "",
                "| Cột | Kiểu kiểm tra | Thiếu | Sai kiểu khi có dữ liệu |",
                "|---|---|---:|---:|"])
    issues = pd.Series("", index=df.index)
    for col, s in df.items():
        missing = s.str.strip().eq("")
        kind, bad = "chuỗi", pd.Series(False, index=df.index)
        if col in {"post_id", "published_year", "published_month", "word_count",
                   "category_id", "parent_id", "post_count_reported"}:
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


def main():
    a, m, c = [pd.read_csv(ROOT / f"data/dronelife/dronelife_{n}.csv",
                           dtype=str, keep_default_na=False, encoding="utf-8-sig")
               for n in ("articles", "metrics", "categories")]
    log = ["# Nhật ký làm sạch DroneLife", "",
           "Chạy lại bằng `python src/01_clean.py` tại thư mục repo với pandas >= 2. "
           "Đơn vị quan sát là bài báo hoặc trích dẫn. Số bài chỉ phản ánh mức độ đưa tin.", "",
           "## Số dòng theo quy tắc", "", "| Quy tắc | Dòng |", "|---|---:|"]
    details = []
    ar = audit("Bài viết", a, "post_id", details)
    mr = audit("Thông số", m, "metric_id", details)
    audit("Danh mục", c, "category_id", details)

    def count(label, mask):
        log.append(f"| {label} | {int(mask.sum())} |")

    count("Danh mục có parent_id khác 0 không tìm thấy", ~c.parent_id.isin(["0", *c.category_id]))
    count("Bài thiếu post_id", a.post_id.eq(""))
    count("Bài không có thông số", ~a.post_id.isin(m.post_id))
    count("Thông số thiếu post_id", m.post_id.eq(""))
    count("Thông số không tìm thấy bài", ~m.post_id.isin(a.post_id))
    count("Thông số có post_id xuất hiện nhiều lần (quan hệ 1:n)", m.post_id.duplicated(False))
    title = a.title.str.casefold().str.split().str.join(" ")
    a["is_duplicate_title"] = title.ne("") & title.duplicated(False)
    a["is_short"] = pd.to_numeric(a.word_count, errors="coerce").lt(50)
    a["domain_missing"] = a.research_domains.str.strip().eq("")
    a.loc[a.domain_missing, "research_domains"] = "Chưa phân loại"
    for col, reason in [("is_duplicate_title", "Tiêu đề trùng"), ("is_short", "Dưới 50 từ"),
                        ("domain_missing", "Thiếu research_domains")]:
        ar.loc[a[col]] += reason + " | "
        count(reason, a[col])
    for col in ("word_count", "title", "excerpt_text"):
        ar.loc[a[col].str.strip().eq("")] += f"Thiếu {col} | "
    a["flag_reason"] = ar.str.rstrip(" |")
    a["needs_review"] = a.flag_reason.ne("")
    a["road_evidence"] = ""
    for col in ("title", "excerpt_text", "tags", "categories_all"):
        idx = a.road_evidence.eq("")
        hits = a.loc[idx, col].map(road)
        a.loc[hits[hits.ne("")].index, "road_evidence"] = col + " / " + hits[hits.ne("")]
    a["is_road_traffic"] = a.road_evidence.ne("")
    count("Giao thông đường bộ", a.is_road_traffic)
    count("UTM gốc", a.is_traffic_utm.eq("1"))
    count("Cả đường bộ và UTM", a.is_road_traffic & a.is_traffic_utm.eq("1"))

    lookup = a.loc[~a.post_id.duplicated(False) & a.post_id.ne("")].set_index("post_id")
    m["bad_post_id"] = ~m.post_id.isin(lookup.index)
    mr.loc[m.bad_post_id] += "Không nối được duy nhất một bài | "
    m["title"] = m.post_id.map(lookup.title).fillna("")
    text = (m.evidence_text + " " + m.title + " " + m.post_id.map(lookup.excerpt_text).fillna("")).str.lower()
    m["is_military"] = text.str.contains(MIL)
    cargo = m.evidence_text.str.contains(
        r"cargo evtol|elroy air|unpiloted cargo|food to feed|cargo drone", case=False)
    m["is_passenger_evtol"] = text.str.contains(PAX) & ~cargo
    m = m.rename(columns={"normalized_value": "source_normalized_value",
                          "normalized_unit": "source_normalized_unit"})
    m[["value_min", "value_max", "value_mid", "normalized_unit", "conversion_error"]] = [
        convert(r) for r in m.itertuples()]
    m["normalized_value"] = m.value_mid
    m["is_range"] = m.value_original.str.contains(r"to|[-–—]")
    count("Khoảng đã quy đổi", m.is_range & m.value_mid.notna())
    count("Không quy đổi được", m.value_mid.isna())
    for unit, g in m.groupby("normalized_unit"):
        if unit:
            count(f"Chuẩn hóa sang {unit}", g.value_mid.notna())
    m[["value_context", "context_reason"]] = [context(r) for r in m.itertuples()]
    for label in ("per_flight_spec", "cumulative_total", "pilot_requirement",
                  "non_drone", "other_range", "unclear"):
        count("Trước khử lặp · " + label, m.value_context.eq(label))
    for col in ("is_military", "is_passenger_evtol"):
        count("Trước khử lặp · " + col, m[col])
    invalid = m.value_context.ne("per_flight_spec")
    mr.loc[invalid] += m.loc[invalid, "context_reason"] + " | "
    mr += m.conversion_error.where(m.conversion_error.eq(""), m.conversion_error + " | ")
    m["is_valid"] = mr.eq("") & m.value_mid.notna() & ~m.is_passenger_evtol
    mr.loc[m.is_military] += "Có dấu hiệu quân sự | "
    m["flag_reason"] = mr.str.strip(" |")
    key = ["post_id", "metric_type", "normalized_value"]
    eligible = m.normalized_value.notna() & ~m.bad_post_id & m.metric_type.ne("")
    original_ids = sorted(m.metric_id)
    groups = m.loc[eligible].sort_values("is_valid", ascending=False, kind="stable").groupby(key)
    m["source_metric_ids"] = groups.metric_id.transform(" | ".join).reindex(m.index).fillna(m.metric_id)
    m["source_count"] = groups.metric_id.transform("size").reindex(m.index, fill_value=1).astype(int)
    repeated = m.source_count.gt(1)
    m.loc[repeated, "flag_reason"] = (m.loc[repeated, "flag_reason"] + " | Trùng khóa thông số").str.strip(" |")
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
        details.extend([f"- {r.metric_id} · {r.conversion_error}. Trích dẫn gốc «{r.evidence_text}»", ""])
    for label, g in m.groupby("value_context"):
        count("Sau gộp · " + label, g.metric_id.notna())

    cols = ["post_id", "title", "excerpt_text", "tags", "categories_all", "road_evidence",
            "is_road_traffic", "is_traffic_utm", "url"]
    review = m[["post_id", "metric_id", "metric_type", "value_original", "unit_original",
                "evidence_text", "value_context", "context_reason", "is_valid", "is_military",
                "is_passenger_evtol"]].join(lookup[cols[1:]], on="post_id")
    def draw(frame, n):
        return frame.sample(min(n, len(frame)), random_state=SEED)

    rare = pd.concat([draw(g, 3) for _, g in review.groupby("value_context")])
    specs = pd.concat([rare, draw(review.drop(rare.index), 35 - len(rare))])
    pool = a.loc[~a.post_id.isin(specs.post_id), cols]
    roads = draw(pool[pool.is_road_traffic], 10)
    utm = draw(pool[~pool.is_road_traffic & pool.is_traffic_utm.eq("1")], 5)
    sample = pd.concat([specs.assign(review_type="metric"), pd.concat([roads, utm]).assign(
        review_type="article")], ignore_index=True).sample(frac=1, random_state=SEED)
    sample[["manual_context", "manual_road", "notes"]] = ""
    assert len(sample) == 50
    assert not m.loc[eligible.loc[m.index]].duplicated(key).any()
    assert m.source_count.sum() == len(drop)
    ids = m.source_metric_ids.str.split(" | ", regex=False).explode()
    assert sorted(ids) == original_ids
    assert m.loc[m.is_valid, "value_context"].eq("per_flight_spec").all()
    log.extend(["", "## Cách đọc kết quả", "",
        "- Giữ tất cả bài. So tiêu đề sau khi gộp khoảng trắng và bỏ phân biệt hoa thường. "
        "Cờ đường bộ dựa trên tiêu đề, trích đoạn, thẻ và danh mục. Giữ nguyên UTM, hai cờ có thể cùng đúng. "
        "road_evidence ghi trường và cụm khớp đầu tiên sau chuẩn hóa. Có thể bỏ sót nội dung trong toàn văn.",
        "- Đọc số gốc, kể cả chữ one đến ten. Một giá trị có hai biên bằng nhau. "
        "normalized_value bằng value_mid, trung điểm mô tả khoảng, không phải số đo bổ sung. "
        "Giữ hai trường normalized gốc với tiền tố source_. Chi phí giữ theo mẫu số USD ban đầu.",
        "- Phân loại bằng quy tắc trên evidence_text, bổ sung tiêu đề và trích đoạn để nhận diện quân sự và eVTOL. "
        "Đây là cờ sàng lọc có thể nhầm khi bài so sánh nhiều thiết bị. "
        "Thời gian giao trung bình cho một đơn được tính là thời gian mỗi lần giao. "
        "Cờ quân sự độc lập với tính hợp lệ. eVTOL chở khách bị loại khỏi tập hợp lệ.",
        "- Gộp theo post_id, metric_type và normalized_value sau quy đổi, ưu tiên dòng hợp lệ rồi thứ tự gốc. "
        "Không gộp khóa thiếu. source_metric_ids cho phép tra toàn bộ câu gốc. "
        "Các khoảng khác nhau cùng trung điểm có thể trùng khóa. Số đếm quy tắc có thể chồng lấn.",
        "- review_50.csv lấy mẫu ngẫu nhiên phân tầng với seed 2026. Chọn tối đa 3 dòng mỗi ngữ cảnh "
        "rồi bù ngẫu nhiên đến 35 thông số. Bổ sung 10 bài đường bộ và 5 bài UTM không gắn cờ đường bộ. "
        "Các dòng article chỉ kiểm tra đường bộ nên để trống thông số. Mẫu không đại diện tỷ lệ toàn tập. "
        "Lưu nhận xét ở bản sao vì chạy lại sẽ tạo lại mẫu.", "", *details])
    OUT.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(exist_ok=True)
    for name, df in [("articles_clean", a), ("metrics_clean", m), ("review_50", sample)]:
        df.to_csv(OUT / (name + ".csv"), index=False, encoding="utf-8-sig")
    (DOC / "cleaning_log.md").write_text("\n".join(log), encoding="utf-8")


if __name__ == "__main__":
    main()
