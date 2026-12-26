# Nội dung ghép vào báo cáo chung – Thành viên 3 (Case Study 1.1B)

**Phạm vi:** đề bài yêu cầu MH-05, MH-06, chỉ số, mẫu xác nhận xóa và đánh giá giới hạn. Báo cáo chung phải trình bày trong một file Word rồi xuất PDF (6–12 trang, kèm phụ lục dữ liệu giả lập). Source code GitHub là minh chứng bổ sung, không thay thế báo cáo. Nội dung dưới đây là phần TV3 để ghép và rút gọn theo dung lượng chung, chưa phải báo cáo cuối của cả nhóm.

## 1. Quy trình kiểm tra đầu vào/đầu ra (MH-05)

1. Cổng chuẩn bị dữ liệu đối chiếu danh sách cho phép: sử dụng các trường đã được phê duyệt theo MH-02; F07–F12 không được đi vào vùng AI. Mã khách hàng nguồn KH_xxxxxx phải được giả danh; bảng khóa tách riêng của Minh Tâm.
2. Bộ kiểm tra đầu vào nhận prompt, quét thông tin định danh, số điện thoại, thẻ thanh toán, email và mẫu bổ sung (CCCD, IP, tên có nhãn, CVV). Phát hiện thì chặn bản gốc, cách ly và kiểm tra lại bản đã che trước khi cân nhắc gửi AI. Chỉ cho phép pseudo_id MT_xxxx trong ngữ cảnh đầu vào được phê duyệt. Cờ phê duyệt trong chương trình chỉ là giả lập.
3. Bộ kiểm tra đầu ra quét response; nếu phát hiện định danh gốc, pseudo_id không cần công bố hoặc PII thì chặn phản hồi, không trả nguyên bản. Đây là quy tắc bảo thủ cho demo, phù hợp mục tiêu hạn chế rò rỉ.
4. Bộ kiểm tra log chặn các mẫu định danh, thanh toán, pseudo_id và PII, chỉ giữ metadata cần thiết. Không in hoặc ghi nội dung test nhạy cảm vào file kết quả CSV. Log thực tế còn cần thiết kế danh sách trường cho phép và không chứa nội dung prompt/output.
5. Nếu phát hiện lọt dữ liệu, dừng/cách ly luồng liên quan, thông báo bộ phận chịu trách nhiệm và thực hiện quy trình xóa theo chính sách TV2.

Bộ kiểm thử riêng tạo 30 tình huống tổng hợp, gắn STT với 30 bản ghi giả danh MH-01; dữ liệu nhạy cảm cố ý chèn là giả lập, không phải nội dung thật từ PDF MH-01. Kết quả chi tiết: evidence/MH05_test_results.csv. Ca TC016/TC030 kiểm tra cho phép MT khi phê duyệt; TC017–TC020 kiểm soát lộ mã hoặc mã sai định dạng.

| Chỉ số | Giá trị | Giải thích |
|---|---:|---|
| Ca kiểm thử đạt | 30/30 | Đúng kỳ vọng, đúng loại và nội dung phát hiện, không còn literal đã gắn nhãn sau che |
| Ca có mẫu bị cấm | 22 | Đều bị chặn |
| Đối tượng nhạy cảm/bị cấm phát hiện đúng | 25/25 | 100% trên bộ mẫu hiện tại |
| Phát hiện nhầm | 0 | Không có đối tượng bị gắn nhầm trong bộ mẫu |
| Ca nhạy cảm được chấp thuận sai | 0 | Chỉ số lọt qua cổng mô phỏng, không phải rò rỉ thực tế |
| Kiểm tra che thất bại | 0 | Kiểm tra giá trị kỳ vọng và quét lại |

Tỷ lệ phát hiện = số đối tượng nhạy cảm/bị cấm phát hiện đúng / tổng số đối tượng được gắn nhãn cần phát hiện × 100%. Mục tiêu ≥98% của TV2 đạt trên bộ thử, chưa đủ để kết luận trên dữ liệu thật.

## 2. Giảm thiểu dữ liệu

MH-02 chỉ định loại F07–F12 gồm họ tên, số điện thoại, email, thông tin thanh toán, IP chi tiết và ghi chú thô. TV3 đối chiếu schema MH-01 đã chuyển CSV với các trường này. Có 6/6 nhóm trường không xuất hiện, DMR = 6/6 × 100% = 100%. Có 30 mã MT_0001–MT_0030 duy nhất, không phát hiện mẫu PII trong các cột còn lại bằng Regex. Minh chứng: evidence/MH06_field_minimization.csv và MH06_minimization_metrics.json.

