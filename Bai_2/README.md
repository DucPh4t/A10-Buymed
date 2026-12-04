# Bài 2 · Tính thanh toán v1

## Chạy chương trình

```sh
python3 checkout_v1.py sample_v1.json
python3 checkout_v1.py < sample_v1.json
```

Chương trình nhận một mảng JSON và ghi một mảng JSON ra `stdout` theo thứ tự đầu vào. Đầu ra thực tế cho hai lệnh trên được lưu ở [sample_v1_output.json](sample_v1_output.json).

## Quy tắc xử lý

- `subtotal` và `shipping` phải là số nguyên từ 0 đến 1.000.000.000. Đơn có trường bắt buộc bị thiếu hoặc sai kiểu hay ngoài phạm vi trả về đúng hai trường `id` và `error`, với giá trị lỗi `INVALID_INPUT`. Các phần tử còn lại tiếp tục được xử lý.
- Với `subtotal > 600_000`, khoản giảm bằng `min(subtotal * 8 // 100, 115_000)`. Phép chia nguyên làm tròn xuống và chỉ tính trên tiền hàng.
- Với `subtotal >= 1_200_000`, đặt phí giao hàng về 0 dựa trên subtotal trước giảm. `voucher_discount` luôn là 0.

Theo hợp đồng đầu vào, mỗi đơn có một `id` chuỗi duy nhất. Nếu một phần tử ngoài hợp đồng thiếu ID chuỗi, chương trình trả `id: null` và `error: INVALID_INPUT` để giữ vị trí phần tử. JSON sai cú pháp hoặc đầu vào cấp cao nhất khác mảng được báo trên `stderr` với mã thoát khác 0.

## Kiểm thử và kết quả thực tế

```sh
python3 -B -m unittest -v test_checkout_v1
```

Sáu kiểm thử v1 kiểm tra cả file và `stdin`, các ngưỡng và trần giảm, làm tròn xuống, giá trị biên, mảng chứa cả đơn hợp lệ và đơn sai, và lỗi định dạng mảng. Một ca kiểm thử dùng số nguyên JSON có hàng nghìn chữ số để xác nhận đơn đó bị loại và đơn sau vẫn được xử lý. Kết quả chạy tự động được lưu ở [test_results.txt](test_results.txt).

| ID mẫu | Giảm tự động | Voucher | Phí giao hàng | Tổng (VND) |
| --- | ---: | ---: | ---: | ---: |
| S1 | 0 | 0 | 30.000 | 30.000 |
| S2 | 0 | 0 | 30.000 | 30.001 |
| S3 | 0 | 0 | 30.000 | 629.999 |
