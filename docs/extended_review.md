# Rà soát mở rộng trước khi làm sạch lần hai

**30/12/2026 · Đề xuất AI chờ đối chiếu thủ công.** Toàn kỳ từ 09/03/2014 đến 23/12/2026 UTC, theo bài đăng DRONELIFE. Giữ nguyên dữ liệu và nhãn ở d455ac9. Mục tiêu là tìm bài và trích dẫn cần xét lại. Không dùng số ứng viên dưới đây để thay KPI.

## 1. Đọc kết quả theo nhiệm vụ

| Mở phiếu | Phạm vi | Việc cần xem |
|---|---:|---|
| [Đường bộ đã gắn cờ](../data/review/extended/road_flagged.csv) | 53 bài | Đọc ai_reason và quote của từng bài. Ưu tiên review, exclude và separate. |
| [Ứng viên qua hai lượt quét](../data/review/extended/road_candidates.csv) | 100 bài | Xác nhận drone có nhiệm vụ trực tiếp, phân biệt mô tả, đề xuất và triển khai. |
| [Bổ sung sau kiểm tra đối chứng](../data/review/extended/road_followup.csv) | 9 bài | Xem 12383 và 94455 trước. Hai bài trong bảng cũng nằm ở mẫu đối chứng. |
| [Các kết quả khớp còn lại](../data/review/extended/road_screening.csv) | 897 bài | Lọc review để xem 72 trường hợp mơ hồ và separate để xem 34 bài về hạ tầng. |
| [Đối chứng](../data/review/extended/road_control.csv) | 100 bài | Mẫu từ các bài không khớp hai lượt đầu. Đọc kết quả bổ sung theo post_id. |
| [Thông số cần review](../data/review/extended/metrics_review.csv) | 223 dòng từ 176 bài | Ưu tiên recheck_label, sau đó review_detail. Xem source_context và military_trigger. |
| [Thời gian giao hợp lệ](../data/review/extended/delivery_valid.csv) | 16 dòng | Xem delivery_basis trước khi so sánh. |
| [Chi phí](../data/review/extended/operating_cost.csv) | 5 dòng | Tách đối tượng và mẫu số chi phí. |
| [Nguồn gộp](../data/review/extended/merged_review.csv) | 33 dòng từ 16 bài | Nhóm theo group_id rồi so thiết bị và điều kiện. |
| [Đối chiếu bằng chứng](../data/review/extended/evidence_index.csv) | 1.046 ID nguồn | Tra ID gốc và vị trí dòng JSONL. |

Các bảng có giao nhau. Đối chiếu bài theo post_id, thông số sạch theo metric_id, thông số gốc theo từng ID trong source_metric_ids. jsonl_line bắt đầu từ 1, tính cả metadata. Các cột manual và notes để trống. Nếu đã đánh giá trong [phiếu 50 dòng](../data/review/review_working.csv), ưu tiên bảo toàn ý kiến đó khi nối theo khóa. Xem [hướng dẫn điền nhãn](review_findings.md). Phân loại ở đây chỉ xét mức liên quan đường bộ, độc lập với UTM/AAM.

## 2. Toàn bộ 53 bài có cờ đường bộ

Định nghĩa hẹp được đề xuất cho biểu đồ chính là drone trực tiếp theo dõi hoặc điều phối xe, hỗ trợ an toàn, thực thi luật, ứng cứu hoặc tái dựng tai nạn đường bộ. Hạ tầng đường và cầu có thể dùng cho biểu đồ riêng. Quy tắc này tính cả mô tả ứng dụng tiềm năng, không xác nhận có triển khai thực tế.

| Kết quả | Bài | Diễn giải |
|---|---:|---|
| keep | 24 | 14 bài về sự cố, 5 về giám sát hoặc điều phối, 5 về an toàn hoặc thực thi. |
| separate | 10 | Khảo sát, xây dựng, kiểm tra cầu đường. Ví dụ 30408 mô tả giảm phân luồng khi kiểm tra cầu. |
| review | 7 | Chưa đủ căn cứ hoặc phạm vi chưa rõ. Ví dụ 105326 nói về luồng xe trong khu phục vụ nhà hàng. |
| exclude | 12 | 6 bài chỉ nêu bối cảnh và 6 trường hợp ngoài phạm vi trực tiếp. Ví dụ 79416 là hành lang bay, 102891 nhắc tên cơ quan, 13016 là quay phong cảnh. |

Khác biệt so với mẫu ban đầu có thể do phạm vi. Ví dụ 30408 có liên quan đường bộ nhưng được xếp vào hạ tầng ở đây. Cờ máy của bài vẫn giữ nguyên.