Giới hạn: chỉ kiểm tra schema và mẫu đã làm sạch, không có bộ dữ liệu thô để kiểm chứng ETL từng bản ghi. MH-01 không có lượt xem/giỏ hàng (F05) nên không suy diễn rằng đã triển khai hay kiểm thử F05. Số STT là chỉ mục tài liệu, không phải trường AI.

## 3. Thời hạn và bằng chứng xóa (MH-06)

Áp dụng chính sách TV2 mục 3.1, kiểm tra tại 12:00 ngày 24/12/2026 (ICT), cố định để tái lập. Mỗi kho có ca đến hạn, trễ hạn và còn hạn. Ngày đến hạn bằng thời điểm phát sinh cộng TTL, riêng log kiểm toán cộng 12 tháng lịch; embedding không được vượt quá hạn dữ liệu nguồn; prompt/output đến hạn ngay khi trả kết quả. Ngoại lệ audit log có phê duyệt điều tra được giữ lại.

| Kho | Quy tắc áp dụng trong mô phỏng | Đến hạn / đã loại | Đúng hạn | Quá hạn còn lại |
|---|---|---:|---:|---:|
| KHO-01 | Bản sao phục vụ AI tối đa 90 ngày; không áp cho dữ liệu nghiệp vụ | 2/2 | 1 | 0 |
| KHO-02 | Tập giả danh 90 ngày | 2/2 | 1 | 0 |
| KHO-03 | Sandbox tối đa 30 ngày | 2/2 | 1 | 0 |
| KHO-04 | Embedding tối đa 90 ngày và theo hạn nguồn | 2/2 | 1 | 0 |
| KHO-05 | Log kỹ thuật 7 ngày; audit log 12 tháng (1 ngoại lệ điều tra) | 4/4 | 2 | 0 |
| KHO-06 | Sao lưu xoay vòng 14 ngày | 2/2 | 1 | 0 |
| KHO-07 | Không lưu prompt/output sau khi trả phản hồi | 4/4 | 2 | 0 |
| Tổng | 28 bản ghi giả lập | 18/18 | 9 | 0 |

- Tỷ lệ xóa đúng hạn = 9/18 = 50%, **không đạt mục tiêu 100%** của TV2; bộ thử cố ý có 9 bản ghi quá hạn để minh họa phát hiện và khắc phục. Không được diễn giải là hệ thống thực tế đạt tuân thủ.
- Số bản ghi quá hạn trước/sau mô phỏng xóa: 9/0.
- Tỷ lệ xác minh mô phỏng = 18/18 = 100%; chỉ kiểm tra không còn mã bản ghi trong danh sách kết quả.
- 10 bản ghi còn lại gồm 9 chưa đến hạn (prompt/output đang xử lý trong bộ nhớ) và 1 audit log có ngoại lệ giữ.
- Có bằng chứng mô phỏng cho cả 7 kho và 9 loại bản ghi; tham khảo evidence/MH06_deletion_evidence.csv, MH06_store_summary.csv, MH06_retention_results.csv.

Phương pháp xóa thực tế và chứng từ cần đối chiếu theo TV2 mục 3.1: KHO-01 truy vấn và báo cáo xóa; KHO-02 truy vấn và nhật ký xóa bảng khóa; KHO-03 biên bản hủy môi trường; KHO-04 truy vấn và nhật ký xóa vector; KHO-05 cấu hình TTL, log chu kỳ xóa/audit; KHO-06 lịch xoay vòng và biên bản khôi phục áp lại danh sách xóa; KHO-07 cấu hình zero-retention và báo cáo kiểm toán. Chương trình chưa thực hiện các thao tác này thật. Mô phỏng chỉ T1, chưa thực thi các trigger T2–T5.

## 4. Mẫu xác nhận xóa (dùng mẫu TV2 mục 8.2 đã có, không làm hai bản)

Giữ một mẫu của cả nhóm. Khi điền minh chứng demo: ghi sự kiện T1, thời điểm kiểm tra, phạm vi giả lập, số lượng từng kho theo bảng trên, phương pháp “loại khỏi danh sách mô phỏng”, tham chiếu DELxxx trong CSV, ngoại lệ audit log. Không điền chữ ký doanh nghiệp hoặc nhà cung cấp như bằng chứng thật. Khi triển khai thật, người đối soát Minh Tâm chỉ ký sau khi đủ chứng từ thực tế; nếu còn sót thì cách ly, xử lý lại và không xác nhận hoàn tất.

## 5. Đánh đổi và giới hạn

