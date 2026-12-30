# Drone trong giao thông và logistics qua bài viết DRONELIFE

Giai đoạn 01 · Kiểm kê ngày 30/12/2026 · Dữ liệu tại d455ac9

Nhóm có thể đo **tỷ trọng đưa tin** và mô tả thông số xuất hiện trong bài. Một bài có thể nhắc nhiều thiết bị hoặc dự án, và nhiều bài có thể cùng đưa tin về một dự án. Vì vậy, mọi số đếm chủ đề dưới đây dùng post_id duy nhất. Các mốc toàn kỳ giúp đánh giá tính khả thi trước khi rà soát nhãn, chưa phải kết luận về xu hướng.

## Phạm vi chung

- Dùng articles_clean cho câu hỏi 1–3. Chỉ nối metrics_clean qua post_id khi cần thông số ở câu 4. Xem [từ điển, kiểm kê và phạm vi xác minh](data_dictionary.md).
- Kỳ quan sát từ 09/03/2014 đến 23/12/2026 UTC. Hiển thị toàn kỳ với dấu hiệu năm thiếu, so sánh năm trọn vẹn trong 2015–2025. Có bài trong cả 12 tháng chưa đảm bảo đã thu đủ mọi bài.
- L = is_delivery_cargo bằng 1, R = is_road_traffic đúng, U = is_traffic_utm bằng 1. U bao gồm quản lý không phận và AAM. Ba cờ có thể đồng thời đúng. Giữ cả bài chưa phân loại trong mẫu số toàn trang. Không loại hàng loạt bài cần xem xét.
- Khi mẫu số bằng 0, để trống tỷ lệ và nêu lý do. Hiển thị số bài cạnh tỷ lệ. Mọi biểu đồ dưới đây là đề xuất cho các giai đoạn sau.

## 1. Khi tổng lượng bài thay đổi, tỷ trọng bài về logistics, đường bộ và UTM thay đổi thế nào theo năm?

| Thành phần | Thiết kế |
|---|---|
| Trường | post_id, published_date_utc, published_year và ba cờ L, R, U |
| Bộ lọc và mẫu số | Cùng năm UTC. Mẫu số là toàn bộ bài năm đó, kể cả bài ngoài ba nhóm. Toàn kỳ có 11.574 bài, gồm 944 bài L, 53 bài R, 807 bài U. |
| Cách tính | Với từng nhóm, chia số bài mang cờ cho tổng bài cùng năm rồi nhân 100. Lấy tỷ trọng năm sau trừ năm trước để đo chênh lệch điểm phần trăm. Tính riêng hợp ba nhóm bằng điều kiện OR. |
| Biểu đồ | Hai biểu đồ cùng trục thời gian. Cột cho số bài toàn trang và đường theo từng nhóm cho tỷ trọng. Ghi rõ thang đo nếu tách nhóm đường bộ. |
| Hạn chế và thu hẹp | Tần suất xuất bản và cách gắn thẻ có thể thay đổi. Khi số bài quá ít để diễn giải biến động, công bố số đếm và gộp theo giai đoạn có ghi rõ mốc. Tính lại tỷ trọng từ tổng tử và mẫu, tránh lấy trung bình tỷ lệ năm. |

## 2. Ba nhóm giao nhau ra sao và có bằng chứng nào về ứng dụng trên đường bộ?

| Thành phần | Thiết kế |
|---|---|
| Trường | post_id, L, R, U, road_evidence, title, excerpt_text, tags, categories_all, url và content_rendered trong bản full khi cần |
| Bộ lọc và mẫu số | Xét hợp ba nhóm gồm 1.682 bài toàn kỳ cho cơ cấu giao nhau. Rà nội dung trên 53 bài có cờ R. Để đếm trường hợp sử dụng, nêu số bài đã đọc và số bài đủ bằng chứng. |
| Cách tính | Chia theo 7 tổ hợp cờ loại trừ nhau. Kiểm tra chéo bằng giao từng cặp có tính cả giao ba. L∩R = 7, L∩U = 111, R∩U = 7 và cả ba = 3. Vì vậy R∩U riêng có 4 bài. |
| Kiểm chứng nội dung | Ghi post_id, URL, đoạn trích ngắn và lý do cho từng trường hợp như giám sát ùn tắc hoặc tái dựng tai nạn nếu có bằng chứng. Tách trường hợp chưa rõ. Nếu một bài có nhiều ứng dụng, nêu rõ cách đếm đa nhãn. |
| Biểu đồ | Thanh ngang cho 7 tổ hợp kèm bảng bằng chứng có thể lọc theo trường hợp sử dụng. |
| Hạn chế và thu hẹp | Từ khóa có thể chỉ nhắc địa điểm hoặc bỏ sót toàn văn. Nếu mới đọc mẫu 15 bài ở bước 02, chỉ mô tả các ví dụ đã kiểm tra, không suy rộng tỷ lệ cho 53 bài hoặc toàn trang. |

