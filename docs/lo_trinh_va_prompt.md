# DroneLife | Kế hoạch phân tích và bộ prompt thực hành

Mục tiêu của nhóm là phân tích xu hướng ứng dụng drone trong giao thông và logistics qua các bài viết trên DRONELIFE. Đơn vị đếm chính là bài viết. Mỗi thông số là một trích dẫn đã xử lý, có thể xuất hiện nhiều lần trong cùng bài.

## Cách dùng

Trong cùng cuộc trò chuyện, gửi khối 00 một lần rồi gửi lần lượt từng khối 01–10. Khi mở cuộc trò chuyện mới, gửi lại 00 cùng số giai đoạn muốn làm. Các đường dẫn tính từ thư mục dronelife_visualization. Tên tệp đầu ra là đề xuất. Nếu có đề cương hoặc tiêu chí chấm của giảng viên, gửi kèm ngay ở bước 01.

**Lưu ý trước khi bắt đầu.** Nếu đang sửa review_50.csv trong VS Code, dùng Save As để lưu phần đang sửa thành một bản riêng. Bản trên đĩa lúc kiểm tra chưa có nhận xét. Script 01_clean.py tạo lại mẫu khi chạy.

## Đã có gì trong 18 tệp tại commit d455ac9?

| Tệp hoặc nhóm tệp                                                                   | Nội dung và cách tận dụng                                                                                                                                                                                                        |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| README.md, .gitignore                                                                   | Hướng dẫn thu thập và từ điển dữ liệu gốc. Cần bổ sung cách chạy phần phân tích và Power BI.                                                                                                                       |
| prompting_log/prompting_log.md                                                          | Hai nhật ký khảo sát và thu thập. Tiếp tục ghi các lần thực hiện sau.                                                                                                                                                     |
| dronelife_crawler.py, verify_dataset.py                                                 | Thu thập, phân loại, trích xuất và kiểm tra mẫu ngoại tuyến. Không cần crawl lại.                                                                                                                                        |
| data/dronelife/raw_categories.json, raw_sanitized_trial.jsonl, raw_sanitized_full.jsonl | 235 danh mục, 100 bài thử, 11.574 bài chính thức. Tệp full còn 116 dòng metadata. Không nối trial vào full.                                                                                                               |
| data/dronelife/dronelife_categories.csv, dronelife_articles.csv, dronelife_metrics.csv  | 235 danh mục, 11.574 bài, 1.046 thông số.                                                                                                                                                                                         |
| data/dronelife/crawl_log.csv, data_quality_report.md                                    | 121 lượt yêu cầu thành công. Báo cáo ghi 20/20 mẫu đạt. Mã kiểm tra đối chiếu với JSON cục bộ, dùng tối đa 40 ký tự đầu câu bằng chứng và chưa kiểm tra trực tiếp nhãn lĩnh vực hay giai đoạn. |
| src/01_clean.py, docs/cleaning_log.md                                                   | Gắn cờ bài viết, nhận diện đường bộ, chuẩn hóa khoảng, phân loại ngữ cảnh, gộp lặp và lấy mẫu.                                                                                                                  |
| data/clean/articles_clean.csv, metrics_clean.csv, review_50.csv                         | 11.574 bài × 33 cột, 1.029 thông số × 28 cột, mẫu 50 dòng × 23 cột.                                                                                                                                                        |

## Mốc đối chiếu trước khi chỉnh quy tắc

- Từ 09/03/2014 đến 23/12/2026 theo UTC. Dùng 2015–2025 để so sánh các năm đủ tháng. Vẫn hiển thị hai năm biên kèm ghi chú khi xem toàn kỳ.
- 944 bài logistics, 53 bài gắn cờ đường bộ, 807 bài UTM. Có 7 bài vừa đường bộ vừa UTM. Hợp của ba nhóm có 1.682 bài. Đếm theo post_id duy nhất trong từng phạm vi.
- 842 bài có nhãn giai đoạn triển khai, trong đó 240 bài logistics. Toàn bộ 944 bài logistics là mẫu số để tính độ phủ nhãn. Dùng 240 bài có nhãn khi tính cơ cấu giai đoạn trong nhóm này.
- 2.946 bài và 223 thông số cần xem xét. Trong 929 thông số hợp lệ theo quy tắc, 108 có cờ quân sự. Nếu chỉ lọc hợp lệ và không gắn cờ quân sự thì còn 821 dòng, trong đó 15 dòng vẫn cần xem xét. Không tự động bỏ tất cả bài có cờ.
- Riêng logistics, với bộ lọc trên có 132 trích dẫn tải trọng từ 122 bài, 51 tầm bay từ 51 bài, 18 thời gian bay từ 17 bài và 14 thời gian giao từ 14 bài. Không có chi phí hợp lệ trong 5 dòng gốc trên toàn bộ tập.

