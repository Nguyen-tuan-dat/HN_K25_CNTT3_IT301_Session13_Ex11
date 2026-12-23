# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

Quy ước: `logins` là một iterable/list gồm các cặp `(account, device)`; trong bài này mỗi mã là chuỗi. Trước khi so sánh, cả hai mã đều được chuẩn hóa bằng `strip().upper()`.

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `shared_devices(logins, limit)` | `logins`: danh sách/iterable các tuple `(str, str)`; `limit`: `int` | `dict[str, list[str]]`. Chỉ giữ thiết bị có ít nhất `limit` tài khoản khác nhau; thứ tự thiết bị và tài khoản là thứ tự xuất hiện lần đầu. | Đăng nhập lặp trên cùng thiết bị không tăng số lượng; mã chữ thường/khoảng trắng được chuẩn hóa; tài khoản trên thiết bị khác vẫn được tính riêng; `logins=[]` trả `{}`; `limit < 2` ném `ValueError("Ngưỡng phải từ 2 trở lên")`. |
| `suspicious_accounts(logins, limit)` | Giống `shared_devices` | `list[str]` gồm tài khoản thuộc các thiết bị đáng ngờ, không trùng; thứ tự theo dict và list của `shared_devices`. | Một tài khoản nằm trên nhiều thiết bị đáng ngờ chỉ xuất hiện một lần; nhật ký rỗng trả `[]`; `limit < 2` truyền ra cùng `ValueError`. |
| `alert_lines(logins, limit)` | Giống `shared_devices` | `list[str]`, mỗi thiết bị đáng ngờ một dòng theo mẫu `Thiết bị DEV-A1: 3 tài khoản (KH001, KH003, KH004)`. | Không có thiết bị đáng ngờ trả `["Không có thiết bị đáng ngờ"]`; nhật ký rỗng cũng trả đúng dòng này; `limit < 2` truyền ra cùng `ValueError`. |

## 2. Chạy tay `shared_devices(logins, 3)`

Nhật ký đầu vào theo thứ tự:

1. `("KH001", "dev-a1")`
2. `("KH002", "DEV-B7")`
3. `("KH003", "DEV-A1")`
4. `("KH001", "DEV-A1")`
5. `("KH004", "DEV-A1 ")`
6. `("KH005", "DEV-C3")`
7. `("KH002", "DEV-C3")`
8. `("kh006", "DEV-B7")`
9. `("KH005", "DEV-B7")`

Trong bảng, `seen_pairs` là set các tuple `(tài khoản, thiết bị)` đã chuẩn hóa; `accounts_of` là dict thiết bị → danh sách tài khoản khác nhau.

| Lượt | Cặp đã gặp sau khi chuẩn hóa | `seen_pairs` | `accounts_of` |
|---:|---|---|---|
| 1 | `(KH001, DEV-A1)` | `{(KH001, DEV-A1)}` | `DEV-A1: [KH001]` |
| 2 | `(KH002, DEV-B7)` | `{(KH001, DEV-A1), (KH002, DEV-B7)}` | `DEV-A1: [KH001]`; `DEV-B7: [KH002]` |
| 3 | `(KH003, DEV-A1)` | Thêm `(KH003, DEV-A1)` | `DEV-A1: [KH001, KH003]`; `DEV-B7: [KH002]` |
| 4 | `(KH001, DEV-A1)` | Không đổi vì cặp đã có | Không đổi; KH001 không bị đếm lần hai |
| 5 | `(KH004, DEV-A1)` | Thêm `(KH004, DEV-A1)` | `DEV-A1: [KH001, KH003, KH004]`; `DEV-B7: [KH002]` |
| 6 | `(KH005, DEV-C3)` | Thêm `(KH005, DEV-C3)` | Thêm `DEV-C3: [KH005]` |
| 7 | `(KH002, DEV-C3)` | Thêm `(KH002, DEV-C3)` | `DEV-C3: [KH005, KH002]` |
| 8 | `(KH006, DEV-B7)` | Thêm `(KH006, DEV-B7)` | `DEV-B7: [KH002, KH006]` |
| 9 | `(KH005, DEV-B7)` | Thêm `(KH005, DEV-B7)` | `DEV-B7: [KH002, KH006, KH005]` |

Sau khi duyệt hết nhật ký, lọc các thiết bị có ít nhất 3 tài khoản:

```python
{
    "DEV-A1": ["KH001", "KH003", "KH004"],
    "DEV-B7": ["KH002", "KH006", "KH005"]
}
```

`DEV-C3` chỉ có 2 tài khoản nên bị loại. Thứ tự thiết bị vẫn là `DEV-A1` rồi `DEV-B7`, đúng thứ tự xuất hiện lần đầu trong nhật ký.

## 3. Khóa tuple và kiểm tra đăng nhập lại

Dùng set `seen_pairs` để lưu khóa `(account, device)` đã chuẩn hóa. Trước khi thêm tài khoản vào danh sách của thiết bị, kiểm tra:

```python
pair = (account, device)
if pair not in seen_pairs:
    seen_pairs.add(pair)
    accounts_of.setdefault(device, []).append(account)
```

