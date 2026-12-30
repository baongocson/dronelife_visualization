# Rà soát mẫu DroneLife · Giai đoạn 02

30/12/2026 · **Đề xuất của AI, chưa có đánh giá thủ công.** Dữ liệu nguồn từ 09/03/2014 đến 23/12/2026 UTC. Các bài trong mẫu được đăng từ 18/09/2014 đến 17/08/2026 UTC. Không thay nhãn hay tính lại KPI trong bước này.

## 1. Cách kiểm tra và kết quả

[Phiếu làm việc](../data/review/review_working.csv) giữ nguyên 23 cột, thứ tự và 50 dòng của [mẫu ban đầu](../data/clean/review_50.csv). Không tìm thấy bản review khác trong project. Bản đã lưu có cả 50 ô trống ở mỗi cột manual_context, manual_road và notes.

- Đọc [JSONL full](../data/dronelife/raw_sanitized_full.jsonl) theo post.id. Cột jsonl_line đếm dòng từ 1, kể cả metadata. Đối chiếu URL với link và so tiêu đề, trích đoạn sau khi xử lý HTML bằng hàm của crawler. Cả 50 bài khớp. Mỗi ai_quote có mặt trong toàn văn đã chuyển thành văn bản. Không kiểm tra trực tiếp trên web.
- Với 35 thông số, nối metric_id về CSV gốc và bảng sạch rồi kiểm tra post_id, loại, giá trị, đơn vị và bằng chứng. source_match = body ở 34 dòng khớp toàn bộ trích dẫn. M_10150_01 có nhãn body_prefix_447 vì crawler giới hạn 450 ký tự. Đã khớp 447 ký tự trước dấu ba chấm và kiểm tra ngữ cảnh bộ thu điều khiển. Với 15 bài, source_match = article chỉ việc đối chiếu bài theo post_id.
- Cột machine_label của bài phản ánh cặp cờ đường bộ và UTM/AAM. Đối chiếu AI yêu cầu nội dung phải mô tả nhiệm vụ liên quan đường bộ hoặc hoạt động quản lý không phận, di chuyển trên không. UTM/AAM là nhóm rộng theo [quy ước nghiên cứu](research_questions.md), gồm cả taxi bay. Không suy ra một bài về AAM có triển khai hệ thống UTM.
- Mẫu phân tầng gồm 35 thông số, 10 bài mang cờ đường bộ và 5 bài UTM không mang cờ đường bộ. Không dùng kết quả này để ước lượng độ chính xác toàn bộ dữ liệu. AI có thấy nhãn máy trước khi đánh giá.

| Đơn vị | Cùng nhãn | Đề xuất nhãn khác | Thiếu căn cứ thay cho nhãn máy | Ưu tiên P1 |
|---|---:|---:|---:|---:|
| 35 trích dẫn | 35 | 0 | 0 | 4 |
| 15 bài | 9 | 3 | 3 | 6 |

Trong 35 trích dẫn có 20 per_flight_spec và 3 ở mỗi nhóm còn lại. Cùng nhãn gồm cả 3 dòng mà hai bên đều chọn unclear. Việc thống nhất ngữ cảnh không xác nhận mọi số đo phù hợp để tính trung vị.

## 2. Bảng bất đồng và thiếu bằng chứng

Số thứ tự dùng sample_no trong CSV, không tính hàng tiêu đề. Đọc thêm ai_quote và ai_reason trong phiếu. Cột ai_uncertain đánh dấu cần cân nhắc, độc lập với việc nhãn có khác máy hay không.

| Mẫu | post_id | Máy → AI | Căn cứ và điểm cần chốt |
|---:|---:|---|---|
| 2 | 106421 | road → utm_aam | “accident scene” không xác định loại tai nạn. Có giám sát không phận thấp bằng cảm biến hỗ trợ BVLOS. Nếu chỉ nhận hệ thống điều phối chính thức, chọn unclear. |
| 11 | 98743 | utm_aam → unclear | “urban command center” điều hành đội drone ứng cứu. Chưa thấy bằng chứng về quản lý không lưu hoặc di chuyển hành khách. |
| 12 | 30408 | both → road | “detouring traffic” nằm trong mô tả kiểm tra cầu và giảm phân luồng. Câu về FAA chỉ nêu quy định chung. Cần thống nhất có tính nhiệm vụ hạ tầng làm thay đổi luồng xe. |
| 14 | 49055 | road → utm_aam | “watching traffic jams from above” là góc nhìn của khách taxi bay. Không có nhiệm vụ giám sát ùn tắc. |
| 35 | 15636 | road → unclear | “monitor temples and expressways” đề cập bảo vệ dịp lễ. Chưa rõ nhiệm vụ xử lý giao thông. |
| 41 | 7503 | road → unclear | “a crane or train” minh họa tai nạn trên diện rộng. Thiếu bằng chứng liên quan đường bộ. |

**Bốn thông số ưu tiên dù cùng nhãn**

| Mẫu | ID | Điều cần người xem xét |
|---:|---|---|
| 6 | M_68993_01 | VAPOR mang đến 10 lb. Bài có cả ứng dụng doanh nghiệp và quân sự. Xem lại phạm vi khi loại theo cờ quân sự. |
| 24 | M_109254_03 | “more than 60 minutes” là cận dưới. Nếu đưa vào thống kê, cần lưu quan hệ lớn hơn hoặc tách khỏi số đo chính xác. |
| 31 | M_82839_01 | Có tuyên bố “continuous flight” nhưng bài cũng nêu hai lần hạ cánh vì bão. Giữ unclear khi chưa xác định được thời lượng từng lượt. |
| 44 | M_103922_01 | Tải 5 lb của APEX được nêu trong bài về cả quân sự và thực thi pháp luật. Rà lại quy tắc chọn thông số dân sự. |