Các số này là mốc kiểm tra. Tính lại sau khi sửa dữ liệu và ghi rõ lý do thay đổi.

## 00 · Quy ước chung

```text
Làm việc tại dronelife_visualization trong workspace Project-GROUP. Đọc docs/lo_trinh_va_prompt.md và các tệp liên quan đến bước tôi giao. Thực hiện trực tiếp đúng bước được yêu cầu, chạy kiểm thử và bàn giao kết quả thực tế. Tôn trọng các thay đổi đang có của nhóm. Không crawl lại, không sửa dữ liệu nguồn, không ghi đè nhận xét thủ công, không tự commit, push hoặc xuất bản báo cáo.

Dùng Python cho xử lý lặp lại, Notebook cho phân tích có diễn giải, Power BI Desktop cho khám phá tương tác và báo cáo. Giữ văn bản nguồn tiếng Anh, viết thuyết minh tiếng Việt. Luôn nêu đơn vị quan sát, kỳ, bộ lọc, mẫu số và số mẫu. Phân biệt số bài, số trích dẫn và số dự án. Không điền giá trị thiếu bằng 0 nếu chưa có căn cứ.

Cuối bước, nêu file đã tạo/sửa, lệnh đã chạy, kết quả kiểm tra, điều còn vướng và bước tiếp theo. Ghi thêm vào prompting_log/prompting_log.md yêu cầu thực tế, ngày, công cụ, đầu ra và cách kiểm chứng. Không ghi các bước chưa thực hiện là đã xong. Nếu chưa thao tác được Power BI, hoàn thành phần độc lập và ghi rõ phần chưa kiểm chứng trên giao diện.
```

## 01 · Chốt câu hỏi nghiên cứu và kiểm kê dữ liệu

```text
Đọc README, prompting_log, hai báo cáo chất lượng, mã crawler, verifier và script clean. Kiểm kê lại CSV và JSON cục bộ bằng Python. Xác nhận kích thước, khóa, ngày đầu/cuối, số tháng mỗi năm, quan hệ giữa các bảng, trường thiếu và phân biệt bản trial với full. Kiểm tra môi trường Python, pandas và Jupyter. Tạo requirements.txt cho các thư viện thực sự sử dụng và cập nhật khi cần.

Tạo docs/research_questions.md gồm bốn câu hỏi chính.
1. Tỷ trọng bài về logistics, đường bộ và UTM thay đổi thế nào theo năm khi tổng lượng bài của trang thay đổi?
2. Các nhóm giao nhau ra sao? Bài đường bộ đề cập những trường hợp sử dụng nào có bằng chứng?
3. Trong các bài logistics có nhãn giai đoạn, tỷ lệ kế hoạch, thử nghiệm và thương mại thay đổi thế nào? Độ phủ nhãn có đủ để so sánh không?
4. Tải trọng, tầm bay, thời gian bay và thời gian giao được đề cập ra sao trong nhóm logistics?

Với mỗi câu hỏi, lập bảng trường dữ liệu, cách tính, mẫu số, bộ lọc, biểu đồ dự kiến, hạn chế và điều kiện khiến phải thu hẹp câu hỏi. Đánh giá khả năng dùng khảo sát, cứu hộ, kinh doanh và quy định làm bối cảnh. Nêu dữ liệu bổ sung cần có để đo quy mô thị trường, số dự án hoặc chi phí thực tế. Không tự mở rộng nguồn.

Tạo docs/data_dictionary.md cho hai bảng clean, phân biệt trường gốc, trường suy ra và cờ chất lượng. Đối chiếu mô tả kiểm tra 20 bài với điều kiện checks_ok trong verify_dataset.py. Ghi rõ phạm vi kiểm chứng thực tế.
```

