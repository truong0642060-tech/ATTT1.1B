# ATTT – Case Study 1.1B

Cá nhân hóa dịch vụ bằng dữ liệu khách hàng – Công ty Minh Tâm (giả định).

## Chạy dự án

Yêu cầu Python 3.10 trở lên (đã kiểm thử bằng Python 3.12; tương thích thư viện chuẩn Python 3.13). Không cần cài pip package, MySQL, Docker hay API AI.

Chạy tại thư mục có `main.py`:

```powershell
python -m unittest discover -s tests -v
python main.py
```

## Tài liệu và dữ liệu

- `data/MH_01*.pdf`, `data/MH_02*.pdf`, sơ đồ MH-03 (PNG) và `data/CaseStudy_1_1B_TV2.docx`: tài liệu gốc của nhóm, được giữ nguyên.
- `data/MH01_customers.csv`: chuyển 30 bản ghi từ MH-01 sang CSV để kiểm tra tự động; STT bỏ khỏi schema AI.
- `data/test_cases.json`: 30 ca kiểm thử tổng hợp, liên hệ theo STT MH-01. Dữ liệu nhạy cảm chèn vào là giả lập, không phải PII trong MH-01.
- `data/retention_records.json`: 28 bản ghi mô phỏng kiểm tra đúng hạn, trễ hạn, còn hạn và một audit log có giữ theo phê duyệt.
- `config/field_policy.json`: danh sách trường theo MH-02 và TV2 (F01–F12).
- `config/security_policy.json`: chính sách TV2 mục 3.1, ánh xạ KHO-01 đến KHO-07.
- `src/`: module kiểm tra, lưu giữ, bằng chứng và đo lường.
- `tests/`: kiểm thử tự động.
- `evidence/`: 10 file CSV/JSON sinh lại sau mỗi lần chạy.
- `TV3_NOI_DUNG_BAO_CAO.md`: nội dung báo cáo gợi ý, checklist đồng bộ tài liệu nhóm.

## Quy tắc mã khách hàng

- Mã nguồn `KH_xxxxxx` (6 chữ số): chặn khỏi prompt, log, output; vẫn nhận diện dạng KH001 cũ trong kiểm thử hồi quy.
- Mã giả danh `MT_xxxx` (4 chữ số như MT_0001): cho phép vào prompt khi có cờ mô phỏng phê duyệt, nhưng chặn ở log và đầu ra công khai. Không được coi mã giả danh là dữ liệu ẩn danh tuyệt đối. Cờ kiểm thử không thay thế cơ chế phê duyệt thực tế.
- TV2 còn ghi dạng MT_ + 8 ký tự. Bản demo thống nhất theo chính dữ liệu MH-01 thực tế và MH-02; định danh ngẫu nhiên dài hơn là hướng triển khai thật.

## Giới hạn

- Regex chỉ kiểm thử những mẫu đã gắn nhãn, bao gồm họ tên có nhãn, không phát hiện mọi PII trong văn bản tự do.
- DMR 100% là 6/6 nhóm trường F07–F12 không có trong schema MH-01; không phải kiểm chứng ETL từ bộ dữ liệu thô. F05 (lượt xem/giỏ hàng) chưa được cung cấp trong MH-01.
- MH-06 mô phỏng TTL T1, không xóa cơ sở dữ liệu thật, không thực hiện các điều khoản xóa vật lý, hủy vector/chỉ mục, đồng bộ bảng khóa, khôi phục backup, xác nhận nhà cung cấp hay xử lý quyền chủ thể T2–T5 trên hạ tầng thật.
- KHO-01 chỉ mô phỏng bản sao AI 90 ngày, không áp TTL này cho hồ sơ giao dịch/pháp lý. Mốc rà soát 24 tháng và xóa vật lý trong 30 ngày thuộc quy trình thực tế.
- KHO-02 mô phỏng TTL của bản dữ liệu giả danh, không áp máy móc TTL cho bảng khóa riêng ngoài quy trình liên quan; cần kiểm tra theo yêu cầu xóa, thời gian dịch vụ và chính sách nhóm.
- KHO-07 dùng thời điểm hoàn tất phản hồi chính xác để kiểm tra zero-retention; các bản ghi chỉ là metadata giả lập.
- Chưa đánh giá chất lượng mô hình AI thật.

Số liệu được cố định tại 12:00 24/12/2026 (ICT) để tái lập. Kết quả kiểm thử: 8 phương thức unittest OK, 30/30 TC PASS; 25/25 đối tượng được phát hiện; DMR 100% theo schema; 18/28 bản ghi đến hạn được loại khỏi danh sách, 9 đúng hạn (50%), 9 trễ; 0 quá hạn còn lại, 7/7 kho có bằng chứng mô phỏng.
