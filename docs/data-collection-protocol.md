# Quy trình thu dữ liệu để tạo test độc lập theo trái sầu riêng

## Mục tiêu

Tài liệu này chuẩn hóa metadata cần thu ở cấp nguồn tín hiệu để lần thu dữ
liệu tiếp theo có thể tạo train/validation/test độc lập thật sự theo trái sầu
riêng. Đơn vị metadata tối thiểu là một nguồn tín hiệu, được định danh bằng:

```text
source_file + source_column
```

Khi đã có `fruit_id`, tất cả window sinh ra từ các lần gõ của cùng một trái
phải nằm trong cùng một group. Không được để window hoặc source của cùng
`fruit_id` xuất hiện đồng thời ở train và validation/test.

## Hạn chế của dữ liệu hiện tại

Dữ liệu hiện tại chưa có `fruit_id`, giống sầu riêng, phiên thu, thiết bị,
người gõ hoặc điều kiện thu ở cấp trái. Vì vậy pipeline v3 hiện chỉ có thể dùng
group tạm:

```text
group_id = source_file + source_column
```

Group tạm này ngăn leakage giữa các window từ cùng một cột tín hiệu, nhưng chưa
chứng minh được khả năng khái quát sang trái sầu riêng mới. Kết quả hiện tại
vẫn phải được mô tả là group-level cross-validation trên dữ liệu đang có, không
phải independent fruit-level test.

Khi metadata mới có `fruit_id`, script `src/features/extract_features_v3_all_columns.py`
có thể nhận CSV metadata ngoài bằng:

```bash
python src/features/extract_features_v3_all_columns.py --source-metadata data/processed/source_metadata_template.csv
```

Nếu `fruit_id` có giá trị, script dùng `fruit_id` làm `group_id`. Nếu thiếu
`fruit_id`, script tự fallback về `source_file + source_column`. Mặc định
script chỉ dùng metadata ngoài để chọn `group_id` nhằm giữ schema feature 69 cột
như các script v4 hiện tại đang kỳ vọng. Nếu cần ghi kèm toàn bộ metadata thu
mẫu vào feature CSV, chạy thêm:

```bash
python src/features/extract_features_v3_all_columns.py --source-metadata data/processed/source_metadata_template.csv --include-source-metadata-columns
```

Khi đó output có thêm `group_id_basis` để biết group được tạo từ `fruit_id` hay
từ fallback `source_file + source_column`.

## File metadata nguồn

Template hiện nằm tại:

```text
data/processed/source_metadata_template.csv
```

Mỗi dòng tương ứng với một source tín hiệu. Với dữ liệu CSV hiện tại, source là
một cột trong file CSV. Không tự bịa `fruit_id` cho dữ liệu cũ; để trống cho
đến khi có thông tin thật từ quá trình thu mẫu.

## Schema metadata

| Cột | Bắt buộc khi thu mới | Mô tả |
|---|---|---|
| `source_file` | Có | Đường dẫn tương đối tới file CSV nguồn, ví dụ `data/raw/ripe/ripe.csv`. |
| `source_column` | Có | Chỉ số cột tín hiệu trong CSV, bắt đầu từ `0`. |
| `group_id` | Tự sinh/tạm | Với dữ liệu cũ là `source_file::col_NNN`; khi có `fruit_id`, pipeline sẽ dùng `fruit_id`. |
| `raw_label` | Có | Nhãn thô đang có trong CSV: `U`, `R`, hoặc `M`. |
| `label` | Có | Nhãn số theo quy ước hiện tại: `0 = Xanh`, `1 = Chin`, `2 = Vua`. |
| `label_name` | Có | Tên nhãn dễ đọc: `Xanh`, `Chin`, `Vua`. |
| `fruit_id` | Có | ID ổn định của từng trái sầu riêng. Mọi lần gõ cùng trái phải dùng cùng `fruit_id`. |
| `durian_variety` | Có | Giống sầu riêng, ví dụ Ri6, Monthong, Musang King, hoặc giống địa phương nếu biết. |
| `label_status` | Có | Trạng thái nhãn và độ tin cậy, ví dụ `confirmed`, `estimated`, `recheck_needed`. |
| `collection_date` | Có | Ngày thu theo ISO `YYYY-MM-DD`. |
| `device` | Có | Thiết bị thu âm/cảm biến, gain, sample rate, micro/contact sensor nếu có. |
| `tap_position` | Có | Vị trí gõ trên trái, cần dùng bộ giá trị nhất quán giữa các lần thu. |
| `tap_count` | Có | Số lần gõ hoặc số thứ tự lần gõ tương ứng với source này. |
| `tapper` | Có | Người gõ hoặc mã người gõ. |
| `collection_conditions` | Có | Điều kiện thu: môi trường, tiếng ồn, nhiệt độ/ẩm nếu có, khoảng cách cảm biến, bề mặt đặt trái. |
| `collection_session_id` | Khuyến nghị | ID phiên thu để tách theo ngày/địa điểm/thiết bị khi cần kiểm tra session leakage. |
| `notes` | Khuyến nghị | Ghi chú bất thường: clipping, tiếng ồn, va chạm, đổi thiết bị, nhãn chưa chắc chắn. |

## Quy tắc đặt `fruit_id`

- `fruit_id` phải đại diện cho một trái thật, không phải một file, một cột, hay
  một window.
- Nhiều source từ cùng trái, ví dụ nhiều vị trí gõ hoặc nhiều lần gõ, phải dùng
  cùng `fruit_id`.
- `fruit_id` không được tái sử dụng cho trái khác, kể cả khác ngày thu.
- Nếu một `fruit_id` có nhiều nhãn khác nhau, phải kiểm tra lại metadata trước
  khi đưa vào training.
- Nếu chưa biết chắc trái nào là trái nào, để trống `fruit_id` và đánh dấu
  `label_status = recheck_needed`; không suy đoán để lấp chỗ trống.

## Quy tắc chia train/validation/test

1. Chốt danh sách `fruit_id` trước khi tuning model.
2. Tách test độc lập theo `fruit_id`; không dùng test set trong chọn feature,
   chọn normalization, chọn threshold clipping, tuning hyperparameter hoặc chọn
   model.
3. Tách validation theo `fruit_id` từ phần train, hoặc dùng group-level CV trên
   các `fruit_id` còn lại.
4. Kiểm tra bắt buộc: không có `fruit_id` hoặc `group_id` nào xuất hiện ở nhiều
   split.
5. Báo cáo phân bố split theo nhãn, giống, thiết bị, người gõ và điều kiện thu
   để tránh test set bị lệch quá mạnh so với train.

## Checklist trước khi dùng dữ liệu mới

- [ ] Mỗi source mới có một dòng metadata.
- [ ] `fruit_id` không trống với dữ liệu mới dùng cho kết luận độc lập.
- [ ] `fruit_id` không bị trùng giữa các trái khác nhau.
- [ ] Một `fruit_id` chỉ có một nhãn cuối cùng.
- [ ] `collection_date`, `device`, `tap_position`, `tap_count`, `tapper` và
  `collection_conditions` được ghi đủ.
- [ ] Split train/validation/test được lưu ra file và đã kiểm tra không overlap
  group.
- [ ] Báo cáo kết quả nêu rõ split theo `fruit_id`, không chỉ theo window hoặc
  theo `source_file + source_column`.