## 3. Tìm bài bị bỏ sót

Từ 11.574 bài, bỏ 53 bài đã gắn cờ khi lập danh sách mới. Trên 11.521 bài còn lại, lượt đầu tìm các cụm giao thông, va chạm, an toàn, cao tốc và mặt đường trong tiêu đề và toàn văn đã bỏ HTML. Lượt hai tìm thêm tình huống điều phối, điều tra, khảo sát đường và truy đuổi ở những bài chưa khớp. Cụm tiếng Anh cụ thể có trong [script](../src/02_extended_review.py).

- Lượt đầu có 610 bài, lượt hai thêm 387. Tổng 997 bài duy nhất. Trong đó có **100 ứng viên trực tiếp**, gồm 60 sự cố, 34 giám sát và 6 an toàn. Lượt đầu đóng góp 90, lượt hai thêm 10.
- 897 bài khác gồm 34 hạ tầng, 72 cần xem, 11 bối cảnh, 28 chỉ khớp phần cuối trang đã loại và 752 chỉ có tín hiệu từ khóa. Nhóm 752 chưa được xác minh riêng từng bài. Không coi đây là 752 kết quả âm tính đã xác nhận.
- Trên 10.524 bài không khớp, lấy 100 ID ngẫu nhiên sau khi sắp xếp dạng số, seed 2026. Rà thêm các từ như road, bridge, police, parking, vehicles và traffic trong ngữ cảnh. Bài 62779 có nội dung kiểm tra cầu đường, 98244 nói về đếm ô tô tại bãi. Đây là lý do mở rộng từ khóa. Không dùng mẫu để tính độ nhạy của bộ lọc.
- Tìm bổ sung ở phần không khớp bằng các cụm về nút giao, người lái, cầu đường và xe đỗ. Giữ 9 bài đáng xét gồm **2 ứng viên trực tiếp**, 6 hạ tầng, 1 chưa rõ. Bảng followup ghi các kết quả được chọn, có 2 bài giao với control. Tổng danh sách trực tiếp mới là **102 ID khác nhau**, ngoài 53 bài cũ.

### Những bài nên đối chiếu trước

| post_id | Bằng chứng ngắn | Nhận định |
|---:|---|---|
| 30425 | “traffic patrol on congested streets and highways” | Tuần tra giao thông tại Ấn Độ. |
| 32444 | “traffic is getting choked on the expressway” | Drone giúp xác định lúc cần điều thêm cảnh sát. |
| 51605 | “investigate traffic accidents” | Điều tra tai nạn và cải thiện luồng xe. |
| 92564 | “Following the report of a traffic accident” | Điều drone đến hiện trường sau tin báo. |
| 107901 | “pre-COVID drone traffic monitoring” | Bài so sánh drone với camera cố định. Vẫn liên quan dù kết quả không ưu thế. |
| 12383 | “identify illegally parked cars” | Phát hiện xe đỗ sai quy định. |
| 94455 | “assist motorists who are stranded” | Bằng sáng chế hỗ trợ xe hết điện. Chỉ dùng như ý tưởng. |

Không cộng 102 vào 53 để công bố số chính thức. Một bản tin có thể nhắc ứng dụng trong một câu hoặc nhắc lại cùng dự án ở bài khác. Các đoạn quote chỉ là cửa sổ ngữ cảnh, đôi khi cần đọc thêm phần thân. Quét từ khóa có thể bỏ sót cách diễn đạt khác và có thể lẫn giao thông hàng không. Chưa có nhãn độc lập để tính precision hay recall.

## 4. Rà từng thông số có needs_review

Trong 1.029 dòng sạch, 223 dòng cần xem gồm 100 dòng chưa hợp lệ, 108 dòng hợp lệ có cờ quân sự và 15 dòng hợp lệ còn cờ khác. Kiểm tra được 217 câu trong thân, 4 trong tiêu đề, 2 khớp phần còn lại sau cắt. Nhãn đề xuất dựa trên ngữ cảnh, điều kiện đo và cờ máy. **143 dòng tạm giữ**, **73 dòng cần xem chi tiết**, **7 dòng đề xuất xem lại nhãn**. Tạm giữ không có nghĩa là đưa vào phân tích hoặc đã được người xác nhận. Những dòng không có ngoại lệ riêng được giữ lý do từ quy tắc cũ để đối chiếu.

