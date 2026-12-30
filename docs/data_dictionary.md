# Từ điển dữ liệu và kiểm kê DroneLife

Ngày 30/12/2026 · Dữ liệu d455ac9 · Chạy `python src/00_inventory.py` tại thư mục repo để kiểm tra ngoại tuyến. Đã chạy trên Python 3.12.9 và pandas 3.0.6. Tệp requirements.txt ghim thư viện ngoài được dùng trực tiếp. Crawler và verifier dùng thư viện chuẩn. Máy có jupyter_core 5.9.1, ipykernel 7.3.0, nbformat 5.11.1 và nbclient 0.11.0. Chưa có JupyterLab, Notebook hay jupyter_server trong Python này. Chưa thử chạy notebook ở bước 01.

## 1. Dữ liệu đầu vào và quan hệ

| Tệp trong data/dronelife | Kích thước | Đối chiếu |
|---|---:|---|
| raw_categories.json | 235 mục | Tập ID khớp CSV danh mục. |
| raw_sanitized_trial.jsonl | 100 bài | 100 ID đều có trong full. Giữ riêng bản thử. |
| raw_sanitized_full.jsonl | 11.690 dòng | 11.574 post duy nhất và 116 dòng metadata. ID bài khớp hai bảng bài. Các mã danh mục đều tra được. |
| dronelife_categories.csv | 235 × 6 | category_id duy nhất. parent_id bằng 0 ở gốc hoặc nối về category_id. Có 32 mapped_research_domain trống. |
| dronelife_articles.csv | 11.574 × 26 | post_id và URL duy nhất. Có 2.869 research_domains trống trước làm sạch. Các cột trống khác như bảng bài bên dưới. |
| dronelife_metrics.csv | 1.046 × 10 | metric_id duy nhất. Có 36 dòng thiếu cả normalized_value và normalized_unit ban đầu. |
| crawl_log.csv | 121 × 11 | log_id duy nhất, không ô trống, 121 lượt HTTP 200 thành công kể cả thử nghiệm. |

Trong data/clean, articles_clean nối 1 → 0..n với metrics_clean bằng post_id. Có 777 bài có thông số và 10.797 bài không có. Không có khóa ngoại thông số mồ côi. Sau gộp 17 dòng, 1.029 dòng giữ toàn bộ 1.046 ID nguồn đúng một lần và đúng bài. Khi nối hai bảng, đếm bài bằng post_id phân biệt. Dùng tiền tố bảng cho title, flag_reason và needs_review.

review_50.csv có 50 dòng × 23 cột, gồm 35 thông số và 15 bài. Đối chiếu thông số bằng metric_id và bài bằng post_id theo review_type. Trong mẫu hiện tại, 50 post_id khác nhau. 15 dòng bài để trống 10 trường dành cho thông số. Thiếu tags ở 11 dòng, road_evidence ở 39 dòng. Ba cột manual_context, manual_road và notes đều trống trên đĩa. Đây là mẫu phân tầng, không đại diện tỷ lệ toàn tập.

### Thời gian xuất bản UTC

Từ 2014-03-09 21:54:10 đến 2026-12-23 15:29:34. Năm và tháng khớp ngày UTC ở mọi bài. Số tháng là số tháng có ít nhất một bài. Năm 2014 bắt đầu giữa tháng 3 và năm 2026 kết thúc trong tháng 12.

| Năm | Số tháng | Tổng bài | Bài logistics | Logistics có nhãn triển khai |
|---:|---:|---:|---:|---:|
| 2014 | 10 | 1.191 | 36 | 2 |
| 2015 | 12 | 1.170 | 53 | 13 |
| 2016 | 12 | 1.180 | 47 | 8 |
| 2017 | 12 | 1.120 | 43 | 17 |
| 2018 | 12 | 830 | 52 | 18 |
| 2019 | 12 | 769 | 74 | 20 |
| 2020 | 12 | 786 | 98 | 23 |
| 2021 | 12 | 569 | 79 | 16 |
| 2022 | 12 | 640 | 57 | 20 |
| 2023 | 12 | 701 | 38 | 7 |
| 2024 | 12 | 818 | 81 | 18 |
| 2025 | 12 | 875 | 104 | 25 |
| 2026 | 12 | 925 | 182 | 53 |
| Tổng | 154 | 11.574 | 944 | 240 |

