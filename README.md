# Mochi Garden · Blindbox & VietCoin

Mochi Garden là trò chơi sưu tầm blindbox mô phỏng để học tập và trình diễn. Người chơi mua hộp bằng VCO, mở hộp để gặp một trong 200 figure cùng chủ đề Khu vườn Mochi, lưu vật phẩm vào bộ sưu tập và trao đổi trực tiếp với nhau. Mỗi mẫu có tranh minh họa riêng, độ hiếm cố định và trọng số rơi riêng. Khu quản trị mở đầu ở danh mục sản phẩm, cùng trang sổ chuỗi khối và tài khoản.

## Chạy ứng dụng

Yêu cầu: Python 3.10 trở lên.

1. Mở thư mục dự án trong PowerShell hoặc Terminal.
2. Cài thư viện Flask:

       python -m pip install -r requirements.txt

3. Với lần chạy đầu tiên trên một cơ sở dữ liệu mới, đặt mật khẩu riêng cho tài khoản quản trị `admin` (ít nhất 10 ký tự) trước khi khởi động. Mật khẩu này chỉ được dùng để tạo admin lần đầu, không tự đổi mật khẩu trên dữ liệu đã có:

       $env:MOCHI_ADMIN_PASSWORD = Read-Host "Mật khẩu riêng cho admin"
       python app.py

4. Mở `http://127.0.0.1:5000` và đăng nhập bằng tài khoản người chơi hoặc tạo tài khoản mới.
5. Nếu `MOCHI_ADMIN_PASSWORD` được đặt khi cơ sở dữ liệu tạo lần đầu, tài khoản quản trị `admin` và ví chính nhận quỹ khởi điểm 100 VCO một lần, được ghi vào sổ khối và không tự cộng lại sau khi tiêu. Đăng nhập ở `http://127.0.0.1:5000/admin/login`.

Dừng ứng dụng bằng Ctrl+C trong cửa sổ đang chạy. Mặc định máy chủ chỉ nhận kết nối từ máy này.

## Bản demo trên Vercel

Ứng dụng chạy như Flask Function qua `main.py`. Bản công khai: https://mochi-garden-vinh.vercel.app/. Các biến `MOCHI_ADMIN_PASSWORD` và `SECRET_KEY` được giữ riêng trong cấu hình Vercel, cùng `VIETCOIN_INSTANCE_DIR=/tmp/mochi-garden` và `VIETCOIN_COOKIE_SECURE=1`; không đưa giá trị bí mật vào Git.

Bản demo Vercel dùng SQLite trong thư mục tạm của Function. Dữ liệu tài khoản, sưu tập, trao đổi và số dư có thể bị làm mới khi Function khởi động lại hoặc chạy trên một máy khác. Đây là cấu hình trình diễn; cần chuyển sang cơ sở dữ liệu dùng chung trước khi dùng ổn định cho nhiều người.

## Cách chơi

- Tài khoản mới nhận 5 VCO, đủ mua 5 blindbox đầu tiên.
- Mỗi hộp giá 1 VCO. Chọn **Cửa hàng → Mua một hộp**, sau đó bấm **Mở hộp**. Mỗi lần mở nhận một vật phẩm ngẫu nhiên và hộp được trừ khỏi số hộp chưa mở.
- Bộ 200 mẫu cùng chủ đề có phân bổ mặc định theo độ hiếm: Mầm non 70%, Lá non 20%, Nụ hoa 7%, Hoa nở 2%, Tinh tú 1%. Tỉ lệ được tính từ tổng trọng số của các sản phẩm đang bật và có thể được quản trị viên điều chỉnh.
- Trong **Bộ sưu tập**, đăng vật phẩm lên bảng trao đổi và có thể chọn độ hiếm mình muốn nhận. Khi nhận tin của người khác, chọn một vật phẩm chưa đăng để đổi 1:1. Trao đổi vật phẩm không trừ VCO.
- Mỗi tài khoản có thể tạo tối đa 8 ví, xem số dư, sao chép địa chỉ và gửi VCO cho ví khác. Số lượng được lưu đến 8 chữ số thập phân.
- Trong thẻ ví, **Quản lý stake** khóa một phần VCO khả dụng và cho phép mở khóa lại khi cần. Coin đang stake không thể gửi hoặc dùng mua hộp.
- **Cẩm nang** giải thích từng bước mua hộp, mở hộp, sưu tầm, đổi vật phẩm và giữ tài khoản.

## VCO và chuỗi khối mô phỏng

VCO dùng đơn vị nhỏ nhất tên là satoshi: 1 VCO = 100.000.000 satoshi. Mô hình lấy cảm hứng từ Bitcoin với giới hạn phát hành 21.000.000 VCO và lịch giảm một nửa phần thưởng mỗi 210.000 khối. Người chơi không đào coin; các thao tác cần ghi nhận được tự đóng thành khối để tập trung vào trò chơi sưu tầm.

VCO không kết nối Bitcoin, không có giá thị trường và không đại diện cho tài sản thật. Trình khám phá chuỗi khối được để ngoài menu người chơi; mở từ liên kết nâng cao ở cuối Cẩm nang. Quản trị viên xem cùng sổ JSON trong khu `/admin`.

## Khu quản trị

Mục **Sản phẩm** là trang chính: duyệt đủ 200 figure với ảnh trọn dáng, 24 mẫu mỗi trang; tìm/lọc theo tên, độ hiếm và trạng thái; chỉnh sửa, thêm hoặc ẩn mẫu; đặt trọng số để điều chỉnh tỉ lệ của từng sản phẩm. Mẫu đã được sưu tầm vẫn được giữ trong bộ sưu tập sau khi ẩn. Mục **Sổ chuỗi khối** trình bày các phần JSON có thể mở/thu gọn và kiểm tra hash. Mục **Tài khoản** hiển thị vai trò và số lượng ví/vật phẩm, không hiển thị mật khẩu.

## Dữ liệu và riêng tư

Trên máy cá nhân, tài khoản, sản phẩm và sổ cái được lưu trong `instance/ledger.sqlite3`. Giữ lại tệp này để bảo toàn dữ liệu và sao lưu thư mục `instance` khi đổi máy. Mật khẩu được băm trước khi lưu. QR và ứng dụng dùng tài nguyên đi kèm; giao diện không cần CDN.

Đây là bản mô phỏng học tập đơn máy, không phải dịch vụ tài chính hay hệ thống blockchain công khai. Hãy dùng mật khẩu riêng cho ứng dụng này.
