# A10 · Bài thực hành

Mở thư mục của từng bài và làm theo README tại đó. Cả ba bài sử dụng thư viện chuẩn của Python 3.

- [Bài 1 · Đối soát doanh thu đơn hàng](Bai_1/README.md)
- [Bài 2 · Tính thanh toán v1](Bai_2/README.md)
- [Bài 3 · Tính thanh toán v2](Bai_3/README.md)

Từ thư mục hiện tại, có thể chạy toàn bộ 13 kiểm thử bằng các lệnh sau.

```sh
(cd Bai_1 && python3 -B -m unittest -v test_reconcile_orders) &&
(cd Bai_2 && python3 -B -m unittest -v test_checkout_v1) &&
(cd Bai_3 && python3 -B -m unittest -v test_checkout_v2)
```

Mỗi thư mục bài thanh toán kèm một bản `checkout_common.py` để chạy riêng. Bài 3 kèm đầu vào và đầu ra thực tế của v1 dùng cho kiểm thử tương thích.

## Ghi chú sử dụng AI

Codex để triển khai mã nguồn, viết và chạy kiểm thử, đối chiếu kết quả bằng phép tính độc lập và soạn README.
