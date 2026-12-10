# 🌱 Mochi Garden · Blindbox & sưu tầm figure

<p align="center">
  <strong>Mở một chiếc hộp · Gặp một người bạn · Góp nhặt niềm vui</strong><br>
  Trò chơi blindbox mô phỏng với 200 figure trong Khu vườn Mochi.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Flask-3.1%2B-000000?logo=flask&logoColor=white" alt="Flask 3.1+">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Figures-200-F28BA8" alt="200 figures">
  <a href="https://mochi-garden-vinh.vercel.app/"><img src="https://img.shields.io/badge/Live-Vercel-000000?logo=vercel&logoColor=white" alt="Mochi Garden on Vercel"></a>
</p>

<p align="center">
  <img src="static/products/garden-001.svg" alt="Momo mèo bông trong bộ áo len dâu" width="240">
</p>

## 📖 Giới thiệu

Mochi Garden là đồ án mô phỏng cửa hàng blindbox và bộ sưu tập figure. Người chơi tạo tài khoản, dùng VCO mua hộp, mở hộp để nhận một trong 200 nhân vật, lưu figure vào bộ sưu tập và trao đổi với người chơi khác. Khu quản trị tập trung vào danh mục sản phẩm, sau đó là tài khoản và sổ chuỗi khối.

Dự án phù hợp để tìm hiểu Flask, SQLite, xác thực người dùng, giao dịch mẫu, phân bổ vật phẩm theo trọng số và cách trình bày một sổ cái dạng khối.

> Đây là sản phẩm học tập. VCO chỉ là đơn vị mô phỏng trong trò chơi, không phải Bitcoin, không có giá thị trường và không đại diện cho tài sản thật. Bản demo Vercel hiện lưu SQLite trong vùng tạm; dữ liệu người chơi có thể bị đặt lại hoặc không đồng bộ giữa các phiên chạy.

## 🧭 Mục lục