## 2. Quy ước đọc bảng

- **Gốc** là thông tin bài hoặc danh mục từ WordPress, có thể đã chuẩn hóa HTML, UTC hoặc ghép danh sách. **Trích** là thông tin được crawler lấy bằng quy tắc từ văn bản. **Suy** là trường do mã tính, phân loại hoặc tạo ID. **Nối** là dữ liệu lấy từ bảng khác. **QC** là cờ hoặc giải thích chất lượng.
- Kiểu là kiểu nên dùng khi nhập CSV. UTC là ngày giờ, bool nhận True/False, 0/1 là số nguyên nhị phân. Danh sách nguồn phân tách bằng dấu chấm phẩy. Ô trống tính sau khi loại khoảng trắng. Có thể là không áp dụng hoặc chưa ghi nhận. Không thay bằng số 0.
- Các trường trích và suy không phải nhãn do chuyên gia xác nhận. Nguồn quy tắc nằm trong [crawler](../dronelife_crawler.py) và [script clean](../src/01_clean.py).

## 3. articles_clean.csv · 11.574 bài × 33 cột

| Trường | Kiểu | Nguồn | Ô trống | Ý nghĩa |
|---|---|---|---:|---|
| `post_id` | nguyên | Gốc | 0 | Khóa chính WordPress, không cộng. |
| `url` | URL | Gốc | 0 | Liên kết truy vết bài. |
| `title` | chuỗi | Gốc | 0 | Tiêu đề đã xử lý HTML. |
| `published_date_utc` | UTC | Gốc | 0 | Ngày giờ xuất bản dùng để xác định kỳ. |
| `published_year` | nguyên | Suy | 0 | Năm UTC của ngày xuất bản. |
| `published_month` | nguyên | Suy | 0 | Tháng UTC từ 1 đến 12. |
| `modified_date_utc` | UTC | Gốc | 0 | Lần chỉnh sửa nguồn. |
| `categories_all` | danh-sách | Gốc | 0 | Tên các chuyên mục gắn trực tiếp. |
| `category_slugs_all` | danh-sách | Gốc | 0 | Slug các chuyên mục, đối chiếu category_slug sau tách. |
| `application_categories` | danh-sách | Suy | 4238 | Chuyên mục sau khi loại nhãn biên tập chung. |
| `parent_categories` | danh-sách | Nối | 7232 | Tên danh mục cha trực tiếp nếu có. |
| `tags` | danh-sách | Gốc | 1109 | Slug thẻ lấy từ class_list. |
| `research_domains` | danh-sách | Suy | 0 | Ánh xạ đa nhãn từ slug và thẻ. Thiếu được ghi Chưa phân loại. |
| `is_delivery_cargo` | 0/1 | Suy | 0 | Có nhãn Delivery & Logistics. |
| `is_traffic_utm` | 0/1 | Suy | 0 | Có nhãn quản lý giao thông và không phận UTM/AAM. |
| `is_surveying_mapping` | 0/1 | Suy | 0 | Khảo sát, bản đồ hoặc kiểm tra hạ tầng. |
| `is_rescue_safety` | 0/1 | Suy | 0 | Tìm kiếm, cứu hộ hoặc an toàn công cộng. |
| `is_market_trend` | 0/1 | Suy | 0 | Thị trường, kinh doanh hoặc quy định. |
| `deployment_stage` | chuỗi | Suy | 10732 | Nhãn duy nhất theo dấu hiệu trong tiêu đề, trích đoạn, đầu bài và thẻ. Trống khi chưa xác định. |
| `payload_mentioned` | danh-sách | Trích | 11239 | Giá trị và đơn vị tải trọng trước kiểm tra ngữ cảnh. |
| `flight_range_mentioned` | danh-sách | Trích | 11374 | Tầm bay trích xuất ban đầu. |
| `delivery_or_flight_time_mentioned` | danh-sách | Trích | 11170 | Gộp hai loại thời gian. Dùng metric_type để tách. |
| `operating_cost_mentioned` | danh-sách | Trích | 11569 | Chi phí được nhắc, chưa chắc hợp lệ. |
| `excerpt_text` | chuỗi | Gốc | 12 | Trích đoạn đã làm sạch. |
| `word_count` | nguyên | Suy | 0 | Số từ theo tách khoảng trắng trên nội dung đã xử lý. |
| `collected_at` | UTC | Suy | 0 | Thời điểm crawler lấy bài. |
| `is_duplicate_title` | bool | QC | 0 | Cả nhóm trùng sau khi chuẩn hóa khoảng trắng và kiểu chữ. |
| `is_short` | bool | QC | 0 | Dưới 50 từ. |
| `domain_missing` | bool | QC | 0 | Thiếu research_domains trước khi gán nhãn thay thế. |
| `flag_reason` | chuỗi | QC | 8628 | Lý do cần xem bài như tiêu đề trùng, bài ngắn, thiếu nhãn hoặc nội dung. |
| `needs_review` | bool | QC | 0 | Có lý do rà soát bài, tổng 2.946 bài. |
| `road_evidence` | chuỗi | Suy | 11521 | Trường và cụm từ khớp đầu tiên trong tiêu đề, trích đoạn, thẻ hoặc danh mục. |
| `is_road_traffic` | bool | Suy | 0 | Có road_evidence. Có thể đồng thời mang cờ UTM. |

