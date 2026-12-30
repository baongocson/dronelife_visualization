# Nhật ký làm sạch DroneLife

Chạy lại bằng `python src/01_clean.py` tại thư mục repo với pandas >= 2. Đơn vị quan sát là bài báo hoặc trích dẫn. Số bài chỉ phản ánh mức độ đưa tin.

## Số dòng theo quy tắc

| Quy tắc | Dòng |
|---|---:|
| Danh mục có parent_id khác 0 không tìm thấy | 0 |
| Bài thiếu post_id | 0 |
| Bài không có thông số | 10797 |
| Thông số thiếu post_id | 0 |
| Thông số không tìm thấy bài | 0 |
| Thông số có post_id xuất hiện nhiều lần (quan hệ 1:n) | 474 |
| Tiêu đề trùng | 15 |
| Dưới 50 từ | 150 |
| Thiếu research_domains | 2869 |
| Giao thông đường bộ | 53 |
| UTM gốc | 807 |
| Cả đường bộ và UTM | 7 |
| Khoảng đã quy đổi | 36 |
| Không quy đổi được | 1 |
| Chuẩn hóa sang USD_per_delivery | 1 |
| Chuẩn hóa sang USD_per_hour | 3 |
| Chuẩn hóa sang USD_per_mile | 1 |
| Chuẩn hóa sang kg | 367 |
| Chuẩn hóa sang km | 209 |
| Chuẩn hóa sang minutes | 464 |
| Trước khử lặp · per_flight_spec | 946 |
| Trước khử lặp · cumulative_total | 5 |
| Trước khử lặp · pilot_requirement | 4 |
| Trước khử lặp · non_drone | 40 |
| Trước khử lặp · other_range | 33 |
| Trước khử lặp · unclear | 18 |
| Trước khử lặp · is_military | 114 |
| Trước khử lặp · is_passenger_evtol | 36 |
| Bản ghi lặp được gộp | 17 |
| Thông số còn lại | 1029 |
| Hợp lệ sau gộp | 929 |
| Sau gộp · quân sự | 113 |
| Sau gộp · eVTOL chở khách | 36 |
| Sau gộp · cần kiểm tra | 223 |
| Sau gộp · cumulative_total | 5 |
| Sau gộp · non_drone | 40 |
| Sau gộp · other_range | 33 |
| Sau gộp · per_flight_spec | 929 |
| Sau gộp · pilot_requirement | 4 |
| Sau gộp · unclear | 18 |

## Cách đọc kết quả

- Giữ tất cả bài. So tiêu đề sau khi gộp khoảng trắng và bỏ phân biệt hoa thường. Cờ đường bộ dựa trên tiêu đề, trích đoạn, thẻ và danh mục. Giữ nguyên UTM, hai cờ có thể cùng đúng. road_evidence ghi trường và cụm khớp đầu tiên sau chuẩn hóa. Có thể bỏ sót nội dung trong toàn văn.
- Đọc số gốc, kể cả chữ one đến ten. Một giá trị có hai biên bằng nhau. normalized_value bằng value_mid, trung điểm mô tả khoảng, không phải số đo bổ sung. Giữ hai trường normalized gốc với tiền tố source_. Chi phí giữ theo mẫu số USD ban đầu.
- Phân loại bằng quy tắc trên evidence_text, bổ sung tiêu đề và trích đoạn để nhận diện quân sự và eVTOL. Đây là cờ sàng lọc có thể nhầm khi bài so sánh nhiều thiết bị. Thời gian giao trung bình cho một đơn được tính là thời gian mỗi lần giao. Cờ quân sự độc lập với tính hợp lệ. eVTOL chở khách bị loại khỏi tập hợp lệ.
- Gộp theo post_id, metric_type và normalized_value sau quy đổi, ưu tiên dòng hợp lệ rồi thứ tự gốc. Không gộp khóa thiếu. source_metric_ids cho phép tra toàn bộ câu gốc. Các khoảng khác nhau cùng trung điểm có thể trùng khóa. Số đếm quy tắc có thể chồng lấn.
- review_50.csv lấy mẫu ngẫu nhiên phân tầng với seed 2026. Chọn tối đa 3 dòng mỗi ngữ cảnh rồi bù ngẫu nhiên đến 35 thông số. Bổ sung 10 bài đường bộ và 5 bài UTM không gắn cờ đường bộ. Các dòng article chỉ kiểm tra đường bộ nên để trống thông số. Mẫu không đại diện tỷ lệ toàn tập. Lưu nhận xét ở bản sao vì chạy lại sẽ tạo lại mẫu.