## 02 · Bảo toàn và rà soát mẫu 50 dòng

```text
Chưa chạy lại src/01_clean.py. Tìm bản review_50 đã có nhận xét của nhóm. Kiểm tra manual_context, manual_road, notes. Bảo toàn bản gốc và mọi bản có nhận xét. Tạo data/review/review_working.csv từ bản phù hợp nếu chưa có. Tách nhận xét do AI đề xuất thành các cột riêng ai_context, ai_road, ai_reason, ai_uncertain. Để các cột manual cho người thực sự đánh giá.

Đọc 35 dòng metric theo metric_id và 15 dòng article theo post_id. Kiểm tra evidence_text, tiêu đề, trích đoạn, URL và toàn văn cục bộ khi cần. Với metric, phân biệt per_flight_spec, cumulative_total, pilot_requirement, non_drone, other_range, unclear. Với article, phân biệt đường bộ, UTM, cả hai hoặc chưa đủ căn cứ. Dẫn đoạn bằng chứng ngắn, ghi rõ bất đồng với máy và ưu tiên các dòng cần người xem. Không suy ra tỷ lệ chính xác toàn tập từ mẫu phân tầng.

Tạo docs/review_findings.md kèm hướng dẫn điền nhãn thủ công và bảng bất đồng. Rà soát riêng 5 chi phí, M_87650_02 và các nhóm gộp có khác đơn vị hoặc khác biên nhưng trùng trung điểm. Ghi riêng ngoài mẫu 50. Kiểm tra đủ 50 khóa mẫu, không mất ghi chú. Nếu chưa có đánh giá của người, ghi rõ kết quả đang là đề xuất.
```

## 03 · Củng cố làm sạch và kiểm thử

```text
Dựa vào bước 02, kiểm tra src/01_clean.py và chỉ sửa lỗi có bằng chứng. Trước tiên cho phép xuất thử vào thư mục riêng, tách mẫu tự sinh khỏi file có nhận xét. So sánh trước/sau trước khi thay đầu ra clean và giữ nguyên bản nếu thay đổi chưa giải thích được.

Kiểm tra ngày UTC, khóa post_id và metric_id, tiêu đề trùng, bài ngắn, nhãn thiếu, cờ đường bộ và UTM. Kiểm tra chuyển đổi kg, km, phút, giá trị đơn, khoảng, lỗi số 0 và phân biệt các mẫu số USD. Xem khóa gộp post_id + metric_type + normalized_value có gộp sai trường hợp khác đơn vị hoặc khoảng không. Bảo toàn source_metric_ids, source_count và giá trị gốc. Không tự loại ngoại lệ chỉ vì số lớn. Tách tính hợp lệ kỹ thuật, phạm vi dân sự và trạng thái cần kiểm tra.

Tạo tests/test_clean.py và src/validate_data.py. Kiểm tra khóa duy nhất, khóa ngoại, mọi ID thông số gốc được truy vết đúng một lần, min <= mid <= max với dòng quy đổi thành công, cờ hợp lệ đúng ngữ cảnh. Kiểm tra chạy hai lần cho cùng đầu vào ra kết quả ổn định. Ghi số dòng và lý do thay đổi vào docs/cleaning_log.md theo cách không mất khi chạy lại. Báo các trường hợp chưa xử lý.
```

## 04 · Notebook khám phá và biểu đồ thử trên Power BI