Tuple được chọn vì tuple là kiểu dữ liệu **hashable** khi các phần tử bên trong cũng hashable (ở đây là chuỗi), nên có thể làm phần tử của set hoặc khóa của dict. List có thể thay đổi và không hashable, vì vậy không thể đưa list vào set hoặc dùng làm khóa dict. Tuple cũng thể hiện đúng ý nghĩa: một cặp mã tài khoản–mã thiết bị.

Set tra cứu trung bình O(1), nên việc kiểm tra một cặp đã xuất hiện hay chưa không phải quét toàn bộ danh sách tài khoản.

## 4. So sánh list và set các cặp

Giả sử một thiết bị có `m` tài khoản khác nhau:

- `account in accounts_of[device]`: danh sách phải so sánh lần lượt; trung bình và trường hợp xấu có thể tốn O(m) cho một lần kiểm tra. Nếu xử lý m tài khoản khác nhau theo cách này, tổng chi phí có thể là O(m²).
- `pair in seen_pairs`: set tra cứu trung bình O(1) cho một cặp. Xử lý m cặp thường tốn O(m) tổng cộng; trường hợp va chạm hash cực đoan có thể xấu hơn, nhưng độ phức tạp trung bình là O(1) mỗi lần tra cứu.

Vì dữ liệu có thể lên đến 400.000 lượt, set các tuple phù hợp hơn list membership.

## 5. Vị trí kiểm tra `limit`

Kiểm tra `limit < 2` ngay đầu `shared_devices`, trước khi duyệt nhật ký. Lý do:

1. Dữ liệu đầu vào không hợp lệ phải bị từ chối ngay, kể cả khi nhật ký rỗng.
2. Tránh tốn thời gian và bộ nhớ xử lý một nhật ký lớn rồi mới báo lỗi.
3. Đảm bảo mọi lời gọi đều tuân thủ cùng một quy tắc nghiệp vụ.

Hai hàm còn lại gọi `shared_devices`, nên lỗi ngưỡng được truyền ra nhất quán, không cần lặp lại logic kiểm tra.

## 6. Bộ dữ liệu thử

Các kết quả mong đợi dưới đây được tính theo quy tắc chuẩn hóa và loại cặp trùng. Cột “Kết quả chạy thật” ghi kết quả khi chạy các hàm đã triển khai; có thể đối chiếu tự động bằng `pytest -q` với 6 test được cung cấp.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Nhật ký mẫu, `limit=3` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` | Trùng kết quả mong đợi |
| `[("KH1","D"), ("KH1","D"), ("KH1","d "), ("KH2","D")]`, `limit=3` | `{}` vì chỉ có 2 tài khoản khác nhau trên D | `{}` |
| Nhật ký mẫu, `suspicious_accounts(..., 2)` | `["KH001", "KH003", "KH004", "KH002", "KH006", "KH005"]`; không lặp KH002/KH005 dù chúng nằm trên nhiều thiết bị | Trùng kết quả mong đợi |
| `logins=[]`, `limit=2` | `shared_devices -> {}`, `suspicious_accounts -> []`, `alert_lines -> ["Không có thiết bị đáng ngờ"]` | Trùng kết quả mong đợi |
| Nhật ký bất kỳ, `limit=1`, `0` hoặc `-3` | Mỗi lời gọi ném `ValueError: Ngưỡng phải từ 2 trở lên` | Trùng kết quả mong đợi |
| 400.000 lượt đăng nhập tạo từ 200.000 cặp rồi lặp lại, 50.000 thiết bị, `limit=4` | Có 50.000 thiết bị; `DEV00007` có `["KH000007", "KH050007", "KH100007", "KH150007"]`; hoàn thành trong giới hạn 3 giây của test | Được kiểm tra bởi `test_du_lieu_lon`; chạy `pytest -q` để xác nhận trên máy thực tế |

## 7. Độ phức tạp

Ký hiệu:

- `n`: tổng số lượt đăng nhập.
- `p`: số cặp tài khoản–thiết bị khác nhau sau chuẩn hóa (`p <= n`).
- `d`: số thiết bị khác nhau.
- `a`: tổng số phần tử tài khoản trong các danh sách thiết bị sau khi loại cặp trùng (`a = p`).

| Hàm | Thời gian trung bình | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `shared_devices` | O(n + p), tương đương O(n) trung bình | O(p + d), tương đương O(n) | Duyệt n lượt; mỗi lần tra cứu/thêm tuple vào set trung bình O(1); dict và các list lưu tối đa p cặp khác nhau. Lọc dict kết quả cũng duyệt tối đa d thiết bị. |
| `suspicious_accounts` | O(n + p), tương đương O(n) trung bình | O(p + d) | Gọi `shared_devices` O(n), sau đó duyệt các tài khoản đáng ngờ và dùng set để loại trùng trung bình O(1) mỗi tài khoản. |
| `alert_lines` | O(n + p), tương đương O(n) trung bình | O(p + d) | Gọi `shared_devices`, sau đó duyệt các thiết bị/tài khoản đáng ngờ để ghép chuỗi. |

Các mức O(1) của set/dict là độ phức tạp **trung bình**. Trong trường hợp hash collision bất thường, thao tác hash có thể chậm hơn. Thứ tự ổn định được giữ nhờ dict và list giữ thứ tự chèn trong Python hiện đại; set chỉ dùng để kiểm tra trùng, không dùng để tạo thứ tự đầu ra.