## 3. Hướng dẫn người đánh giá

1. Dùng review_working.csv, giữ mã hóa UTF-8 và ID dạng văn bản. Lọc ai_priority = P1 trước (10 dòng), sau đó P2 (40 dòng). Có thể ẩn nhãn máy và cột AI để đọc nguồn độc lập. Dùng jsonl_line và post_id để xem lại content_rendered, nhất là câu trước và sau trích dẫn.
2. Với review_type = metric, chỉ điền manual_context. Chọn per_flight_spec cho thông số thiết bị hoặc một lần giao, cumulative_total cho tổng nhiều chuyến, pilot_requirement cho giờ đào tạo hoặc điều kiện phi công, non_drone cho đối tượng ngoài phạm vi như eVTOL chở khách, other_range cho tầm tín hiệu hoặc thiết bị phụ trợ, unclear khi chưa đủ căn cứ.
3. Với review_type = article, chỉ điền manual_road. Dùng road cho nhiệm vụ giao thông đường bộ, utm_aam cho không phận hoặc AAM, both khi có hai bằng chứng độc lập, unclear nếu chưa đủ. Đây là quy ước đề xuất cho phiếu, giữ nguyên hai cờ gốc.
4. Ghi vào notes đoạn dẫn, lý do và điểm cần thảo luận. Ô trống nghĩa là chưa đánh giá. unclear nghĩa là đã đọc nhưng chưa đủ bằng chứng. Dùng review_type cùng metric_id hoặc post_id để đối chiếu sau khi sắp xếp. Chưa tự động chuyển nhãn AI vào dữ liệu clean.

## 4. Kiểm tra riêng ngoài mẫu 50

### Năm chi phí và lỗi thời gian

Đối chiếu toàn bộ sáu câu với JSONL full. Cả sáu dòng có is_valid = False. Đơn vị dưới đây giữ theo từng nguồn. Không quy đổi thành chi phí một chuyến.

| ID | Dòng JSONL | Căn cứ | Đề xuất |
|---|---:|---|---|
| M_111360_04 | 11506 | Skyfly Axe, “approximately $90 per flight hour”, dự tính của hãng | Giữ non_drone theo phạm vi loại phương tiện cá nhân chở người. |
| M_108845_01 | 10862 | “closer to $200 per mile” cho drone kiểm tra tiện ích | Có thể lưu làm bối cảnh kiểm tra hạ tầng, tách khỏi trực thăng và giao hàng. |
| M_105361_02 | 9974 | Transition, “under $10 per hour” cho ứng dụng quốc phòng và thương mại | Lưu dấu nhỏ hơn nếu dùng về sau. Không coi 10 USD là chi phí thực đo. |
| M_88001_01 | 7835 | “human courier” ở câu trước giải thích “about $10 per delivery” | Đề xuất đổi unclear thành non_drone cho đối tượng giao hàng bằng người. Không gán giá này cho Flytrex. |
| M_6136_02 | 614 | Trident, “$17,000 per flight hour” trong cuộc thi thiết kế UAV | Ước tính thiết kế, chưa có dữ liệu vận hành thương mại. |
| M_87650_02 | 7800 | “2:00 minutes of flight time left” khi máy buộc hạ cánh | Bộ trích lấy nhầm 00. Đây là thời gian còn lại. Chặn trích một phần chuỗi thời gian và không sửa thành thời lượng bay 2 phút. |

### 16 nhóm gộp, 33 dòng nguồn

[Bảng truy vết từng dòng](../data/review/merged_sources.csv) lưu ID đại diện, từng ID nguồn, câu gốc, URL và dòng JSONL. Kiểm tra theo source_metric_ids trên toàn bộ nhóm có source_count > 1. Cả 33 giá trị gốc đều là số đơn, nên không có nhóm khác biên nhưng trùng trung điểm. Không phát hiện nhóm trộn đơn vị sau chuẩn hóa. Trong 16 nhóm, 15 chỉ khác cách viết đơn vị, 1 cần đổi giờ sang phút. Số bằng nhau chưa đủ chứng minh hai câu cùng mô tả một thiết bị.

| Bài | Quan sát | Xử lý đề xuất cho bước 03 |
|---|---|---|
| 81041 | 4 Hour và 240 minutes, 240 minute cùng nói về HT-100 | Giữ một giá trị 240 phút và truy vết cả ba câu. |
| 8399 | M_8399_01 ghi 25 minutes cho Walkera QR X350 không gắn camera. M_8399_03 ghi 25 min cho Phantom 2. | **Tách hai thiết bị** khi sửa quy tắc. Tránh gộp chỉ theo bài, loại và giá trị. |
| 53186 | “almost 2 hours” và “2 hour flight endurance” | Giữ sắc thái xấp xỉ khi tổng hợp. |
| 81456 | Một câu nêu kết quả 3 giờ, câu kia dùng 3 giờ trong ước tính | Giữ liên kết nguồn, tránh đếm làm hai phép đo. |

Với các nhóm còn lại, same_numeric_value chỉ ghi nhận bằng nhau về số sau chuẩn hóa. Ở bước 03 nên kiểm tra đơn vị, hai biên và thiết bị trước khi gộp. Nếu thiếu định danh thiết bị, giữ bằng chứng để rà soát. Thử lại các trường hợp trên ở thư mục riêng và đối chiếu thay đổi trước khi cập nhật bảng sạch.
