# DRONELIFE Dataset Crawler & Processor

Bộ công cụ thu thập, chuẩn hóa và kiểm định chất lượng dữ liệu từ cổng **WordPress REST API v2 chính thức** của [DRONELIFE](https://dronelife.com/) phục vụ đề tài đồ án Trực quan hóa dữ liệu:
**"Phân tích xu hướng ứng dụng Drone trong giao thông và Logistics"**.

---

## 1. Cấu trúc thư mục & File đầu ra

```text
.
├── dronelife_crawler.py                 # Mã nguồn thu thập & trích xuất CSV qua WP REST API v2
├── verify_dataset.py                    # Mã nguồn kiểm định chất lượng & đối chiếu ngẫu nhiên 20 bài gốc
├── README.md                            # Hướng dẫn cài đặt và chạy lại
└── data/
    └── dronelife/
        ├── dronelife_categories.csv     # 235 danh mục gốc (giữ nguyên cây phân cấp parent_id)
        ├── dronelife_articles.csv       # Dữ liệu bài viết, phân loại gốc, phân loại nghiên cứu & thông số
        ├── dronelife_metrics.csv        # Bảng thông số kỹ thuật/chi phí chuẩn hóa (1 dòng / 1 thông số kèm câu bằng chứng)
        ├── crawl_log.csv                # Nhật ký toàn bộ HTTP request, thời gian phản hồi, retry/lỗi
        ├── data_quality_report.md       # Báo cáo kiểm tra chất lượng & đối chiếu 20 bài ngẫu nhiên
        ├── raw_categories.json          # Bản lưu JSON gốc của categories để đối chiếu
        └── raw_sanitized_*.jsonl        # Bản lưu JSON gốc bài viết (đã loại bỏ thông tin cá nhân) phục vụ checkpoint & truy xuất
```

---

## 2. Từ điển dữ liệu (Data Dictionary) & Tỷ lệ thiếu thực tế

Thống kê dưới đây được trích xuất trực tiếp từ kết quả thu thập toàn bộ dữ liệu (**Giai đoạn 3**):
- `dronelife_categories.csv`: **235 bản ghi** (`6` trường)
- `dronelife_articles.csv`: **11.574 bản ghi** (`26` trường, từ `03/2014` đến `12/2026`)
- `dronelife_metrics.csv`: **1.046 bản ghi** (`10` trường)

*(Ghi chú: "Tỷ lệ thiếu" là tỷ lệ ô có giá trị rỗng `""` trên tổng số bản ghi của từng file; theo nguyên tắc không suy đoán dữ liệu, các trường không được đề cập rõ ràng trên bài viết gốc đều được để trống).*

### A. Bảng `dronelife_categories.csv` (`N = 235` dòng)

| Tên trường | Kiểu dữ liệu | Ý nghĩa | Số dòng thiếu | Tỷ lệ thiếu |
| :--- | :---: | :--- | :---: | :---: |
| `category_id` | Integer | Mã định danh duy nhất của chuyên mục trên WordPress REST API. | `0 / 235` | **0.00%** |
| `category_name` | String | Tên hiển thị tiếng Anh gốc của chuyên mục trên DRONELIFE. | `0 / 235` | **0.00%** |
| `category_slug` | String | Chuỗi định danh URL (`slug`) gốc của chuyên mục. | `0 / 235` | **0.00%** |
| `parent_id` | Integer | `category_id` của chuyên mục cha (`0` nếu là chuyên mục cấp gốc). | `0 / 235` | **0.00%** |
| `post_count_reported` | Integer | Tổng số bài viết thuộc chuyên mục theo thống kê từ WordPress API. | `0 / 235` | **0.00%** |
| `mapped_research_domain` | String | Nhóm lĩnh vực nghiên cứu tiếng Anh được ánh xạ (để trống với 32 chuyên mục biên tập chung như *News, Featured, Podcast* hoặc nhãn vùng địa lý/tác giả). | `32 / 235` | **13.62%** |

### B. Bảng `dronelife_articles.csv` (`N = 11.574` dòng)

| Tên trường | Kiểu dữ liệu | Ý nghĩa | Số dòng thiếu | Tỷ lệ thiếu |
| :--- | :---: | :--- | :---: | :---: |
| `post_id` | Integer | Mã định danh duy nhất của bài viết trên DRONELIFE (`id` gốc từ WP API). | `0 / 11574` | **0.00%** |
| `url` | String | Đường dẫn URL gốc của bài viết để truy xuất và đối chiếu nguồn. | `0 / 11574` | **0.00%** |
| `title` | String | Tiêu đề bài viết bằng tiếng Anh gốc (đã giải mã HTML entities). | `0 / 11574` | **0.00%** |
| `published_date_utc` | Datetime (ISO) | Thời điểm xuất bản bài viết chuẩn hóa về múi giờ UTC (`YYYY-MM-DDTHH:MM:SSZ`). | `0 / 11574` | **0.00%** |
| `published_year` | Integer | Năm xuất bản bài viết (từ `2014` đến `2026`). | `0 / 11574` | **0.00%** |
| `published_month` | Integer | Tháng xuất bản bài viết (`1` – `12`). | `0 / 11574` | **0.00%** |
| `modified_date_utc` | Datetime (ISO) | Thời điểm chỉnh sửa bài viết gần nhất theo chuẩn UTC (`YYYY-MM-DDTHH:MM:SSZ`). | `0 / 11574` | **0.00%** |
| `categories_all` | String (`; `) | Danh sách toàn bộ tên chuyên mục gốc gắn cho bài viết (ngăn cách bởi `; `). | `0 / 11574` | **0.00%** |
| `category_slugs_all` | String (`; `) | Danh sách toàn bộ `slug` chuyên mục gốc gắn cho bài viết (ngăn cách bởi `; `). | `0 / 11574` | **0.00%** |
| `application_categories` | String (`; `) | Các chuyên mục phản ánh ứng dụng/lĩnh vực chuyên ngành (đã lọc bỏ nhãn biên tập chung như *News, Drone News*; trống khi bài viết chỉ gắn nhãn tin tức chung). | `4238 / 11574` | **36.62%** |
| `parent_categories` | String (`; `) | Tên các chuyên mục cha trực tiếp của chuyên mục gắn trong bài (trống khi bài chỉ gắn chuyên mục cấp gốc `parent_id = 0`). | `7232 / 11574` | **62.48%** |
| `tags` | String (`; `) | Danh sách các thẻ `tag` tiếng Anh gốc trích từ `class_list` (trống khi bài gốc không gắn tag). | `1109 / 11574` | **9.58%** |
| `research_domains` | String (`; `) | Các nhóm lĩnh vực nghiên cứu tiếng Anh của bài viết (đa nhãn; trống với các tin tổng hợp/podcast/sự kiện không thuộc lĩnh vực chuyên ngành cụ thể). | `2869 / 11574` | **24.79%** |
| `is_delivery_cargo` | Integer (`0`/`1`) | Cờ nhị phân: `1` nếu bài viết thuộc nhóm *Delivery & Logistics*, ngược lại `0`. | `0 / 11574` | **0.00%** |
| `is_traffic_utm` | Integer (`0`/`1`) | Cờ nhị phân: `1` nếu bài viết thuộc nhóm *Traffic & Airspace Management (UTM/AAM)*, ngược lại `0`. | `0 / 11574` | **0.00%** |
| `is_surveying_mapping` | Integer (`0`/`1`) | Cờ nhị phân: `1` nếu bài viết thuộc nhóm *Surveying, Mapping & Infrastructure Inspection*, ngược lại `0`. | `0 / 11574` | **0.00%** |
| `is_rescue_safety` | Integer (`0`/`1`) | Cờ nhị phân: `1` nếu bài viết thuộc nhóm *Search, Rescue & Public Safety*, ngược lại `0`. | `0 / 11574` | **0.00%** |
| `is_market_trend` | Integer (`0`/`1`) | Cờ nhị phân: `1` nếu bài viết thuộc nhóm *Market Trends, Business & Regulation*, ngược lại `0`. | `0 / 11574` | **0.00%** |
| `deployment_stage` | String | Giai đoạn triển khai khi có bằng chứng rõ ràng trong bài (`planned_or_concept`, `pilot_or_testing`, `commercial_deployment`; để trống với tin tức/bình luận chung). | `10732 / 11574` | **92.73%** |
| `payload_mentioned` | String (`; `) | Tóm tắt thông số tải trọng gốc được nêu rõ trong bài (có ở `335` bài = `2.89%`; còn lại để trống). | `11239 / 11574` | **97.11%** |
| `flight_range_mentioned` | String (`; `) | Tóm tắt thông số quãng đường/cự ly bay gốc được nêu rõ trong bài (có ở `200` bài = `1.73%`; còn lại để trống). | `11374 / 11574` | **98.27%** |
| `delivery_or_flight_time_mentioned` | String (`; `) | Tóm tắt thời gian giao hàng hoặc thời gian bay gốc nêu rõ trong bài (có ở `404` bài = `3.49%`; còn lại để trống). | `11170 / 11574` | **96.51%** |
| `operating_cost_mentioned` | String (`; `) | Tóm tắt chi phí vận hành đơn vị gốc của drone nêu rõ trong bài (có ở `5` bài = `0.04%`; loại trừ vốn đầu tư/giá bán lẻ thiết bị). | `11569 / 11574` | **99.96%** |
| `excerpt_text` | String | Đoạn tóm tắt tiếng Anh gốc của bài viết đã làm sạch HTML & ẩn email (12 bài dạng video ngắn không có đoạn trích văn bản). | `12 / 11574` | **0.10%** |
| `word_count` | Integer | Tổng số từ của nội dung bài viết tiếng Anh sau khi loại bỏ thẻ HTML. | `0 / 11574` | **0.00%** |
| `collected_at` | Datetime (ISO) | Thời điểm thu thập bản ghi từ API theo chuẩn UTC (`YYYY-MM-DDTHH:MM:SSZ`). | `0 / 11574` | **0.00%** |

### C. Bảng `dronelife_metrics.csv` (`N = 1.046` dòng)

| Tên trường | Kiểu dữ liệu | Ý nghĩa | Số dòng thiếu | Tỷ lệ thiếu |
| :--- | :---: | :--- | :---: | :---: |
| `metric_id` | String | Mã định danh duy nhất của thông số theo quy tắc `M_<post_id>_<thứ_tự>`. | `0 / 1046` | **0.00%** |
| `post_id` | Integer | Khóa ngoại tham chiếu trực tiếp tới `post_id` trong `dronelife_articles.csv`. | `0 / 1046` | **0.00%** |
| `metric_type` | String | Loại thông số trích xuất (`payload`, `flight_range`, `flight_time`, `delivery_time`, `operating_cost`). | `0 / 1046` | **0.00%** |
| `value_original` | String | Giá trị số hoặc chữ số tiếng Anh nguyên bản trong bài viết (ví dụ: `400`, `8.8`, `five`, `60 to 90`). | `0 / 1046` | **0.00%** |
| `unit_original` | String | Đơn vị đo tiếng Anh nguyên bản đi kèm trong câu (ví dụ: `kilograms`, `pounds`, `miles`, `minutes`, `USD per delivery`). | `0 / 1046` | **0.00%** |
| `normalized_value` | Float | Giá trị số đã quy đổi về đơn vị chuẩn (để trống ở `36` dòng có giá trị gốc dạng khoảng `min-max` như `60 to 90` để không tự bịa số trung bình). | `36 / 1046` | **3.44%** |
| `normalized_unit` | String | Đơn vị chuẩn sau quy đổi (`kg`, `km`, `minutes`, `USD_per_delivery`, `USD_per_hour`, `USD_per_mile`; để trống ở `36` dòng dạng khoảng). | `36 / 1046` | **3.44%** |
| `evidence_text` | String | Câu văn tiếng Anh gốc chứa thông số dùng làm bằng chứng đối chiếu. | `0 / 1046` | **0.00%** |
| `extraction_method` | String | Phương pháp trích xuất thông số (`contextual_sentence_regex_v1`). | `0 / 1046` | **0.00%** |
| `confidence` | String | Mức độ tin cậy của phép trích xuất theo ngữ cảnh câu (`high`). | `0 / 1046` | **0.00%** |

---

## 3. Yêu cầu môi trường

- **Python >= 3.8** (chỉ sử dụng thư viện chuẩn của Python: `urllib`, `json`, `csv`, `re`, `html`, `datetime`, `argparse` — không cần cài thêm thư viện ngoài).

---

## 4. Hướng dẫn chạy lại

### Bước 1: Chạy thử nghiệm Giai đoạn 1 (100 bài viết + 235 categories)

```bash
python3 dronelife_crawler.py \
  --stage trial \
  --trial-limit 100 \
  --delay 3.5 \
  --output-dir data/dronelife
```

### Bước 2: Kiểm tra chất lượng dữ liệu & xuất báo cáo đối chiếu 20 bài ngẫu nhiên

```bash
python3 verify_dataset.py \
  --data-dir data/dronelife \
  --raw-file raw_sanitized_trial.jsonl \
  --sample-size 20 \
  --seed 2026
```

### Bước 3: Mở rộng thu thập toàn bộ dữ liệu (Giai đoạn 3 - Chỉ chạy sau khi duyệt Giai đoạn 1)

Chế độ `--stage full` phân trang ổn định theo `orderby=id&order=asc` (`per_page=100`), tự động ghi checkpoint từng trang vào `data/dronelife/raw_sanitized_full.jsonl`. Nếu bị ngắt giữa chừng, chạy lại đúng lệnh dưới đây sẽ **tiếp tục từ trang cuối cùng** mà không tạo bản ghi trùng lặp:

```bash
python3 dronelife_crawler.py \
  --stage full \
  --delay 5.0 \
  --output-dir data/dronelife
```

Sau khi chạy xong Giai đoạn 3, tạo lại báo cáo kiểm định chất lượng trên toàn bộ tập dữ liệu:

```bash
python3 verify_dataset.py \
  --data-dir data/dronelife \
  --raw-file raw_sanitized_full.jsonl \
  --sample-size 20 \
  --seed 2026
```

### Tùy chọn tái xuất CSV ngoại tuyến (không gửi thêm HTTP request)

Khi cần tinh chỉnh quy tắc phân loại hoặc trích xuất thông số từ dữ liệu JSON gốc đã lưu:

```bash
python3 dronelife_crawler.py --stage reprocess-trial --output-dir data/dronelife
# hoặc cho bản full:
python3 dronelife_crawler.py --stage reprocess-full --output-dir data/dronelife
```

---

## 5. Nguyên tắc tuân thủ & Đảm bảo chất lượng

1. **Giữ nguyên tiếng Anh gốc 100%:** Toàn bộ tiêu đề, tóm tắt, danh mục gốc, tags, nhãn lĩnh vực nghiên cứu (`research_domains`), giai đoạn triển khai (`deployment_stage`) và câu bằng chứng (`evidence_text`) đều giữ nguyên tiếng Anh.
2. **Không thu thập dữ liệu cá nhân (PII):** Tham số `_fields` trên API loại bỏ `author`, `author_info`, `yoast_head`; mọi địa chỉ email xuất hiện trong nội dung đều được ẩn tự động.
3. **Không suy đoán dữ liệu:** Chỉ trích xuất thông số (`payload`, `flight_range`, `flight_time`, `delivery_time`, `operating_cost`) khi câu văn có ngữ cảnh rõ ràng; giữ nguyên `value_original` + `unit_original` và chuẩn hóa sang `kg`, `km`, `minutes`, `USD_per_*` khi giá trị đơn nhất, không mơ hồ.
4. **An toàn truy cập:** Request tuần tự (không gửi song song), backoff lũy thừa khi gặp HTTP `429`/`5xx` (tối đa 3 lần retry), dừng ngay lập tức và ghi `crawl_log.csv` nếu gặp `401`, `403` hoặc CAPTCHA.