- [Tính năng](#-tính-năng)
- [Luồng chơi](#-luồng-chơi)
- [Độ hiếm và tỉ lệ](#-độ-hiếm-và-tỉ-lệ)
- [VCO và sổ cái](#-vco-và-sổ-cái)
- [Công nghệ](#-công-nghệ)
- [Cấu trúc thư mục](#-cấu-trúc-thư-mục)
- [Cài đặt và chạy](#-cài-đặt-và-chạy)
- [Khu quản trị](#-khu-quản-trị)
- [Bản demo Vercel](#-bản-demo-vercel)
- [Cấu hình và an toàn](#-cấu-hình-và-an-toàn)
- [Giới hạn hiện tại](#-giới-hạn-hiện-tại)
- [Tác giả](#-tác-giả)

## ✨ Tính năng

| Khu vực | Chức năng |
| --- | --- |
| Tài khoản | Đăng ký, đăng nhập, đăng xuất; mỗi người có bộ sưu tập và ví riêng |
| Cửa hàng | Xem, tìm và lọc 200 sản phẩm; danh sách chia trang; mỗi hộp giá 1 VCO |
| Blindbox | Mua hộp, xem số hộp đang có và mở để nhận figure ngẫu nhiên |
| Bộ sưu tập | Xem figure theo độ hiếm và lưu lại lịch sử những gì đã nhận |
| Trao đổi | Đăng vật phẩm, chọn độ hiếm mong muốn, hủy tin và trao đổi figure 1:1 |
| Ví | Tạo tối đa 8 ví, chuyển VCO, xem lịch sử, stake và mở khóa VCO |
| Sổ chuỗi khối | Xem khối, giao dịch và trạng thái xác thực; trang khám phá không nằm trong menu chính |
| Quản trị sản phẩm | Tìm/lọc danh mục, thêm, sửa, đổi độ hiếm, điều chỉnh trọng số rơi và ẩn sản phẩm |
| Quản trị tài khoản | Xem vai trò, số ví và số vật phẩm của từng tài khoản |
| Quản trị sổ cái | Xem JSON theo từng khối và chạy kiểm tra tính hợp lệ |

Mỗi tài khoản mới nhận **5 VCO**. Số dư admin nhận **100 VCO một lần** khi được tạo lần đầu.

## 🎁 Luồng chơi

1. Mở Mochi Garden và đăng ký tên đăng nhập cùng mật khẩu.
2. Tài khoản mới nhận 5 VCO vào ví chính.
3. Vào **Cửa hàng**, mua một hộp với giá 1 VCO.
4. Chọn **Mở hộp** để gặp figure ngẫu nhiên.
5. Xem nhân vật đã nhận trong **Bộ sưu tập**.
6. Nếu muốn đổi, chọn figure để đăng lên **Trao đổi**; người khác gửi figure của họ để hoàn tất giao dịch 1:1.

Giao dịch chuyển VCO, mua hộp và mở hộp được ghi thành hoạt động trong sổ cái mô phỏng. Trao đổi figure không trừ VCO.

## 🌼 Độ hiếm và tỉ lệ

Bộ mẫu mặc định gồm 20 nhân vật, mỗi nhân vật có 10 trang phục. Mỗi sản phẩm có ảnh SVG riêng.

| Độ hiếm | Số mẫu mặc định | Tỉ lệ ban đầu |
| --- | ---: | ---: |
| Mầm non | 140 | 70% |
| Lá non | 40 | 20% |
| Nụ hoa | 14 | 7% |
| Hoa nở | 4 | 2% |
| Tinh tú | 2 | 1% |

Các tỉ lệ được tính từ trọng số của những sản phẩm đang bật. Admin có thể đổi độ hiếm hoặc trọng số riêng cho từng mẫu; vì vậy tỉ lệ thực tế sẽ được tính lại theo danh mục hiện hành.

## 🪙 VCO và sổ cái

Mô hình VCO lấy cảm hứng từ cách Bitcoin chia đơn vị và giới hạn nguồn cung:

- 1 VCO = 100.000.000 satoshi.
- Nguồn cung mô phỏng tối đa 21.000.000 VCO.
- Phần thưởng khối mô phỏng giảm một nửa sau mỗi 210.000 khối.
- Người chơi không đào coin; các hành động trong trò chơi tự tạo giao dịch mẫu để ghi vào chuỗi.

Đây là sổ cái phục vụ học tập trong ứng dụng, không kết nối mạng Bitcoin, không có cơ chế đồng thuận công khai và không thể chuyển VCO ra ngoài.

## 🧰 Công nghệ

- **Python 3.10+** và **Flask 3.1+** – máy chủ và API.
- **SQLite** – tài khoản, danh mục, bộ sưu tập và dữ liệu sổ cái khi chạy cục bộ.
- **HTML, CSS và JavaScript thuần** – giao diện người chơi và khu quản trị.
- **SVG** – 200 hình figure đi kèm dự án, không cần tải ảnh từ dịch vụ bên ngoài.
- **Google Fonts (Fraunces, Be Vietnam Pro)** – font tiêu đề và nội dung hỗ trợ tiếng Việt; khi không có mạng, trang tự dùng Segoe UI.
- **Vercel Python Functions** – bản demo trực tuyến.

## 🗂️ Cấu trúc thư mục

~~~text
Do-an-tien-giai-thuat-v-CN-Blockchain/
├── app.py                    # API, đăng nhập, ví, blindbox và trao đổi
├── admin.py                  # Khu quản trị riêng
├── blockchain.py             # Khối, giao dịch, VCO và xác thực sổ cái
├── products.py               # 200 sản phẩm và độ hiếm mặc định
├── figure_art.py             # Sinh hình minh họa SVG
├── figure_products.json      # Dữ liệu figure dùng cho công cụ tạo ảnh
├── figure_factory.js         # Công cụ tạo hình figure
├── package_figures.cjs       # Công cụ đóng gói bộ hình
├── main.py                   # Điểm vào Flask cho Vercel
├── requirements.txt          # Thư viện Python
├── templates/                # Trang cửa hàng, admin, đăng nhập và explorer
├── static/
│   ├── app.js                # Tương tác phía người chơi
│   ├── admin.js              # Tương tác khu quản trị
│   ├── styles.css            # Giao diện người chơi (nền)
│   ├── polish.css            # Lớp giao diện mới: font, thẻ theo độ hiếm, hiệu ứng, chế độ tối
│   ├── admin-polish.css      # Lớp giao diện mới cho khu quản trị
│   ├── favicon.svg           # Biểu tượng tab
│   └── products/             # 200 SVG và ảnh figure
├── instance/                 # SQLite cục bộ (tạo khi chạy, không đưa lên Git)
├── .gitignore
└── .vercelignore
~~~

## 🚀 Cài đặt và chạy

### Yêu cầu

- Python 3.10 trở lên
- Trình duyệt hiện đại
- Không cần cài MySQL; SQLite được tích hợp cùng Python.

### 1. Tải mã nguồn

~~~bash
git clone https://github.com/NguyenVinh68/Do-an-tien-giai-thuat-v-CN-Blockchain.git
cd Do-an-tien-giai-thuat-v-CN-Blockchain
~~~

### 2. Cài thư viện

~~~bash
python -m venv .venv
~~~

Trên Windows PowerShell, kích hoạt môi trường và cài Flask:

~~~powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
~~~

### 3. Đặt mật khẩu admin cho lần chạy đầu

Trên một cơ sở dữ liệu mới, đặt mật khẩu riêng trước khi khởi động. Mật khẩu cần dài từ 10 đến 128 ký tự. Giá trị này chỉ dùng để tạo tài khoản **admin** lần đầu; đổi biến sau đó không tự thay mật khẩu của tài khoản đã có.

~~~powershell
$env:MOCHI_ADMIN_PASSWORD = Read-Host "Mật khẩu riêng cho admin"
~~~

Nếu không đặt biến này trên một cơ sở dữ liệu trống, có thể tạo admin lần đầu qua **/admin/setup**.

### 4. Khởi động website

~~~powershell
python app.py
~~~

Mở [http://127.0.0.1:5000](http://127.0.0.1:5000). Đăng nhập quản trị ở **/admin/login**. Cơ sở dữ liệu cục bộ nằm trong **instance/ledger.sqlite3**; hãy sao lưu tệp này nếu muốn giữ tài khoản, vật phẩm và sổ cái.

Để tạo thêm một tài khoản quản trị từ dòng lệnh, chạy **python app.py --create-admin** và nhập thông tin tại lời nhắc.

## 🔐 Khu quản trị

- Trang đăng nhập: **/admin/login**
- Trang sản phẩm: **/admin/products**
- Sổ chuỗi khối: **/admin/chain**
- Tài khoản: **/admin/accounts**

Danh mục sản phẩm là màn hình chính. Admin có thể xem 24 mẫu mỗi trang, tìm kiếm, lọc theo độ hiếm/trạng thái, sửa tên và mô tả, đổi độ hiếm, chỉnh trọng số mở hộp, bật/tắt mẫu hoặc thêm mẫu mới. Mẫu đã được sưu tầm vẫn còn trong bộ sưu tập của người chơi nếu được ẩn khỏi cửa hàng.

Không có mật khẩu mặc định ghi trong mã nguồn hoặc README. Trên tài khoản Vercel hiện tại, mật khẩu khởi tạo được lưu dưới dạng biến môi trường riêng tư của dự án.

## ☁️ Bản demo Vercel

Mở website tại [mochi-garden-vinh.vercel.app](https://mochi-garden-vinh.vercel.app/). Repo được nối với Vercel; các cập nhật trên nhánh **main** sẽ tạo bản triển khai mới.

Ứng dụng được nhận diện qua Flask entry point **main.py**. Các biến môi trường của dự án gồm:

| Biến | Mục đích |
| --- | --- |
| **MOCHI_ADMIN_PASSWORD** | Mật khẩu bootstrap admin, chỉ dùng khi khởi tạo database mới |
| **SECRET_KEY** | Khóa ký phiên đăng nhập ổn định |
| **VIETCOIN_INSTANCE_DIR** | Thư mục SQLite tạm của bản demo |
| **VIETCOIN_COOKIE_SECURE** | Bật cookie phiên chỉ gửi qua HTTPS |

**Lưu ý về dữ liệu:** Vercel hiện dùng SQLite trong **/tmp/mochi-garden**. Tệp này không phải kho dữ liệu dùng chung, lâu dài. Dữ liệu tài khoản, sưu tập, giao dịch và số dư có thể mất khi Function khởi động lại hoặc không thống nhất giữa các máy chạy. Chỉ dùng bản này để xem và trình diễn; cần chuyển sang database dùng chung trước khi vận hành nhiều người chơi ổn định.

## ⚙️ Cấu hình và an toàn

- Mật khẩu người chơi được băm trước khi lưu; mật khẩu không được trả về trong API quản trị.
- Các thao tác ghi API yêu cầu CSRF token.
- Content-Security-Policy chỉ cho phép thêm **fonts.googleapis.com** (CSS font) và **fonts.gstatic.com** (tệp font) ngoài chính máy chủ.
- Ứng dụng thêm các header hạn chế nhúng trang, nội dung và quyền trình duyệt.
- **.env**, thư mục **instance/** và dữ liệu SQLite được loại khỏi Git.
- Giữ **MOCHI_ADMIN_PASSWORD** và **SECRET_KEY** trong cấu hình riêng của hosting; không ghi giá trị thật vào README, mã nguồn hoặc ảnh chụp công khai.
- Khi dùng SQLite cục bộ, sao lưu database trước khi thay đổi hoặc chuyển máy.

## 🧩 Giới hạn hiện tại

- VCO và chuỗi khối chỉ là mô phỏng học tập, không có giá trị thanh toán.
- Bản Vercel chưa dùng database bền vững; tài khoản demo không được đảm bảo giữ lại.
- Chưa có giới hạn tốc độ cho đăng nhập/đăng ký, khôi phục mật khẩu qua email, xác minh email hoặc tích hợp thanh toán; không dùng mật khẩu trùng với tài khoản khác.
- Hình sản phẩm mặc định là SVG có sẵn; quản trị hiện điều chỉnh thông tin và trọng số chứ chưa tải ảnh mới lên từ trình duyệt.
- Bản chạy cục bộ phù hợp để thử nghiệm trên một máy; sao lưu dữ liệu thủ công.

## 📝 Nhật ký thay đổi

**Bản cập nhật giao diện và sửa lỗi**

- Giao diện: font Fraunces + Be Vietnam Pro, chữ nhỏ dễ đọc hơn và đạt độ tương phản 4.5:1, thẻ sản phẩm/bộ sưu tập/trao đổi theo màu độ hiếm, hiệu ứng mở hộp, header kính mờ, chế độ tối đầy đủ hơn, tôn trọng thiết lập giảm chuyển động.
- Thêm hộp thoại **Gửi VCO** trong thẻ ví và favicon cho mọi trang.
- Không thể dùng món đang đăng trao đổi để nhận tin của người khác (trước đây tạo tin trao đổi "mồ côi").
- Admin: ô "Hiển thị trong cửa hàng" hoạt động lại khi sửa và khi tạo sản phẩm; nút "Ẩn sản phẩm" không còn lọt vào hộp thoại thêm mới; giới hạn độ dài tên bộ sưu tập và mô tả.
- Chống bấm mua/mở hộp nhiều lần; hộp chúc mừng luôn nằm giữa màn hình; `/explorer` chuyển về trang chủ khi chưa đăng nhập; lời chào hiện đúng thứ trong tuần.

## 👤 Tác giả

**Nguyễn Quang Vinh** · [GitHub](https://github.com/NguyenVinh68)

---

<p align="center"><sub>Mochi Garden · Một chiếc hộp. Một người bạn.</sub></p>
