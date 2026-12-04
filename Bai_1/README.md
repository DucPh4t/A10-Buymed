# Bài 1 · Đối soát doanh thu đơn hàng

## Chạy lại kết quả

Mở terminal tại thư mục đã giải nén. Chương trình dùng thư viện chuẩn của Python 3.

```sh
python3 reconcile_orders.py
python3 -B -m unittest -v test_reconcile_orders
```

Lệnh đầu đọc `orders.csv` và tạo `clean.csv`, `excluded.csv` và `summary.json` trong thư mục hiện tại. Có thể chỉ định đường dẫn và thư mục kết quả bằng lệnh sau.

```sh
python3 reconcile_orders.py orders.csv --output-dir results
```

Kết quả chạy trên dữ liệu đề bài:

```text
20 valid orders, 30 excluded rows, 11,010,000 VND revenue
```

Ba kiểm thử tự động chạy thành công. Bộ kiểm thử dùng dữ liệu đề bài và các mẫu nhỏ để kiểm tra mã trùng, thứ tự lý do loại, số dòng nguồn, đơn 0 đồng, quy đổi USD và lỗi định dạng số tiền ngoài dữ liệu mẫu. Kết quả được lưu ở [test_results.txt](test_results.txt).

## Báo cáo đã sửa

| Chỉ tiêu | Kết quả |
| --- | ---: |
| Dòng nguồn, chưa tính header | 50 |
| Đơn hợp lệ | 20 |
| Dòng bị loại | 30 |
| Tổng doanh thu hợp lệ | **11.010.000 VND** |
| Khách hàng có doanh thu cao nhất | **C07 · 2.140.000 VND** |

Con số 50 trong báo cáo nháp là số dòng nguồn. Tổng 23.420.160 được tính bằng cách cộng trực tiếp cột `amount`, gồm cả dòng trùng, đơn chưa hoàn tất hoặc đã hủy hay hoàn trả, số tiền âm và các đơn vị tiền khác nhau. Giá trị USD cũng chưa được quy đổi. Quy trình sửa chỉ cộng các dòng hợp lệ, quy đổi USD theo tỷ giá đề bài và giữ đơn hợp lệ có số tiền 0.

| Lý do loại | Số dòng |
| --- | ---: |
| `DUPLICATE` | 5 |
| `STATUS` | 22 |
| `MISSING_AMOUNT` | 1 |
| `NEGATIVE_AMOUNT` | 1 |
| `CURRENCY` | 1 |

**Lợi nhuận.** Dữ liệu cung cấp doanh thu theo khách hàng. Để tính lợi nhuận theo đơn rồi tổng hợp theo khách hàng, cần giá vốn, chi phí giao hàng doanh nghiệp chịu, phí thanh toán, khoản giảm giá và các khoản hoàn tiền hoặc chi phí liên quan.

**Ngân sách ưu đãi.** Doanh thu cao nhất chưa đủ cơ sở để cấp toàn bộ ngân sách cho C07. Cần mục tiêu và giới hạn ngân sách, biên lợi nhuận và chi phí ưu đãi theo nhóm khách hàng, cùng ước lượng mức mua hàng tăng thêm nhờ ưu đãi. Có thể dùng nhóm đối chứng để đo phần lợi nhuận tăng thêm sau khi trừ chi phí ưu đãi.

## Đối chiếu kết quả

1. Đếm số dòng dữ liệu trong hai CSV đầu ra. 20 dòng hợp lệ cộng 30 dòng bị loại bằng 50 dòng nguồn. Mỗi dòng bị loại có một lý do.
2. Kiểm tra các dòng dễ nhầm. `O012` ở dòng 35 có lý do `MISSING_AMOUNT` và bản sao ở dòng 40 có lý do `DUPLICATE`. `O030` ở dòng 37 có doanh thu 0 VND và bản sao ở dòng 50 bị loại.
3. Đối chiếu theo tiền tệ gốc. 19 đơn VND hợp lệ có tổng 10.260.000 VND và một đơn USD có giá trị 30 USD. Tính `10.260.000 + 30 × 25.000 = 11.010.000 VND`.
4. Cộng cột `revenue_vnd` trong `clean.csv` và cộng các giá trị trong `revenue_by_customer`. Hai phép cộng đều phải bằng `revenue_vnd` trong `summary.json`. Kiểm tra giá trị lớn nhất trong `revenue_by_customer` thuộc về C07.

## Giả định về dữ liệu đơn hàng

- CSV giả lập của đề có mỗi đơn trên một dòng vật lý, mã đơn và mã khách hàng đã có sẵn. Chương trình coi ô tiền rỗng hoặc chỉ có khoảng trắng là thiếu. Khi gặp một giá trị tiền sai định dạng ở dòng đang xét số tiền, chương trình báo vị trí và dừng trước khi ghi kết quả vì đề chỉ định năm mã loại và không có mã cho trường hợp sai định dạng này.