Dữ liệu lịch sử mua, khu vực gần đúng và phản hồi sạch có ích cho gợi ý, nhưng dữ liệu càng chi tiết càng tăng nguy cơ tái định danh và rò rỉ. Lọc PII, giới hạn hành vi 90 ngày và không lưu prompt/output giảm bề mặt rủi ro; đổi lại có thể mất ngữ cảnh, tín hiệu mua dài hạn và dữ liệu phân tích gian lận/đánh giá. Mã giả danh vẫn có khả năng liên kết chéo, không đồng nghĩa ẩn danh. Regex có thể bỏ sót tên không có nhãn, dạng viết khác, diễn đạt gián tiếp, dữ liệu suy luận và gây chặn nhầm ngoài bộ mẫu.

Đề xuất nếu triển khai thật: đối chiếu precision@k và recall@k trên cùng tập đánh giá đã được phê duyệt trước và sau giảm thiểu; theo dõi recall/false positives bộ lọc bằng mẫu đa dạng; kiểm tra xóa xuyên kho, nhà thầu phụ và khi khôi phục sao lưu. Chỉ bổ sung trường hoặc kéo dài TTL nếu cải thiện chất lượng đáng kể và được phê duyệt. Chưa huấn luyện mô hình thật nên không báo cáo số liệu độ chính xác gợi ý giả tạo. Minh Tâm chịu trách nhiệm kiểm soát/phê duyệt/đối soát, NCC chịu trách nhiệm thực hiện các nghĩa vụ ở vùng xử lý mình vận hành, theo MH-04.

## 6. Điểm cần thống nhất khi ghép báo cáo chung

Các file PDF/PNG/DOCX gốc của thành viên 1 và 2 trong ZIP vẫn được giữ nguyên, không tự sửa nội dung của họ.

- TV1 MH-01 và MH-02 dùng MT_xxxx (4 chữ số). TV2 mục 1, biểu mẫu 8.1 còn ghi MT_ + 8 ký tự: sửa thành “MT_xxxx (4 chữ số trong bộ mô phỏng; triển khai thật dùng mã ngẫu nhiên đủ dài)”. Không đổi mã giả danh thành KH. KH_xxxxxx là mã gốc, cần giữ nội bộ và chặn trước AI.
- MH-02/MH-01 dùng quận/huyện hoặc tỉnh/thành; TV2 ghi phường/xã hoặc tỉnh/thành. Thống nhất báo cáo thành “quận/huyện hoặc tỉnh/thành; gộp nhóm khi quá ít khách”, không bổ sung địa chỉ chi tiết. Nhắc rủi ro liên kết chéo.
- MH-01 chưa có F05 (lượt xem/giỏ hàng). Với dữ liệu hiện có, ghi rõ chưa dùng F05 trong demo; nếu nhóm muốn chứng minh dùng F05, TV1 phải cung cấp dữ liệu bổ sung giả lập.
- MH-03 có nút suy luận prompt/output nhưng chưa gắn mã KHO-07; chú thích nút “KHO-07: prompt/đầu ra tạm tại NCC, zero-retention”; bổ sung luồng xóa từ KHO-01, KHO-02, KHO-04, KHO-07 theo TV2 mục 4.1, cùng luồng yêu cầu xóa của chủ thể. Không biến kho tạm thành kho lưu bền vững.
- Dùng bảng số liệu mới (30 TC, 28 bản ghi lưu giữ, 7 kho, DMR 100% theo schema); không dùng kết quả cũ (15 TC, 10 bản ghi, 8 kho, 25% đúng hạn).
- Mẫu xác nhận xóa đã hiện diện trong TV2 mục 8.2; chỉ dùng một mẫu, TV3 bổ sung kết quả/giới hạn mô phỏng.
- Kiểm tra bố cục báo cáo cuối 6–12 trang, gồm MH-01…MH-06, bảng CIA/Privacy, yêu cầu nhà cung cấp, kế hoạch tuân thủ, 2 biểu mẫu, đánh giá và phụ lục; xuất PDF từ Word.

## 7. Thao tác trên máy người dùng

Giải nén ZIP ở một nơi khác trước; sao chép config, data, evidence, src, tests, main.py, README.md và file hướng dẫn vào thư mục repository ATTT1.1B đang có, chọn Replace/Overwrite nếu trùng file. Không xóa .git hoặc .gitignore của repo. Chạy:
```powershell
python -m unittest discover -s tests -v
python main.py
git status
git add .
git commit -m "Sync MH05 MH06 with TV1 and TV2"
git push
```
Chỉ push dữ liệu giả lập/tài liệu nhóm được phép chia sẻ. Kiểm tra git status và báo cáo chung sau khi chạy. Nộp Word/PDF theo yêu cầu giảng viên; GitHub không bắt buộc.