## Bài viết · 11574 dòng

Trùng nguyên dòng sau lần đầu 0. Số dòng có post_id trùng kể cả lần đầu 0.

| Cột | Kiểu kiểm tra | Thiếu | Sai kiểu khi có dữ liệu |
|---|---|---:|---:|
| post_id | nguyên | 0 | 0 |
| url | chuỗi | 0 | 0 |
| title | chuỗi | 0 | 0 |
| published_date_utc | ngày giờ | 0 | 0 |
| published_year | nguyên | 0 | 0 |
| published_month | nguyên | 0 | 0 |
| modified_date_utc | ngày giờ | 0 | 0 |
| categories_all | chuỗi | 0 | 0 |
| category_slugs_all | chuỗi | 0 | 0 |
| application_categories | chuỗi | 4238 | 0 |
| parent_categories | chuỗi | 7232 | 0 |
| tags | chuỗi | 1109 | 0 |
| research_domains | chuỗi | 2869 | 0 |
| is_delivery_cargo | 0/1 | 0 | 0 |
| is_traffic_utm | 0/1 | 0 | 0 |
| is_surveying_mapping | 0/1 | 0 | 0 |
| is_rescue_safety | 0/1 | 0 | 0 |
| is_market_trend | 0/1 | 0 | 0 |
| deployment_stage | chuỗi | 10732 | 0 |
| payload_mentioned | chuỗi | 11239 | 0 |
| flight_range_mentioned | chuỗi | 11374 | 0 |
| delivery_or_flight_time_mentioned | chuỗi | 11170 | 0 |
| operating_cost_mentioned | chuỗi | 11569 | 0 |
| excerpt_text | chuỗi | 12 | 0 |
| word_count | nguyên | 0 | 0 |
| collected_at | ngày giờ | 0 | 0 |

## Thông số · 1046 dòng

Trùng nguyên dòng sau lần đầu 0. Số dòng có metric_id trùng kể cả lần đầu 0.

| Cột | Kiểu kiểm tra | Thiếu | Sai kiểu khi có dữ liệu |
|---|---|---:|---:|
| metric_id | chuỗi | 0 | 0 |
| post_id | nguyên | 0 | 0 |
| metric_type | chuỗi | 0 | 0 |
| value_original | chuỗi | 0 | 0 |
| unit_original | chuỗi | 0 | 0 |
| normalized_value | số | 36 | 0 |
| normalized_unit | chuỗi | 36 | 0 |
| evidence_text | chuỗi | 0 | 0 |
| extraction_method | chuỗi | 0 | 0 |
| confidence | chuỗi | 0 | 0 |

## Danh mục · 235 dòng

Trùng nguyên dòng sau lần đầu 0. Số dòng có category_id trùng kể cả lần đầu 0.

| Cột | Kiểu kiểm tra | Thiếu | Sai kiểu khi có dữ liệu |
|---|---|---:|---:|
| category_id | nguyên | 0 | 0 |
| category_name | chuỗi | 0 | 0 |
| category_slug | chuỗi | 0 | 0 |
| parent_id | nguyên | 0 | 0 |
| post_count_reported | nguyên | 0 | 0 |
| mapped_research_domain | chuỗi | 32 | 0 |

- M_87650_02 · Khoảng đảo hoặc giá trị không dương. Trích dẫn gốc «This occurred regularly with 2:00 minutes of flight time left (down to roughly 5-6% battery).»
