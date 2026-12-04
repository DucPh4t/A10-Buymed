# Bài 3 · Tính thanh toán v2

## Chạy chương trình

```sh
python3 checkout_v2.py sample_v2.json
python3 checkout_v2.py < sample_v2.json
```

Kết quả chạy mẫu được lưu ở [sample_v2_output.json](sample_v2_output.json). Ba đơn mẫu có `eligible = subtotal` nên kết quả khớp với ba đơn tương ứng của v1.

## Thay đổi so với v1

V2 yêu cầu `eligible` là số nguyên trong khoảng `[0, subtotal]`. Giống hai trường tiền còn lại, giá trị boolean, số thập phân, chuỗi hoặc `null` bị loại. Đơn sai trả về `id` và `error=INVALID_INPUT`.

Hai phiên bản dùng chung công thức và giao diện trong `checkout_common.py`. V1 dùng `subtotal` làm căn cứ giảm giá. V2 dùng `eligible` cho cả ngưỡng `> 600_000` và phép tính `min(eligible * 8 // 100, 115_000)`. Miễn phí giao hàng dựa trên `subtotal >= 1_200_000`. Tổng thanh toán lấy `subtotal` đầy đủ, trừ khoản giảm rồi cộng phí giao hàng sau miễn giảm.

Ví dụ, đơn có `subtotal=1_200_000`, `eligible=600_000` và `shipping=30_000` được miễn phí giao hàng, giảm tự động 0 VND và có tổng 1.200.000 VND.

## Kiểm thử và kiểm tra tương thích

```sh
python3 -B -m unittest -v test_checkout_v2
```

Bộ kiểm thử kiểm tra ngưỡng, làm tròn, trần giảm, miễn phí giao hàng khi `eligible` thấp, và các lỗi đầu vào. Kiểm thử tương thích lấy 39 đơn từ [v1_compatibility_input.json](v1_compatibility_input.json), thêm `eligible=subtotal`, chạy v2 và so sánh toàn bộ mảng với kết quả thực tế của v1 trong [v1_compatibility_output.json](v1_compatibility_output.json). Kết quả chạy kiểm thử được lưu ở [test_results.txt](test_results.txt).

Để đối chiếu lại đầu ra v1 từ thư mục này, chạy lệnh sau.

```sh
python3 ../Bai_2/checkout_v1.py v1_compatibility_input.json
```