```text
Tạo và chạy notebooks/01_quality_eda.ipynb từ đầu đến cuối bằng kernel mới. Đọc dữ liệu bằng đường dẫn tương đối chạy được từ repo hoặc thư mục notebooks. Không sao chép logic 01_clean.py. Trình bày nguồn, số dòng trước/sau, kiểu dữ liệu, độ thiếu, trùng lặp, số mẫu, phạm vi thời gian và phân bố cờ chất lượng. Giải thích ý nghĩa từng phát hiện bằng Markdown tiếng Việt.

Vẽ đường số bài và tỷ trọng theo năm, bảng giao nhau của ba cờ, biểu đồ độ phủ deployment_stage, histogram và boxplot riêng từng loại thông số cùng đơn vị. Tách thời gian giao và thời gian bay. Hiển thị số bài duy nhất cạnh số trích dẫn. Truy vết giá trị cực trị bằng metric_id, post_id, evidence_text và URL. Lưu hình cần dùng vào figures/eda/.

Nếu Power BI Desktop sẵn sàng, tạo trang nháp EDA trong báo cáo cục bộ. Nạp hai bảng clean, đặt đúng kiểu, nối một-nhiều theo post_id từ bài sang thông số. Tạo biểu đồ theo năm và bảng chi tiết để lọc ngoại lệ. So sánh ít nhất ba số đếm với Notebook. Ghi nghi vấn vào docs/eda_issues.md. Nếu có lỗi dữ liệu, quay lại bước 03, chạy lại Notebook và Refresh trước khi chốt. Không xóa dòng trực tiếp trên visual để che lỗi.
```

## 05 · Chuẩn bị bảng dùng chung cho Power BI và Python

```text
Viết và chạy src/02_prepare_analysis.py đọc hai CSV clean, xuất data/processed/articles.csv, metrics.csv và dim_date.csv mã hóa UTF-8. Dùng đúng tên cột đã ghi trong từ điển. Bảng articles giữ một dòng mỗi post_id, ngày UTC dạng date, năm, tháng, khóa sắp xếp tháng, các cờ gốc, cờ hợp ba chủ đề, trạng thái có nhãn triển khai và URL. Bảng ngày có mỗi ngày đúng một dòng, liên tục từ đầu năm đầu đến cuối năm cuối và đánh dấu kỳ biên.

Bảng metrics giữ đúng một dòng mỗi metric_id sau gộp, post_id, đơn vị, biên, trung điểm, ngữ cảnh, câu bằng chứng, ID nguồn và cờ chất lượng. Tạo cờ phân tích chính cho dòng hợp lệ, không có cờ quân sự, không chở khách và có đơn vị đúng loại. Giữ các dòng cần xem xét để đối chiếu và tạo thêm phạm vi nghiêm ngặt loại needs_review. Không mặc định nhãn bài logistics chứng minh mọi thiết bị trong bài đều là drone giao hàng.

Không nối phẳng làm nhân bản bài. Nếu cần phân tích toàn bộ research_domains, tạo bảng nối riêng có cặp post_id và domain duy nhất. Kiểm tra khóa, quan hệ, ngày và số dòng từng nhóm. Cập nhật từ điển và xuất docs/analysis_rules.md mô tả bộ lọc, cách xử lý khoảng, kỳ so sánh và ý nghĩa từng mẫu số.
```

## 06 · Tính kết quả tham chiếu trong Notebook

```text
Tạo và chạy notebooks/02_research_analysis.ipynb trên data/processed. Trả lời lần lượt bốn câu hỏi trong docs/research_questions.md. Mỗi phần có câu hỏi, cách tính, bảng số liệu, biểu đồ khi cần, nhận xét có số chứng minh và giới hạn. Tách hàm tính dùng lại vào src/03_reference_kpis.py để xuất data/processed/kpi_reference.csv phục vụ kiểm thử độc lập với DAX.

Đếm post_id duy nhất từng chủ đề và hợp ba chủ đề. Tính tỷ trọng trên tổng số bài cùng kỳ, chênh lệch điểm phần trăm và tăng trưởng số bài theo năm. Không tính tăng trưởng khi thiếu kỳ trước, kỳ trước bằng 0 hoặc hai kỳ không tương đương. Ưu tiên 2015–2025 và chú thích hai năm biên. Kiểm tra riêng năm có số bài thấp.

Tính độ phủ nhãn triển khai trong logistics và cơ cấu trên các bài logistics có nhãn. Với mỗi loại thông số, báo số dòng, số bài, trung vị, Q1 và Q3. So sánh kết quả khi loại khoảng, khi loại needs_review và khi lấy một trung vị mỗi bài trước khi tổng hợp. Chỉ phân tích tương quan nếu ghép được đúng thiết bị và điều kiện đo. Không vẽ xu hướng chi phí nếu không đủ quan sát hợp lệ.

Xuất số đối chiếu cho toàn kỳ, từng năm, từng chủ đề, giao nhóm và trường hợp rỗng. Ghi rõ tên KPI, kỳ, bộ lọc, tử số, mẫu số, giá trị và đơn vị. Kiểm tra chạy lại từ kernel mới không lỗi.
```

