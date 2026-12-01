# Day 16 · Đề C · Chọn mẫu đa dạng trong ngân sách gán nhãn


## Vấn đề và nghiên cứu

Với ngân sách chọn 20 ảnh, phương pháp chọn theo độ đa dạng hình ảnh có phủ được nhiều bối cảnh hơn lấy mẫu ngẫu nhiên không? Giả thuyết là chọn các ảnh cách xa nhau trong không gian embedding sẽ tăng độ phủ bối cảnh. Bài thử cũng ghi nhận số ca khó và số cặp gần trùng được xác nhận bằng mắt.

Phương pháp đề xuất lấy ý tưởng từ cách chọn tập đại diện của Sener và Savarese. Sau khi chọn ảnh khởi đầu, mỗi lượt lấy ảnh có khoảng cách cosine tới ảnh đã chọn gần nhất lớn nhất. Embedding lấy từ MobileNetV3 Small với trọng số `IMAGENET1K_V1`.

- [Sener & Savarese, Active Learning for Convolutional Neural Networks: A Core-Set Approach](https://openreview.net/forum?id=H1aIuk-RW)
- [Torchvision MobileNetV3 Small](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html)

## Dữ liệu và quyền sử dụng

Kho ứng viên gồm 200 ảnh riêng lẻ lấy từ bộ ảnh hackathon, thuộc sáu nguồn Roboflow. Hai phương pháp dùng cùng các dòng có `role=pool` và `rights_status=allowed` trong [data_manifest.csv](data_manifest.csv). Đơn vị lấy mẫu là ảnh. Tiền tố `DS01`–`DS06` dùng để truy nguồn dataset.

| Nguồn | Số ảnh |
| --- | ---: |
| DS01 · dashcam_Vietnam | 55 |
| DS02 · Vietnam-Traffic-Sign | 32 |
| DS03 · Vietnam Traffic Light | 28 |
| DS04 · Xe ba gac | 15 |
| DS05 · Vietnam Traffic Vehicle Detection | 47 |
| DS06 · NhanDienNguoi | 23 |
| **Tổng** | **200** |

Các trang dataset công bố CC BY 4.0. Manifest ghi URL nguồn và thông tin rà quyền. Trạng thái chia sẻ được ghi riêng trong `share_allowed`. Thử nghiệm sử dụng ảnh và trọng số MobileNetV3 có sẵn của Torchvision.

## Cài đặt và chạy lại

Chạy từ thư mục gốc của repo trên Windows với PowerShell và Python 3.12. Ảnh nằm trong `data/images/` và tên tệp bỏ đuôi khớp với `sample_id`. Nếu môi trường chưa có các thư viện cần thiết, cài bản CPU:

```powershell
py -3.12 -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
py -3.12 -m pip install Pillow
```

1. Baseline lọc manifest, sắp xếp theo `sample_id`, rồi chọn 20 ảnh với seed 42.

   ```powershell
   $pool = Import-Csv .\data_manifest.csv |
       Where-Object { $_.role -eq 'pool' -and $_.rights_status -eq 'allowed' } |
       Sort-Object sample_id
   $pool | Get-Random -Count 20 -SetSeed 42 |
       Select-Object -ExpandProperty sample_id |
       Set-Content .\data\baseline_ids.txt -Encoding UTF8
   ```

2. Proposed trích embedding trên CPU và dùng seed 42 để chọn ảnh khởi đầu. Lần chạy đầu tải trọng số. Danh sách được lưu vào `data/proposed_ids.txt`.

   ```powershell
   py -3.12 .\scripts\select_proposed.py
   ```

3. Để chuẩn bị phần kiểm gần trùng, script sắp xếp ID, tạo 190 cặp không thứ tự mỗi phương pháp và chọn 20 cặp không lặp bằng seed 42. Trang HTML hiển thị hai ảnh cạnh nhau để chấm bằng mắt.

   ```powershell
   py -3.12 .\scripts\prepare_pair_review.py
   Invoke-Item .\data\pair_review.html
   ```

## Đối chứng và kết quả

Hai tập có một ảnh chung là `DS01_00586`. Tổng cộng 39 ảnh riêng biệt được review bằng mắt. Ảnh chung dùng cùng kết quả review ở cả hai tập.

| Chỉ số | Baseline | Proposed |
| --- | ---: | ---: |
| Số ảnh được chọn | 20 | 20 |
| Nhóm bối cảnh xác định được | 4 | 6 |
| Tổ hợp `scene_id` đủ cả bốn thành phần | 7 | 9 |
| Ảnh được đánh dấu là ca khó | 0/20 (0%) | 4/20 (20%) |
| Cặp gần trùng trong số cặp đã kiểm | 0/20 | 0/20 |

Mã `scene_id` ghi bối cảnh, ánh sáng, tình trạng mặt đường và sự hiện diện của người. Số nhóm bối cảnh đếm các giá trị xác định được ở thành phần đầu. Số tổ hợp đầy đủ chỉ tính mã có đủ bốn thành phần xác định được.

Trong lần chạy này, proposed phủ thêm vỉa hè và quảng trường. Bốn ảnh được đánh dấu là ca khó đều thuộc proposed, gồm `DS03_02103`, `DS05_00101`, `DS05_00312` và `DS06_01202`. Ảnh được xem là ca khó nếu có ít nhất một trong ba điều kiện: ảnh cận cảnh không thấy mặt đường hoặc bối cảnh xung quanh, ảnh đen trắng khiến khó phân biệt ngày và đêm, hoặc ánh sáng phản chiếu khiến khó phân biệt mặt đường khô và ướt.
Bằng chứng nằm trong [danh sách ảnh đã chọn](evidence/selected.csv) và [danh sách cặp đã kiểm](evidence/pairs.csv).

## Phân tích lỗi và bước tiếp theo

Ba ảnh của proposed thiếu ít nhất một thành phần trong mã cảnh. Ví dụ, `DS05_00312` vẫn được tính vào nhóm vỉa hè. Ảnh camera đen trắng có các mảng tối khó phân biệt với vệt ướt, nên tình trạng mặt đường được ghi là `unknown`.

Số cặp đã kiểm là 20/190 mỗi bên. Kết quả gần trùng chỉ mô tả các cặp đã xem. Có thể kiểm thêm cặp và lặp đối chứng với nhiều seed để xem chênh lệch độ phủ có ổn định không.

## Demo và đóng góp

Bùi Thị Thường chuẩn bị kho dữ liệu, chạy hai phương pháp chọn mẫu, review bối cảnh và ca khó, rồi đối chiếu các cặp ảnh. Khi demo, có thể chạy lại bước chọn proposed và mở trang so cặp ảnh. Trường hợp `DS05_00312` minh họa cách ghi nhận thông tin chưa xác định trong lúc review.
