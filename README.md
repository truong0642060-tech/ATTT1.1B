# ATTT – Case Study 1.1B

## 1. Giới thiệu

Đề tài: Cá nhân hóa dịch vụ bằng dữ liệu khách hàng.

Dự án mô phỏng các biện pháp kiểm tra, bảo vệ và quản trị dữ liệu khách hàng trong hệ thống AI của công ty Minh Tâm.

## 2. Phạm vi triển khai

- Phát hiện dữ liệu nhạy cảm bằng Regex.
- Kiểm tra prompt đầu vào.
- Kiểm tra phản hồi đầu ra AI.
- Kiểm tra nhật ký hệ thống.
- Kiểm tra thời hạn lưu giữ dữ liệu.
- Mô phỏng xóa dữ liệu hết hạn.
- Tính toán các chỉ số bảo mật.
- Xuất minh chứng MH-05 và MH-06.

## 3. Công nghệ sử dụng

- Python 3.13
- Regular Expressions
- JSON
- CSV
- Unittest
- Git và GitHub

## 4. Cấu trúc dự án

- `config/`: Chính sách bảo mật và thời hạn lưu giữ.
- `data/`: Dữ liệu kiểm thử giả lập.
- `src/`: Các module xử lý bảo mật.
- `tests/`: Kiểm thử tự động.
- `evidence/`: Minh chứng kiểm thử và xóa dữ liệu.
- `main.py`: Chương trình chính.

## 5. Hướng dẫn chạy

Chạy chương trình:

`python main.py`

Chạy kiểm thử tự động:

`python -m unittest discover -s tests -v`

## 6. Minh chứng

MH-05: Kết quả kiểm thử phát hiện dữ liệu nhạy cảm trong prompt, phản hồi và log.

MH-06: Kết quả kiểm tra thời hạn lưu giữ, chỉ số bảo mật và bằng chứng xóa dữ liệu mô phỏng.

## 7. Giới hạn

- Chỉ sử dụng dữ liệu giả lập.
- Không kết nối với mô hình AI thực tế.
- Regex không đảm bảo phát hiện toàn bộ dữ liệu nhạy cảm.
- Thao tác xóa được mô phỏng trong bộ nhớ.
- Chính sách lưu giữ cần được đồng bộ với thành viên phụ trách quản trị dữ liệu.
- Tỷ lệ giảm thiểu dữ liệu sẽ được cập nhật sau khi tích hợp dữ liệu của thành viên 1.