| ID | Cờ hiện tại → đề xuất | Căn cứ |
|---|---|---|
| M_111512_01 | per_flight_spec → unclear | Phải mang 100 lb theo yêu cầu bài thi, chưa chứng minh kết quả. |
| M_110425_01 | per_flight_spec → unclear | Ví dụ giả định về tải 1.000 lb. |
| M_109647_01 | per_flight_spec → unclear | Ngưỡng yêu cầu hợp đồng, chưa phải kết quả thử. |
| M_103724_01 | other_range → unclear | 2 km theo VLOS và 10 km liên kết vô tuyến là hai đại lượng. |
| M_94397_01 | non_drone → unclear | 4,5 tấn nói về SkyTruck chở hàng trong bài cũng có SkyBus chở người. Cần xác minh biến thể. |
| M_88001_01 | unclear → non_drone | 10 USD mỗi đơn cho người giao hàng ở ngoại ô. |
| M_56318_01 | per_flight_spec → unclear | Chuỗi “8- 100 pound” có thể gộp số lượng và khối lượng. Không dùng trung điểm như tải trọng. |

### Cờ quân sự và lỗi số

Có 113 dòng gắn cờ quân sự trong mẫu 223. Trong đó 11 dòng có dấu hiệu khớp nghĩa khác (literal), 9 có ngữ cảnh dân sự cần tách (civil), 24 có mục đích hỗn hợp hoặc khó xác nhận (mixed), 69 tạm giữ cờ (flagged). Đây là mức ưu tiên rà soát. Không tự động đảo cờ. Ví dụ “Swiss Army Knife”, “combat wildfires” và “army of drones” có thể gây loại nhầm dữ liệu dân sự.

Ngoài 7 đề xuất nhãn, M_104077_01 chỉ lấy 8 giờ từ khoảng 6–8 giờ. M_87650_02 trích 00 từ 2:00 thời gian còn lại. Cần kiểm tra riêng hai dạng này trước khi tính toán.

## 5. Các nhóm bổ sung

- **Thời gian giao** có 16 dòng hợp lệ toàn tập. Chỉ 4 dòng nêu trung bình bằng một số cụ thể, 1 nêu trung bình dưới ngưỡng, 3 nêu mức nhanh có thể đạt, 3 là cam kết, 2 là ước tính, 1 là ngưỡng mô tả, 1 là ngưỡng thử nghiệm và 1 là khoảng dự báo. M_10341_02 ghi 90 phút đến 3 giờ nhưng chỉ trích 90. M_68422_01 và M_65240_01 cùng mô tả Zipline trung bình 30 phút. Không suy ra hai phép đo độc lập.
- **Bài logistics có thể bị bỏ sót**. Bài 95768 có tiêu đề về Kyte Drone Delivery và thông số trung bình 24 phút nhưng is_delivery_cargo = 0. Ngược lại, M_68422_01 bị gắn cờ quân sự dù câu nêu rõ “In Zipline’s civilian work”. Hai bộ lọc này giải thích vì sao nhóm logistics hợp lệ không có cờ quân sự hiện chỉ còn 14/16 dòng.
- **Chi phí**. Cả 5 dòng đang không hợp lệ. Các cơ sở gồm theo giờ, theo dặm và theo đơn của người giao. Giữ ngoài KPI chi phí một chuyến.
- **Gộp thông số**. Đối chiếu 33 dòng gốc trong 16 nhóm. Cùng đơn vị và giá trị sau quy đổi, không có khoảng khác biên. Bài 8399 gộp Walkera QR X350 với Phantom 2 cùng 25 phút. Bài 81041 là 4 giờ và 240 phút của cùng HT-100. Xem [kết quả chi tiết trước đó](review_findings.md).

## 6. Kiểm tra lại và giới hạn

Từ thư mục repo, chạy `python -B src/00_inventory.py` và `python -B src/02_extended_review.py data/review/check_02` với đường dẫn đầu ra **chưa tồn tại**. Không dùng tùy chọn -O vì các phép kiểm tra dùng assert. Script thứ hai tái lập việc nối nguồn, tìm ứng viên và xuất các quyết định AI đã ghi theo ID của bộ dữ liệu này. Nó không tự suy ra nhãn cho dữ liệu mới. Danh sách bổ sung được lưu theo ID sau rà soát, không phải bộ phân loại tổng quát.

Đã so tiêu đề, trích đoạn và URL của 11.574 bài với JSONL full. Đã truy ngược 1.029 thông số sạch tới 1.046 ID nguồn, khớp 1.027 câu trong nội dung, 11 trong tiêu đề, 8 theo 447 ký tự trước dấu cắt. Dùng cùng hàm xử lý HTML của crawler. Phép kiểm tra này xác nhận xuất xứ, không xác minh độc lập tuyên bố trong bài. Không có bước crawl mới, chạy lại clean, sửa dữ liệu gốc, hay tạo dashboard ở đợt này.
