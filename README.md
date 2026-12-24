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

## 2. Yêu cầu môi trường

- **Python >= 3.8** (chỉ sử dụng thư viện chuẩn của Python: `urllib`, `json`, `csv`, `re`, `html`, `datetime`, `argparse` — không cần cài thêm thư viện ngoài).

---

## 3. Hướng dẫn chạy lại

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

## 4. Nguyên tắc tuân thủ & Đảm bảo chất lượng

1. **Giữ nguyên tiếng Anh gốc 100%:** Toàn bộ tiêu đề, tóm tắt, danh mục gốc, tags, nhãn lĩnh vực nghiên cứu (`research_domains`), giai đoạn triển khai (`deployment_stage`) và câu bằng chứng (`evidence_text`) đều giữ nguyên tiếng Anh.
2. **Không thu thập dữ liệu cá nhân (PII):** Tham số `_fields` trên API loại bỏ `author`, `author_info`, `yoast_head`; mọi địa chỉ email xuất hiện trong nội dung đều được ẩn tự động.
3. **Không suy đoán dữ liệu:** Chỉ trích xuất thông số (`payload`, `flight_range`, `flight_time`, `delivery_time`, `operating_cost`) khi câu văn có ngữ cảnh rõ ràng; giữ nguyên `value_original` + `unit_original` và chuẩn hóa sang `kg`, `km`, `minutes`, `USD_per_*` khi giá trị đơn nhất, không mơ hồ.
4. **An toàn truy cập:** Request tuần tự (không gửi song song), backoff lũy thừa khi gặp HTTP `429`/`5xx` (tối đa 3 lần retry), dừng ngay lập tức và ghi `crawl_log.csv` nếu gặp `401`, `403` hoặc CAPTCHA.