## 07 · Mô hình và DAX trên Power BI Desktop

```text
Thao tác trực tiếp trên Power BI Desktop nếu ứng dụng đã sẵn sàng. Kiểm tra báo cáo đang mở và tránh ghi đè bản của nhóm. Tạo hoặc tiếp tục powerbi/DroneLife_Dashboard.pbix. Dùng tham số thư mục nguồn để nạp ba CSV processed. Trong Power Query kiểm tra UTF-8, dấu thập phân, ngày UTC, kiểu Boolean và cờ 0/1. Không để bảng nháp clean tạo thêm đường lọc trùng.

Tạo quan hệ một chiều DimDate[Date] 1 → * Articles[ngày xuất bản] và Articles[post_id] 1 → * Metrics[post_id] theo đúng tên cột đã tạo. Đánh dấu bảng ngày, sắp xếp tháng theo số thứ tự, bỏ tổng hợp ID. Kiểm tra khóa phía 1 và không có đường lọc mơ hồ.

Tạo Measure DAX cho tổng bài, logistics, đường bộ, UTM, hợp ba nhóm, tỷ trọng chủ đề, YoY, số bài logistics có nhãn, độ phủ, tỷ trọng từng giai đoạn, số trích dẫn hợp lệ, số bài có thông số và trung vị riêng theo loại và đơn vị. Dùng DISTINCTCOUNT trên Metrics[post_id] khi đang lọc thông số. Mẫu số tỷ trọng chủ đề giữ kỳ và bỏ đúng bộ lọc chủ đề. Mẫu số cơ cấu triển khai giữ logistics và điều kiện có nhãn, bỏ bộ lọc từng giai đoạn. Không biến trung vị thiếu thành 0.

Lưu công thức thực tế vào powerbi/dax_measures.md kèm cách kiểm tra. Tạo bảng đối chiếu tạm, kiểm tra tổng và ít nhất hai năm với kpi_reference.csv. Lưu và xác nhận file mở được. Nếu chưa thể thao tác ứng dụng, tạo hướng dẫn Power Query, mô hình và DAX theo schema thật, ghi rõ chưa kiểm thử và không tạo file pbix giả.
```

## 08 · Thiết kế bốn trang báo cáo tương tác

```text
Dùng kết quả đã kiểm chứng ở bước 06–07. Trước khi vẽ, tạo docs/report_design.md mô tả đối tượng xem, câu hỏi, chỉ số và lý do chọn mỗi biểu đồ. Sau đó dựng trực tiếp bốn trang trong Power BI Desktop, bố cục 16:9, tiêu đề tiếng Việt, màu chủ đề nhất quán, đơn vị rõ, đủ tương phản và không chỉ dựa vào màu để phân biệt.

Trang 1 — Tổng quan. Thẻ tổng bài và số bài duy nhất thuộc ít nhất một chủ đề. Hai biểu đồ đồng bộ theo năm cho số bài và tỷ trọng. Ghi nguồn, thời gian, nhãn chồng lấn và cảnh báo kỳ chưa đủ.
Trang 2 — Giao thông. Tách đường bộ và UTM bằng hai biểu đồ có thang đo ghi rõ, thêm bảng giao nhau và danh sách tiêu đề, ngày, road_evidence, URL. Cho phép lọc xem từng bài. Không diễn giải toàn bộ UTM là giám sát đường bộ.
Trang 3 — Logistics. Thể hiện số bài, tỷ trọng, độ phủ nhãn và cột chồng 100% cho cơ cấu giai đoạn trên bài có nhãn. Hiển thị số mẫu mỗi năm và số chưa rõ. Không diễn giải tỷ lệ đưa tin là tỷ lệ thương mại hóa thực tế.
Trang 4 — Thông số trong bài logistics. Lọc mặc định theo phạm vi phân tích chính và logistics. Dùng phân bố theo loại, thẻ trung vị, số bài và số trích dẫn. Tách kg, km, phút bay và phút giao. Có bảng truy vết câu gốc và khoảng giá trị. Nếu không có mẫu chi phí hợp lệ, ghi rõ thiếu dữ liệu.

Thêm slicer năm, nút đặt lại, tooltip giải thích mẫu số, điều hướng và tương tác lọc phù hợp. Kiểm tra khi không có dữ liệu. Lưu PBIX và xuất ảnh từng trang thực tế vào figures/dashboard/ nếu khả dụng. Không dùng ảnh phác thảo làm bằng chứng đã dựng báo cáo.
```