Nhãn deployment_stage ưu tiên pilot_or_testing (thử nghiệm), rồi planned_or_concept (kế hoạch), rồi commercial_deployment (thương mại). Có 842 bài có nhãn. Không diễn giải ô trống thành chưa triển khai.

## 4. metrics_clean.csv · 1.029 trích dẫn sau gộp × 28 cột

| Trường | Kiểu | Nguồn | Ô trống | Ý nghĩa |
|---|---|---|---:|---|
| `metric_id` | chuỗi | Suy | 0 | Khóa chính của dòng đại diện, dạng M_<post_id>_<thứ_tự>. |
| `post_id` | nguyên | Gốc | 0 | Khóa ngoại về bài chứa trích dẫn. |
| `metric_type` | chuỗi | Suy | 0 | payload, flight_range, flight_time, delivery_time hoặc operating_cost. |
| `value_original` | chuỗi | Trích | 0 | Số, chữ số viết bằng từ hoặc khoảng trong bài. |
| `unit_original` | chuỗi | Trích | 0 | Đơn vị lấy từ văn bản, chi phí có thể được thêm USD. |
| `source_normalized_value` | số | Suy | 36 | Giá trị crawler quy đổi trước bước clean. |
| `source_normalized_unit` | chuỗi | Suy | 36 | Đơn vị tương ứng ở bước crawler. |
| `evidence_text` | chuỗi | Trích | 0 | Câu từ tiêu đề hoặc nội dung. Có thể bị rút gọn ở 450 ký tự. |
| `extraction_method` | chuỗi | Suy | 0 | Quy tắc contextual_sentence_regex_v1. |
| `confidence` | chuỗi | Suy | 0 | Nhãn do quy tắc trích xuất gán, không phải xác suất đo được. |
| `bad_post_id` | bool | QC | 0 | Không nối được duy nhất một bài. |
| `title` | chuỗi | Nối | 0 | Tiêu đề theo post_id. |
| `is_military` | bool | Suy | 0 | Dấu hiệu quân sự trong bằng chứng, tiêu đề hoặc trích đoạn. |
| `is_passenger_evtol` | bool | Suy | 0 | Dấu hiệu eVTOL chở người sau khi xét ngoại lệ hàng hóa. |
| `value_min` | số | Suy | 1 | Cận dưới sau đổi đơn vị. Bằng cận trên với giá trị đơn. |
| `value_max` | số | Suy | 1 | Cận trên sau đổi đơn vị. |
| `value_mid` | số | Suy | 1 | Trung điểm hai cận, không phải phép đo bổ sung. |
| `normalized_unit` | chuỗi | Suy | 1 | kg, km, minutes, USD_per_hour, USD_per_delivery hoặc USD_per_mile. |
| `conversion_error` | chuỗi | QC | 1028 | Lý do đổi đơn vị thất bại. Dòng M_87650_02 có giá trị không dùng được. |
| `normalized_value` | số | Suy | 1 | Bằng value_mid sau bước clean. |
| `is_range` | bool | Suy | 0 | Chuỗi gốc có dấu khoảng hoặc từ to. |
| `value_context` | chuỗi | Suy | 0 | Ngữ cảnh phân loại từ câu bằng chứng, xem chú giải dưới bảng. |
| `context_reason` | chuỗi | Suy | 0 | Lý do chọn ngữ cảnh. |
| `is_valid` | bool | QC | 0 | Nối được bài, có giá trị, đúng per_flight_spec, không lỗi quy đổi và không gắn cờ chở khách. |
| `flag_reason` | chuỗi | QC | 806 | Lý do cần xem, gồm lỗi, ngữ cảnh, dấu hiệu quân sự và trùng khóa. |
| `source_metric_ids` | danh-sách | Suy | 0 | ID nguồn đã gộp, ngăn bằng dấu gạch đứng có khoảng trắng hai bên. |
| `source_count` | nguyên | Suy | 0 | Số ID nguồn trong nhóm, tổng toàn bảng là 1.046. |
| `needs_review` | bool | QC | 0 | Có flag_reason. Tổng 223 dòng, có thể đồng thời hợp lệ. |

