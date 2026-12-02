# PHAN TICH - VNPAY Reconciliation CLI

## 1. Phân tích input/output

| Chức năng | Input | Output / xử lý |
|---|---|---|
| 1. Tóm tắt | Hai sổ giao dịch | In số giao dịch và tổng tiền từng sổ. Sổ rỗng có số lượng 0, tổng tiền 0đ. |
| 2. Thêm giao dịch | Chọn sổ, mã, số tiền | Thêm vào cuối sổ khi hợp lệ. Mã bỏ khoảng trắng hai đầu, đổi chữ hoa, bắt đầu VP và có ít nhất 4 chữ số phía sau; không trùng trong sổ đó. Tiền là số nguyên dương. Dữ liệu sai in lỗi, không thêm. |
| 3. Đối soát | Chọn giải pháp 1 hoặc 2 | In giao dịch chỉ có ở hệ thống, chỉ có ở ngân hàng, và giao dịch lệch tiền. Mã tăng dần; nhóm rỗng in (không có). Không sửa sổ gốc. |
| 4. Benchmark | n = 1000, 2000, 4000 | Dùng timeit đo thời gian mỗi giải pháp, in ms và hệ số so với n trước. |
| 5. Thoát | Lựa chọn 5 | In thông báo kết thúc đúng đề. |

## 2. Luồng chương trình

1. Tạo hai sổ bằng make_books().
2. In menu chính và nhận lựa chọn.
3. Lựa chọn 1: gọi summary() cho từng sổ và in.
4. Lựa chọn 2: chọn sổ, nhập mã và tiền, gọi add_tx(); bắt ValueError và in thông báo.
5. Lựa chọn 3: chọn thuật toán, gọi hàm đối soát rồi in ba nhóm.
6. Lựa chọn 4: gọi benchmark() và in bảng thời gian.
7. Lựa chọn sai in thông báo quy định và quay lại menu. Lựa chọn 5 in lời chào và dừng.

## 3. Hai giải pháp đối soát

### Giải pháp 1: tìm kiếm tuần tự lồng nhau

Với mỗi giao dịch trong sổ hệ thống, duyệt sổ ngân hàng để tìm mã giống nhau. Không tìm thấy thì chỉ có ở hệ thống; tìm thấy nhưng tiền khác thì ghi nhận lệch tiền. Sau đó duyệt sổ ngân hàng để tìm mã không có trong hệ thống.

Mã giả:

```text
only_system = []
only_bank = []
different_amount = []
for tx_system in system:
    tìm tx_bank có cùng mã trong bank
    nếu không tìm thấy: thêm mã vào only_system
    nếu tìm thấy và tiền khác: thêm (mã, tiền hệ thống, tiền ngân hàng)
for tx_bank in bank:
    nếu không có mã trong system: thêm mã vào only_bank
sắp xếp ba nhóm theo mã
trả về ba nhóm
```

Dữ liệu mẫu:

- Chỉ có ở hệ thống: VP1005
- Chỉ có ở ngân hàng: VP1004
- Lệch tiền: VP1003, hệ thống 89.000đ, ngân hàng 98.000đ

Thời gian O(n × m), nếu hai sổ cùng n giao dịch thì O(n²). Bộ nhớ phụ O(k), với k là số sai lệch.

### Giải pháp 2: sắp xếp và hai con trỏ

Tạo bản sao hai sổ và sắp xếp theo mã. Dùng hai chỉ số i và j. Mã hệ thống nhỏ hơn thì chỉ có ở hệ thống; mã ngân hàng nhỏ hơn thì chỉ có ở ngân hàng; mã bằng nhau thì so tiền và tăng cả hai chỉ số. Khi một sổ hết, các giao dịch còn lại thuộc nhóm chỉ có ở sổ đó.

Mã giả:

```text
system_sorted = bản sao system, sắp xếp theo mã
bank_sorted = bản sao bank, sắp xếp theo mã
i = 0; j = 0
while i < len(system_sorted) and j < len(bank_sorted):
    nếu mã system[i] < mã bank[j]: ghi chỉ có ở hệ thống; i += 1
    nếu mã system[i] > mã bank[j]: ghi chỉ có ở ngân hàng; j += 1
    nếu mã bằng nhau: so tiền; i += 1; j += 1
ghi các giao dịch còn lại của sổ chưa hết
trả về ba nhóm
```

Kết quả trên dữ liệu mẫu giống giải pháp 1. Vì hai bản sao đã sắp xếp, các nhóm được tạo theo thứ tự mã. Sổ gốc và thứ tự ghi nhận không thay đổi.

Thời gian O(n log n + m log m); bước hai con trỏ O(n + m). Bộ nhớ phụ O(n + m) để giữ bản sao và kết quả.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n²), chậm khi sổ lớn | O(n log n + m log m), phù hợp sổ lớn |
| Bộ nhớ phụ | O(k), ít bộ nhớ tìm kiếm | O(n + m), cần bản sao để bảo toàn sổ |
| Dễ đọc | Trực quan, dễ hiểu | Cần hiểu sắp xếp và hai con trỏ |
| Dễ bảo trì | Ít bước, dễ sửa nhưng hiệu năng hạn chế | Luồng so sánh rõ, cần giữ đúng điều kiện con trỏ |
| Phù hợp bối cảnh | Sổ nhỏ, kiểm tra đơn giản | Đối soát hàng trăm nghìn giao dịch |

Số đo thử nghiệm trên môi trường Python hiện tại (ms, một lần chạy; thời gian có thể khác theo máy):

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1000 | 26.0 | 1.1 |
| 2000 | 108.7 (x4.2) | 1.8 (x1.7) |
| 4000 | 435.2 (x4.0) | 3.4 (x1.9) |

Khi nộp bài, chạy `python main.py`, chọn chức năng 4 để lấy số đo thực tế trên máy của bạn; thời gian phụ thuộc CPU, hệ điều hành và phiên bản Python.

**Lựa chọn:** dùng giải pháp 2 trong ngày sale. Dù cần bộ nhớ phụ để sao chép và sắp xếp, độ phức tạp thấp hơn đáng kể và đáp ứng mục tiêu 100.000 giao dịch trong 2 giây trên máy phù hợp. Giải pháp 1 được giữ lại làm phương án dễ hiểu để đối chiếu kết quả.