## 09 · Đối chiếu và hoàn thiện câu chuyện dữ liệu

```text
Kiểm thử báo cáo bằng kpi_reference.csv. Tạo docs/dashboard_qa.md gồm ca kiểm thử, bộ lọc, kết quả Python, kết quả Power BI, sai lệch, trạng thái và cách sửa. Kiểm tra toàn kỳ, 2015–2025, hai năm biên, một năm giữa kỳ, giao đường bộ với UTM, logistics có nhãn, lọc từng loại thông số, loại dòng cần xem và trường hợp không có chi phí hợp lệ. Đối chiếu số đếm chính xác và số thập phân theo độ chính xác hiển thị. Chưa kiểm tra được thì ghi chưa kiểm tra.

Kiểm tra Refresh, chuyển trang, đặt lại bộ lọc, tooltip, đường dẫn bài gốc và các nhãn bị cắt. Nếu sai số, truy ngược về bộ lọc, DAX, quan hệ, kiểu dữ liệu hoặc script. Sửa đúng nơi và chạy lại các bước bị ảnh hưởng. Xác nhận lưu và mở lại báo cáo.

Viết docs/insights.md theo mạch tổng quan → giao thông → logistics → thông số. Mỗi nhận định phải có số liệu, mẫu số, kỳ so sánh, tên biểu đồ, nguồn truy vết và giới hạn. Nêu câu hỏi chưa trả lời được. Không khẳng định quan hệ nhân quả, quy mô thị trường hay hiệu suất vận hành ngoài phạm vi dữ liệu.
```

## 10 · Đóng gói và chuẩn bị bảo vệ

```text
Đọc tiêu chí giảng viên nếu có trong project. Cập nhật README để thành viên khác chạy lại từ dữ liệu đã có trên Windows. Ghi rõ môi trường, thứ tự lệnh, cách bảo toàn manual review, chạy Notebook, đổi đường dẫn Power Query, Refresh và kiểm tra số liệu. Cập nhật requirements.txt và .gitignore cho file tạm. Không xóa dữ liệu hay lịch sử làm việc của nhóm.

Soạn reports/final_report.docx và reports/presentation.pptx theo mẫu được cung cấp nếu có. Nếu không có mẫu, dùng cấu trúc mục tiêu, nguồn, phương pháp, kiểm định, lý do chọn biểu đồ, bốn câu hỏi, phát hiện, giới hạn và kết luận. Chỉ dùng hình đúng với số đã kiểm chứng. Phân biệt kết quả Python với phần Power BI chưa xác nhận. Thêm reports/demo_script.md hướng dẫn trình diễn lọc một năm, xem giao nhóm và truy vết một thông số về bài gốc.

Chạy kiểm thử, thực thi lại Notebook và kiểm tra các file bàn giao. Lập checklist đã hoàn thành, chưa kiểm chứng, phần cần nhóm xác nhận, đường dẫn và phiên bản cuối. Không tự nộp bài hoặc chia sẻ ra ngoài.
```

## Khi thấy biểu đồ bất thường

```text
Khoanh vùng biểu đồ [tên trang và biểu đồ], bộ lọc [kỳ và nhóm], giá trị đang thấy [số]. Tái tính bằng Python trên processed, truy ngược về clean và dữ liệu gốc theo ID. Kiểm tra lần lượt cách đếm, mẫu số, quan hệ Power BI, kiểu dữ liệu, quy đổi và ngữ cảnh. Ghi bằng chứng trước khi sửa. Nếu lỗi ở dữ liệu thì bổ sung test, sửa script, chạy lại đầu ra và Notebook liên quan rồi Refresh Power BI. Nếu lỗi ở DAX hoặc visual thì sửa tại báo cáo. Nếu giá trị đúng nhưng hiếm thì giữ lại và chú thích. Báo số trước/sau và cách kiểm tra lại.
```
