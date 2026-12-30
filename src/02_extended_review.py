"""Read-only audit of snapshot d455ac9. Supply a new output directory."""

import csv
import json
import re
import sys
import random
from pathlib import Path
from collections import Counter


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python src/02_extended_review.py NEW_DIRECTORY")
    ROOT = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(ROOT))
    import dronelife_crawler as dc  # noqa: E402

    def read(f):
        with open(ROOT / ("data/" + f + ".csv"), encoding="utf-8-sig", newline="") as h:
            return list(csv.DictReader(h))

    m = read("clean/metrics_clean")
    m0 = {r["metric_id"]: r for r in read("dronelife/dronelife_metrics")}
    groups = [r for r in m if int(r["source_count"]) > 1]
    a = {r["post_id"]: r for r in read("clean/articles_clean")}
    roads = [k for k, r in a.items() if r["is_road_traffic"] == "True"]
    mm = [
        r
        for r in m
        if r["needs_review"] == "True"
        or r["metric_type"] == "delivery_time"
        and r["is_valid"] == "True"
        or int(r["source_count"]) > 1
        or r["metric_type"] == "operating_cost"
    ]
    raw = {}
    for i, line in enumerate(
        open(ROOT / "data/dronelife/raw_sanitized_full.jsonl", encoding="utf8"), 1
    ):
        p = json.loads(line).get("post")
        if not p:
            continue
        k = str(p["id"])
        assert k not in raw
        raw[k] = (
            i,
            dc.clean_html_to_text(p["content_rendered"]),
            dc.clean_html_to_text(p["content_rendered"], True),
            dc.clean_html_to_text(p["title_rendered"]),
            dc.clean_html_to_text(p["excerpt_rendered"]),
            p["link"],
        )
    road_re = re.compile(
        r"\b(?:highways?|freeways?|motorways?|expressways?|interstate[s]?(?:\s+\d+)|roadways?|roadkill|traffic[- ](?:jams?|enforcement|flows?|congestion|accidents?|incidents?|patterns?|volume|cameras?|stops?|monitoring|violations?|lights?|police|patrol|collisions?|crashes|crash|fatalities|safety|counts?|bottlenecks?|survey|delays?|density|reconstruction)|(?:road|street|vehicl[e]|vehicular|car|motor vehicle|truck|automobile|motorcycle|pedestrian|bicycle|automotive|ground|surface|urban|city|commuter|rush hour)[- ](?:traffic|accidents?|crash(?:es)?|collisions?|congestion|safety|patrol|closures?|fatalities|speed|flow)|(?:crash|accident|collision)[- ](?:scene|site|reconstruction|investigation|mapping|analysis|response|documentation)s?|rush[- ]hour|(?:monitor(?:ing)?|directing|manage|managing|cut|reduce|monitoring of|detouring|diverting|reroute|redirecting|track|tracking|analyzing|assess|mapping|relieve|ease|avoid|reduce) traffic|speeding (?:drivers?|cars?|vehicles?)|speed traps?|traffic on roads?|lane closures?|potholes?|pavement (?:inspection|condition|maintenance)|road (?:inspection|maintenance|conditions?|surveys?|network|mapping|infrastructure|users?|damage)|pedestrian crossings?|parking enforcement|reckless driving|distracted driving|hit.and.run|drunk driving|multi.vehicle|vehicle counts?|license plate recognition|traffic congestion|traffic management on roads)\b",
        re.I,
    )
    hits = {}
    for k, (line, full, cut, title, excerpt, url) in raw.items():
        t = title + " " + full
        matches = [(v.start(), v.end()) for v in road_re.finditer(t)]
        if matches or k in roads:
            hits[k] = matches

    def txt(k):
        return raw[k][3] + " " + raw[k][1]

    second = re.compile(
        r"\b(?:dangerous drivers?|red.light violations?|speed limits?|seat ?belts?|traffic control|traffic counts?|traffic surveillance|traffic data|traffic studies|traffic analysis|traffic conditions|traffic surveys?|traffic snarls?|traffic density|traffic tickets?|traffic citations?|traffic law|traffic infractions|traffic speed|traffic problems?|speeding motorists?|drivers? using|distracted drivers?|reckless drivers?|speed enforcement|speed monitoring|moving violations?|speed cameras?|detect speeding|tailgating|congested roads?|pedestrian safety|wrong.way drivers?|parking violations?|bus lanes?|HOV lanes?|traffic officers?|traffic units?|traffic divisions?|roadside assistance|road accidents?|roads? (?:safer|closed|blocked|reopen\w*)|(?:survey|inspecting|inspects?|monitoring|monitor|mapping|map|inspect|reopen|clear|blocked) (?:the |a |public |local )?(?:roads?|intersections?)|motor vehicle collisions?|fatal collisions?|automobile wrecks?|vehicle wrecks?|auto accidents?|car wrecks?|traffic fatalities|police (?:car )?chases?|vehicle pursuits?|toll roads?|truck crashes|road construction|skid marks?|car pileup|road mapping|crash mapping|collision scenes?|vehicular collisions?)\b",
        re.I,
    )
    other = {}
    for k in sorted(set(raw) - set(hits), key=int):
        t = txt(k)
        v = second.search(t)
        if v:
            other[k] = [v.span()]
    hits.update(other)
    assert len(raw) == 11574 and set(a) == set(raw)
    assert len(m) == 1029 and len(m0) == 1046
    for k, (line, b, c, t, e, u) in raw.items():
        assert (t, e, u.strip()) == tuple(
            a[k][col] for col in ["title", "excerpt_text", "url"]
        ), k

    def match(r):
        i, b, c, t, e, u = raw[r["post_id"]]
        q = r["evidence_text"]
        assert q
        if q in t:
            return "title"
        if q in b:
            return "body"
        if q in c:
            return "body_no_footer"
        assert (
            len(q) == 450 and q.endswith("...") and q[:-3] in b + " " + c + " " + t
        ), r["metric_id"]
        return "prefix447"

    print("All source evidence", Counter(match(r) for r in m0.values()))
    assert Counter(
        x for r in m for x in r["source_metric_ids"].split(" | ")
    ) == Counter(m0.keys())
    for r in m:
        for k in r["source_metric_ids"].split(" | "):
            assert (
                m0[k]["post_id"] == r["post_id"]
                and m0[k]["metric_type"] == r["metric_type"]
            )
        assert all(
            r[x] == m0[r["metric_id"]][x]
            for x in ["evidence_text", "value_original", "unit_original"]
        )
    # AI judgements keyed to the reviewed snapshot. Unassigned hits remain screening results.
    old = {
        "111860": ["A", "Ứng cứu tự động khi ô tô gặp tai nạn, đang phát triển."],
        "111739": ["A", "Dựng lại hiện trường vụ tai nạn giao thông bằng bản đồ 3D."],
        "111082": ["A", "Công cụ phân tích va chạm xe từ hình ảnh."],
        "110776": ["B", "Dùng tuyến bay để tránh tắc đường khi vận chuyển y tế."],
        "110345": [
            "Q",
            "Phiên thảo luận có nhắc ghi hình hiện trường, chưa rõ loại tai nạn.",
        ],
        "110233": ["I", "LiDAR theo dõi xây dựng đường cao tốc."],
        "109568": ["B", "Mục tiêu giảm lưu lượng xe nhờ chuyển hàng bằng drone."],
        "108384": [
            "T",
            "Đèn tín hiệu phối hợp hoạt động bay và xe mặt đất. Giữ cả khía cạnh không phận.",
        ],
        "107651": ["I", "Khảo sát phục vụ mở rộng đường dẫn lên cao tốc."],
        "106630": ["A", "Cảnh sát dựng lại quỹ đạo xe sau tai nạn."],
        "106539": ["A", "Tình huống ghi hình tai nạn nhiều xe trên cao tốc."],
        "106421": [
            "Q",
            "Tai nạn chung, có giám sát không phận hỗ trợ BVLOS nhưng thiếu bằng chứng đường bộ.",
        ],
        "105326": [
            "Q",
            "Tối ưu luồng xe trong khu phục vụ của nhà hàng. Xác định phạm vi đường tư.",
        ],
        "104884": ["I", "Dùng drone thu thập dữ liệu hạ tầng đường cao tốc."],
        "103948": [
            "S",
            "Bằng sáng chế ngăn thú băng qua đường, chưa xác nhận triển khai.",
        ],
        "103571": ["I", "Ứng dụng bảo trì đường của MassDOT."],
        "102891": ["N", "Highway Patrol là tên cơ quan của người điều phối phiên họp."],
        "100700": ["B", "Đánh giá giao hàng chặng giữa để giảm xe và khí thải."],
        "96971": [
            "T",
            "Theo dõi mạng lưới giao thông mặt đất và hỗ trợ xử lý tai nạn.",
        ],
        "82767": ["A", "Tái dựng tai nạn ban đêm, tìm dấu phanh."],
        "79416": ["N", "Hành lang bay kỹ thuật số được ví như cao tốc."],
        "78442": ["N", "Tốc độ xe dùng để mô tả điều kiện phóng drone."],
        "75101": ["I", "Khảo sát tuyến đường bên cạnh Interstate 25."],
        "70218": ["S", "Khảo sát đường nhằm giảm thương vong giao thông tại Na Uy."],
        "66236": ["Q", "Danh sách ứng dụng cứu hỏa chỉ nêu tái dựng tai nạn chung."],
        "65930": ["B", "Hạn chế mở rộng cao tốc là bối cảnh đề xuất hành lang bay."],
        "62142": [
            "T",
            "Báo cáo tình trạng giao thông và các đường bị đóng trong đợt lũ.",
        ],
        "59081": ["T", "Giám sát giao thông trên cao tốc ở Ohio."],
        "57449": ["I", "Khảo sát giếng khí để quy hoạch tuyến đường mới."],
        "54776": ["S", "Cảnh sát giám sát hành vi lái xe nguy hiểm."],
        "54725": ["S", "Dự án phát hiện số người trong xe trên cao tốc Ontario."],
        "54076": ["I", "Khảo sát dự án Orbital Highway ở Doha."],
        "53403": ["A", "Điều tra pháp y tai nạn đường bộ."],
        "53232": ["A", "Mô hình 3D hiện trường va chạm ô tô."],
        "53203": ["Q", "Trình diễn dựng hiện trường, chưa rõ loại tai nạn."],
        "49055": [
            "B",
            "Taxi bay nhìn xuống đường ùn tắc, không phải nhiệm vụ giám sát xe.",
        ],
        "45249": ["I", "Đề xuất giám sát tiến độ thi công đường và dự án công."],
        "41710": ["I", "Kiểm tra cầu trên Ohio Turnpike."],
        "32472": ["S", "Giám sát vi phạm và điều phối giao thông tại sự kiện."],
        "31489": ["A", "Điều tra tai nạn đường bộ bằng drone tại Bồ Đào Nha."],
        "30571": ["A", "Tái dựng va chạm để rút ngắn thời gian đóng đường."],
        "30408": [
            "I",
            "Kiểm tra cầu giảm phân luồng xe. FAA chỉ là bối cảnh quy định.",
        ],
        "29390": ["A", "Cảnh sát ghi hình va chạm đường bộ."],
        "15636": ["Q", "Bảo vệ dịp lễ ở đền và cao tốc, chưa rõ nhiệm vụ giao thông."],
        "13016": ["N", "Video phong cảnh trên Pacific Coast Highway."],
        "12873": ["A", "Chụp ảnh giúp rút ngắn thời gian đóng đường sau va chạm."],
        "12367": ["B", "Taxi bay được bàn như giải pháp thay thế di chuyển đường bộ."],
        "7503": ["Q", "Ví dụ tai nạn cần cẩu và tàu hỏa, chưa xác định đường bộ."],
        "7239": ["N", "Cao tốc chỉ là mốc địa lý khi tìm người lạc trong rừng."],
        "7209": ["A", "Tái dựng hiện trường và mở lại cao tốc."],
        "6082": ["A", "Ghi hình tai nạn ô tô và tái dựng va chạm."],
        "5576": [
            "N",
            "Quay phim gây cản trở trực thăng cứu hộ, không phải nhiệm vụ hỗ trợ giao thông.",
        ],
        "2773": ["T", "Cung cấp bản tin giao thông giờ cao điểm trên N1."],
    }
    assert set(roads) == set(old)
    selected = {}
    for key in "5050 5283 5835 6648 6697 8542 10599 12029 15420 15863 28681 30510 30584 30848 33751 33995 34288 34554 34683 41623 43917 49078 51605 54068 55007 55131 56145 56644 58145 58478 59808 62972 64284 64541 72672 73112 73652 77310 78218 78570 84070 87486 91169 91235 91719 91928 92564 94858 103193 103985 104035 104141 105144 105384 107702 107729 107982 109175 110948 96811".split():
        selected[key] = "A"
    for key in "4396 6470 11265 12791 13189 15017 29605 29971 30425 31095 31663 32444 50563 51139 57870 58543 61158 62933 63539 76726 100464 100872 104525 104583 107901 108240 108587 10958 14836 31565 46396 55675 55937 111997".split():
        selected[key] = "T"
    for key in "43272 46282 66055 108950 109254 109635".split():
        selected[key] = "S"
    for key in "6474 14727 15725 30455 33204 45903 56365 56546 62758 63192 66721 67908 77025 84416 85051 91816 91894 92151 95015 98347 104326 105651 105870 108722 108974 110668 111227 13227 45355 45936 48116 74611 75849 104585".split():
        selected[key] = "I"
    for key in "4778 6887 7554 7985 9722 10046 10620 14143 14444 41225 47524 47542 48114 49920 50620 52328 52870 52984 53306 53515 53774 53938 55221 55595 57520 58791 60142 60883 63787 65040 65153 66414 66683 67772 68119 76151 77120 77562 79130 80134 81507 81603 84051 84524 85032 86206 87770 88252 90851 91946 95051 95950 100741 103612 104045 104837 105707 105981 107435 107825 108237 109094 109728 110214 110236 110375 110644 110995 111115 111266 3358 59500".split():
        selected[key] = "Q"
    for (
        key
    ) in "2787 5382 9409 14658 28786 43280 63387 86076 106506 48963 85321".split():
        selected[key] = "B"
    assert len(hits) == 1050 and len(other) == 387
    assert set(selected) <= set(hits) - set(old)
    labels = {
        "A": "incident",
        "S": "safety_enforcement",
        "T": "traffic",
        "I": "infrastructure",
        "B": "context",
        "Q": "uncertain",
        "N": "unrelated",
        "X": "screen_only",
        "F": "footer_only",
        "Z": "control",
    }
    why = {
        "A": "Có mô tả ứng cứu hoặc ghi nhận tai nạn đường bộ.",
        "S": "Nêu hỗ trợ cảnh sát hoặc an toàn giao thông.",
        "T": "Nêu giám sát hoặc điều phối luồng xe.",
        "I": "Khảo sát, kiểm tra hoặc xây dựng đường, cầu. Tách khỏi điều hành giao thông.",
        "B": "Chính sách, bối cảnh hoặc ví dụ gián tiếp.",
        "Q": "Cần xác nhận đối tượng đường bộ hoặc vai trò trực tiếp của drone.",
        "X": "Chỉ khớp từ khóa. Chưa chọn làm bằng chứng đường bộ.",
        "F": "Cụm khớp chỉ ở phần bị loại khi bỏ liên kết cuối bài.",
        "Z": "Mẫu đối chứng không khớp hai lượt. Chưa kết luận âm tính.",
    }
    control = random.Random(2026).sample(sorted(set(a) - set(hits), key=int), 100)
    pick = {"62142": 2, "82767": 1, "30408": 1, "64284": 1, "104141": 1, "110948": 2}
    phrases = {
        "103948": "roadways",
        "49055": "traffic jams",
        "30408": "detouring traffic",
        "45249": "road construction",
        "75101": "Interstate 25",
        "104884": "highway infrastructure",
        "111082": "vehicle crashes",
        "108384": "ground traffic",
        "106630": "vehicle crash",
        "96971": "car accidents",
        "70218": "survey roads",
        "106421": "accident scene",
        "53203": "accident reconstruction",
        "7503": "crane or train",
        "7239": "Highway 107",
        "5576": "car crash",
    }

    def road_row(k):
        r = a[k]
        line, b, c, t, e, u = raw[k]
        text = txt(k)
        matches = hits.get(k, [])
        code, note = old.get(k, (selected.get(k, "Z" if k in control else "X"), ""))
        if (
            matches
            and k not in old
            and all(text[i:j] not in c and text[i:j] not in t for i, j in matches)
        ):
            code = "F"
        if k in phrases:
            word = phrases[k]
            i = text.lower().index(word.lower())
            j = i + len(word)
        elif matches:
            i, j = matches[pick.get(k, 0)]
        else:
            i, j = 0, len(t)
        quote = text[
            max(len(t) + 1 if i > len(t) else 0, i - 96) : min(
                len(t) if i < len(t) else len(text), j + 112
            )
        ]
        return dict(
            post_id=k,
            jsonl_line=line,
            year=r["published_year"],
            original_road=r["is_road_traffic"],
            original_utm=r["is_traffic_utm"],
            road_evidence=r["road_evidence"],
            pool="flagged"
            if k in old
            else "control"
            if k in control
            else "pass2"
            if k in other
            else "pass1",
            ai_class=labels[code],
            ai_action=("keep" if k in old else "candidate")
            if code in "AST"
            else "separate"
            if code == "I"
            else "review"
            if code == "Q"
            else "exclude"
            if code in "BNF"
            else "unconfirmed",
            ai_reason=note or why[code],
            trigger=text[i:j] if matches else "",
            quote=quote,
            source="title" if i < len(t) else "body",
            title=t,
            url=u,
            manual_road="",
            notes="",
        )

    rr = [
        road_row(k) for k in roads + sorted(set(hits) - set(roads), key=int) + control
    ]
    print(Counter((x["pool"], x["ai_class"]) for x in rr))
    scope = {}
    for key in "M_105427_01 M_104077_01 M_90907_01 M_90907_02 M_90907_03 M_88310_01 M_71397_01 M_60259_01 M_52551_01 M_8555_01 M_6912_01".split():
        scope[key] = "literal"
    for key in "M_68422_01 M_68422_02 M_34505_01 M_12587_01 M_11525_01 M_11003_01 M_11003_02 M_11003_03 M_8250_01".split():
        scope[key] = "civil"
    for key in "M_110425_01 M_106962_01 M_105713_01 M_103922_01 M_103922_02 M_103915_01 M_101642_01 M_79482_01 M_77536_01 M_77150_01 M_73324_01 M_68993_01 M_68622_01 M_66718_01 M_66718_02 M_66573_01 M_66573_02 M_47205_01 M_46908_01 M_46908_02 M_12624_02 M_11709_01 M_9310_01 M_8037_01".split():
        scope[key] = "mixed"
    special = {
        "M_111512_01": "Yêu cầu trong bài thi, chưa xác nhận tải đã chở.",
        "M_111360_04": "Dự tính của Skyfly cho eVTOL cá nhân, không phải chi phí giao hàng.",
        "M_110425_01": "Ví dụ giả định về tỷ lệ tải, chưa phải thiết bị cụ thể.",
        "M_109647_01": "Ngưỡng yêu cầu của hợp đồng, không phải kết quả thử nghiệm.",
        "M_108845_01": "Đơn giá kiểm tra hạ tầng mỗi dặm, không phải mỗi đơn.",
        "M_106357_01": "Chuyến bay dự kiến, không gộp với kết quả đã đo.",
        "M_106321_01": "Kế hoạch trình diễn, chưa phải tải thực chở.",
        "M_106015_01": "Gộp cả nhiên liệu và hàng, không suy ra tải hàng.",
        "M_105361_02": "Dưới 10 USD/giờ là cận trên, không phải giá mỗi chuyến.",
        "M_104077_01": "Nguồn ghi six- to eight-hour. Số 8 chỉ là cận trên, cần giữ 6–8 giờ.",
        "M_103724_01": "Câu nêu 2 km VLOS và 10 km liên kết vô tuyến. Chưa thể gán 2 km cho liên kết.",
        "M_102584_01": "Nhận xét khái quát về FPV, chưa biết đây có phải cự ly liên kết.",
        "M_94397_01": "SkyTruck là biến thể chở hàng. Cờ chở khách theo bài SkyBus cần tách theo thiết bị, chưa rõ mức tự hành.",
        "M_94397_02": "Bài nêu cả hai biến thể, cần gán tầm bay đúng phương tiện.",
        "M_88001_01": "Câu trước nói về human courier. Đây là chi phí giao hàng bằng người.",
        "M_87650_02": "2:00 là thời gian còn lại. Phần 00 không phải thời gian bay.",
        "M_82839_01": "Bài mô tả hạ cánh hai lần do bão, chưa rõ thời lượng liên tục.",
        "M_81950_01": "Mức cho phép chứng nhận, chưa phải quan sát vận hành.",
        "M_80442_01": "Ngưỡng pháp lý kiểm soát xuất khẩu.",
        "M_60259_01": "Tầm hoạt động giả định cho một cấu hình dự kiến.",
        "M_56318_01": "Cụm 8- 100 pound gắn số lượng và khối lượng, không đủ căn cứ coi là khoảng tải 8–100 lb.",
        "M_8555_01": "Khái quát nhiều drone, không gán cho một mẫu thiết bị.",
        "M_6136_02": "Chi phí ước tính thiết kế theo giờ, không phải hóa đơn.",
    }
    delivery = {
        "M_111924_01": "best|Mức nhanh nhất quảng bá, không đại diện thời gian thường gặp.",
        "M_111128_01": "mean_bound|Trung bình thử nghiệm dưới 5 phút, không phải đúng 5 phút.",
        "M_110581_01": "mean|Trung bình đơn tới giao 18 phút, phân biệt với kỷ lục 5 phút.",
        "M_109355_01": "bound|Nhiều lần dưới 3 phút, không có phân phối hay trung bình.",
        "M_108483_01": "estimate|Trung vị ước tính khoảng 4 phút cho AED.",
        "M_103471_01": "survey|Kỳ vọng của người tiêu dùng, không phải thời gian giao.",
        "M_101141_01": "best|Mốc dịch vụ as little as, không phải trung bình hay kỷ lục.",
        "M_98456_01": "promise|Tùy chọn dịch vụ dưới 60 phút, không có thời gian đo.",
        "M_96913_01": "estimate|Kỳ vọng khoảng 10 phút cho tuyến 10 dặm.",
        "M_95768_01": "mean|Trung bình được báo cáo của dịch vụ Kyte.",
        "M_86004_02": "test_bound|Kết quả thử trong vòng 20 phút, không phải trung bình.",
        "M_82366_01": "best|Khả năng giao nhanh cho đơn đủ điều kiện.",
        "M_68422_01": "mean|Trung bình dân sự của Zipline, xem cùng M_65240_01 trước khi đếm.",
        "M_65240_01": "mean|Trung bình Zipline, có thể trùng chỉ số với M_68422_01.",
        "M_12906_01": "promise|Nhắc lại kế hoạch giao hàng từng công bố năm 2013.",
        "M_12517_01": "promise|Cam kết phụ thuộc việc ra mắt dịch vụ.",
        "M_10341_02": "forecast_range|Dự báo từ 90 phút tới 3 giờ, chỉ trích 90 phút làm mất cận trên.",
    }
    change = {
        "M_111512_01": "unclear",
        "M_110425_01": "unclear",
        "M_109647_01": "unclear",
        "M_103724_01": "unclear",
        "M_94397_01": "unclear",
        "M_88001_01": "non_drone",
        "M_56318_01": "unclear",
    }
    mil = re.compile(
        r"\b(?:military|army|navy|air force|combat|battlefield|armed forces|loitering munition\w*|reconnaissance|warfare|soldiers?|pentagon|mq-9|rq-4)\b",
        re.I,
    )

    def metric(r):
        k = r["metric_id"]
        pid = r["post_id"]
        line, b, cut, t, e, u = raw[pid]
        q = r["evidence_text"]
        source = match(r)
        where = t if source == "title" else b
        ix = where.find(q[:447] if source == "prefix447" else q)
        if ix < 0:
            where = cut
            ix = where.index(q[:447])
        context = where[max(0, ix - 150) : ix + len(q) + 110]
        trigger = ""
        domain = scope.get(k, "flagged" if r["is_military"] == "True" else "unflagged")
        if r["is_military"] == "True":
            fields = " ".join([q, t, e])
            hit = mil.search(fields)
            assert hit, k
            trigger = fields[max(hit.start() - 28, 0) : hit.end() + 32]
        reason = special.get(k, r["context_reason"])
        if domain == "literal":
            reason += " Có thể khớp từ ẩn dụ, động từ, phủ định hoặc tên công ty. Kiểm tra cụm gây cờ."
        if domain == "civil":
            reason += " Có dấu hiệu mục đích dân sự trong bài có nhắc quân sự. Xét đúng thiết bị."
        if domain == "mixed":
            reason += " Chủ thể hoặc phạm vi sử dụng cần xác nhận riêng."
        basis = ""
        if k in delivery:
            basis, d = delivery[k].split("|")
            reason = d + " " + reason
        if k == "M_8399_01":
            reason += (
                " Hai thiết bị Walkera QR X350 và Phantom 2 cùng 25 phút. Đề nghị tách."
            )
        if k == "M_81456_02":
            reason += " Kết quả và ước lượng cùng số liệu."
        if k == "M_53186_01":
            reason += " Có câu nêu almost, cần giữ sắc thái xấp xỉ."
        ai = change.get(k, r["value_context"])
        return dict(
            metric_id=k,
            post_id=pid,
            jsonl_line=line,
            needs_review=r["needs_review"],
            metric_type=r["metric_type"],
            value_original=r["value_original"],
            unit_original=r["unit_original"],
            normalized_value=r["normalized_value"],
            normalized_unit=r["normalized_unit"],
            is_valid=r["is_valid"],
            is_military=r["is_military"],
            is_passenger_evtol=r["is_passenger_evtol"],
            flag_reason=r["flag_reason"],
            value_context=r["value_context"],
            ai_context=ai,
            ai_action="recheck_label"
            if k in change
            else "review_detail"
            if k in special or k in scope or basis or int(r["source_count"]) > 1
            else "retain_provisionally",
            ai_reason=reason,
            delivery_basis=basis,
            scope_check=domain,
            military_trigger=trigger,
            source_match=source,
            evidence_text=q,
            source_context=context,
            source_metric_ids=r["source_metric_ids"],
            title=t,
            url=u,
            manual_context="",
            notes="",
        )

    review = [metric(r) for r in mm]
    assert len(review) == 238 and len(set(x["metric_id"] for x in review)) == 238
    assert all(
        key in {x["metric_id"] for x in review} for key in [*scope, *special, *delivery]
    )
    print(Counter(x["ai_action"] for x in review if x["needs_review"] == "True"))
    print(
        Counter(x["scope_check"] for x in review),
        Counter(x["delivery_basis"] for x in review),
    )
    print(Counter(x["source_match"] for x in review if x["needs_review"] == "True"))
    merged = []
    for g in groups:
        items = [m0[k] for k in g["source_metric_ids"].split(" | ")]
        assert all(r["normalized_value"] and r["normalized_unit"] for r in items)
        assert (
            len(set((r["normalized_unit"], r["normalized_value"]) for r in items)) == 1
        )
        for r in items:
            merged.append(
                dict(
                    group_id=g["metric_id"],
                    **r,
                    source_match=match(r),
                    jsonl_line=raw[r["post_id"]][0],
                    url=a[r["post_id"]]["url"],
                    ai_check={
                        "8399": "different_models",
                        "81041": "hours_to_minutes",
                        "53186": "approximation",
                        "81456": "result_vs_estimate",
                    }.get(g["post_id"], "same_numeric_value"),
                )
            )
    assert len(merged) == 33

    def export(name, rows, key):
        path = out / (name + ".csv")
        assert rows and len(rows) == len({r[key] for r in rows})
        with path.open("x", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0])
            w.writeheader()
            w.writerows(rows)
        with path.open(encoding="utf-8-sig", newline="") as f:
            assert list(csv.DictReader(f)) == [
                {k: str(v) for k, v in r.items()} for r in rows
            ]
        print(name, len(rows))

    # Follow-up after reading the control sample. Keep the initial pools fixed.
    followup = {
        "7992": ("flood-prone intersection", "I", "Lập mô hình 3D nút giao dễ ngập."),
        "12383": (
            "illegally parked cars",
            "S",
            "Phát hiện ô tô đỗ sai quy định bằng hình ảnh drone.",
        ),
        "43107": ("roads and bridges", "I", "Hỗ trợ tái thiết cầu đường sau bão."),
        "62779": (
            "road and bridge inspections",
            "I",
            "Kiểm tra cầu đường bằng các chuyến bay tuyến dài.",
        ),
        "94455": (
            "assist motorists",
            "S",
            "Bằng sáng chế đề xuất hỗ trợ xe hết điện, chưa xác nhận triển khai.",
        ),
        "97022": (
            "roads and bridges",
            "I",
            "Giám sát xây dựng cầu đường theo thiết kế.",
        ),
        "98244": (
            "cars in the lot",
            "Q",
            "Nhận dạng ô tô trong bãi, cần xác nhận nguồn ảnh và phạm vi đường tư.",
        ),
        "100423": (
            "roads and bridges",
            "I",
            "Đánh giá ảnh hưởng sạt lở tới cầu đường.",
        ),
        "110874": (
            "roads and bridges",
            "I",
            "Đánh giá khả năng lưu thông an toàn sau động đất.",
        ),
    }
    additional = []
    for pid, (term, code, note) in followup.items():
        assert pid not in hits
        line, body, _, title, _, url = raw[pid]
        start = body.index(term)
        additional.append(
            dict(
                post_id=pid,
                jsonl_line=line,
                in_control=pid in control,
                ai_class=labels[code],
                ai_reason=note,
                quote=body[max(0, start - 90) : start + len(term) + 100],
                title=title,
                url=url,
                manual_road="",
                notes="",
            )
        )
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    export("road_followup", additional, "post_id")
    export("road_flagged", [x for x in rr if x["pool"] == "flagged"], "post_id")
    export(
        "road_candidates", [x for x in rr if x["ai_action"] == "candidate"], "post_id"
    )
    export(
        "road_screening",
        [
            x
            for x in rr
            if x["pool"] in ("pass1", "pass2") and x["ai_action"] != "candidate"
        ],
        "post_id",
    )
    export("road_control", [x for x in rr if x["pool"] == "control"], "post_id")
    export(
        "metrics_review",
        [x for x in review if x["needs_review"] == "True"],
        "metric_id",
    )
    export(
        "delivery_valid",
        [
            x
            for x in review
            if x["metric_type"] == "delivery_time" and x["is_valid"] == "True"
        ],
        "metric_id",
    )
    export(
        "operating_cost",
        [x for x in review if x["metric_type"] == "operating_cost"],
        "metric_id",
    )
    export("merged_review", merged, "metric_id")
    export(
        "evidence_index",
        [
            dict(
                metric_id=k,
                post_id=r["post_id"],
                jsonl_line=raw[r["post_id"]][0],
                match=match(r),
            )
            for k, r in m0.items()
        ],
        "metric_id",
    )


if __name__ == "__main__":
    main()