- per_flight_spec là thông số thiết bị hoặc một lần giao. cumulative_total là số cộng dồn. pilot_requirement là yêu cầu cho phi công. non_drone là đối tượng ngoài phạm vi. other_range là tầm của hệ thống khác. unclear là chưa đủ căn cứ.
- Khóa gộp hiện tại gồm post_id, metric_type và normalized_value, ưu tiên dòng hợp lệ. Cần kiểm tra trường hợp cùng trung điểm nhưng khác biên hoặc đơn vị. Không cộng source_count để đếm thiết bị.
- Trong 929 dòng hợp lệ có 108 dòng mang cờ quân sự. Còn 821 dòng nếu loại cờ này, trong đó 15 dòng vẫn cần rà soát. Xem [phạm vi phân tích](research_questions.md) trước khi lọc.

## 5. Phạm vi kiểm chứng mẫu 20 bài

Đã chạy lại [verify_dataset.py](../verify_dataset.py#L141) trên bản sao tạm của dữ liệu full với seed 2026 và 20 bài. Mục 5 khớp [báo cáo đã lưu](../data/dronelife/data_quality_report.md). Kết quả **20/20 đạt** chỉ áp dụng cho các điều kiện thực thi dưới đây.

| Nội dung | Điều kiện thực tế |
|---|---|
| Nguồn so sánh | JSON và JSONL cục bộ, sử dụng lại hàm chuẩn hóa của crawler. Không truy vấn website trực tiếp. |
| Trường so sánh | checks_ok so tiêu đề, URL, ngày giờ xuất bản UTC, chuỗi chuyên mục, chuỗi thẻ và evidence_ok. |
| Phân loại | Dù báo cáo mô tả có kiểm tra domain và stage, checks_ok không so research_domains, các cờ chủ đề hay deployment_stage. |
| Bằng chứng | Nếu có thông số, chỉ tìm tối đa 40 ký tự đầu của câu bằng chứng trong nội dung hoặc tiêu đề. Không so nguyên câu, giá trị, đơn vị hay tính đúng ngữ cảnh. |
| Mẫu thực tế | Đối chiếu ID theo cùng thứ tự CSV và seed cho thấy 0/20 bài có dòng trong dronelife_metrics.csv. all() trên tập trống trả về True. Không có câu bằng chứng nào được thử trong mẫu này. |

Vì vậy chưa thể dùng 20/20 để suy ra độ chính xác trích xuất hoặc phân loại. Mẫu phân tầng 35 thông số và 15 bài được dành cho giai đoạn 02.