## 3. Trong bài logistics có nhãn, cơ cấu kế hoạch, thử nghiệm và thương mại thay đổi thế nào? Độ phủ có cho phép so sánh?

| Thành phần | Thiết kế |
|---|---|
| Trường | post_id, published_year, is_delivery_cargo, deployment_stage, title, excerpt_text, url |
| Bộ lọc | L = 1. Giữ cả dòng trống khi đo độ phủ. Tách ba nhãn khi mô tả cơ cấu. |
| Mẫu số và cách tính | Độ phủ = bài có nhãn / mọi bài L cùng kỳ. Toàn kỳ 240/944 = 25,4%, còn 704 chưa rõ. Cơ cấu dùng 240 làm mẫu số toàn kỳ, gồm 38 kế hoạch, 111 thử nghiệm và 91 thương mại. Theo năm phải thay cả hai mẫu số tương ứng. |
| Biểu đồ | Đặt cột độ phủ và số bài có nhãn cạnh cột chồng 100% cho ba nhãn. Ghi số chưa rõ riêng. |
| Hạn chế và thu hẹp | Độ phủ thấp và thay đổi, chẳng hạn 17/43 năm 2017 so với 7/38 năm 2023. Chỉ mô tả nhóm có nhãn. Khi vài bài có thể làm đảo thứ tự các nhóm, ưu tiên số đếm hoặc gộp kỳ. Một số dấu hiệu cấp phép cũng có thể tạo nhãn thương mại. Không dùng nhãn này để xác nhận triển khai thực tế. |

## 4. Bài logistics đề cập tải trọng, tầm bay, thời gian bay và thời gian giao ở mức nào?

| Thành phần | Thiết kế |
|---|---|
| Trường | L, post_id, metric_id, metric_type, normalized_unit, value_min, value_mid, value_max, is_range, is_valid, is_military, is_passenger_evtol, needs_review của thông số, evidence_text, url |
| Bộ lọc | Thuộc bài L, is_valid đúng, hai cờ quân sự và eVTOL chở người sai. Yêu cầu có giá trị và đúng đơn vị theo loại. Có 166/944 bài L có ít nhất một thông số phù hợp. |
| Cách tính và mẫu | Tính trung vị, Q1, Q3 của value_mid theo từng loại trên các dòng sau gộp. Ghi cả số dòng và số bài. Đo độ phủ từng loại bằng số bài có loại đó / số bài L cùng kỳ. |
| Độ nhạy | Lần lượt loại khoảng, loại dòng còn needs_review và tính trung vị mỗi bài trước khi tổng hợp để xem ảnh hưởng của bài có nhiều dòng. |
| Biểu đồ | Biểu đồ hộp hoặc điểm theo loại, có đơn vị và số mẫu. Tách thời gian bay với thời gian giao dù cùng tính bằng phút. |
| Hạn chế và thu hẹp | Bài có thể nhắc nhiều thiết bị. Chỉ ghép thông số khi xác định cùng thiết bị và điều kiện đo. Với 14 bài về thời gian giao, ưu tiên mô tả toàn kỳ và dẫn chứng thay vì so sánh từng năm. |

| Loại | Đơn vị | Dòng sau lọc | Bài duy nhất |
|---|---|---:|---:|
| Tải trọng | kg | 132 | 122 |
| Tầm bay | km | 51 | 51 |
| Thời gian bay | phút | 18 | 17 |
| Thời gian giao | phút | 14 | 14 |

## Phạm vi mở rộng có căn cứ

| Bối cảnh toàn kỳ | Cách dùng | Giới hạn |
|---|---|---|
| Khảo sát, bản đồ và kiểm tra hạ tầng, 790 bài | So sánh tỷ trọng trên 11.574 bài, xem giao với R | Chỉ gắn với giao thông nếu có bằng chứng về hạ tầng giao thông. |
| Cứu hộ và an toàn công cộng, 1.142 bài | Tìm ví dụ ứng cứu tai nạn trong giao với R | Nhóm chứa nhiều tình huống ngoài đường bộ. |
| Kinh doanh, thị trường và quy định, 3.313 bài | Bổ sung bối cảnh cho năm có biến động qua bài có nguồn | Nhãn gộp nhiều chủ đề. Muốn tách quy định và kinh doanh cần phân loại thêm. Không suy ra nguyên nhân từ việc cùng xuất hiện. |

Để đo **quy mô thị trường**, cần chuỗi doanh thu hoặc sản lượng theo năm, khu vực, phân khúc, tiền tệ và mặt bằng giá thống nhất. Để đếm **dự án**, cần mã dự án, đơn vị vận hành, địa điểm, thời gian, trạng thái xác minh và bảng nối dự án với bài. Để đo **chi phí thực tế**, cần dữ liệu vận hành theo chuyến hoặc đơn, quãng đường, tải, chi phí thành phần, kỳ và tiền tệ. Cả 5 dòng chi phí gốc đều không đạt bộ lọc hiện tại. Không gộp USD mỗi giờ, mỗi dặm và mỗi đơn. Giai đoạn này chỉ dùng dữ liệu sẵn có.
