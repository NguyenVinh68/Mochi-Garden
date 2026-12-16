# 🎁 Mochi Garden – Mở hộp và sưu tầm nhân vật

<p align="center">
  <strong>Mở một chiếc hộp · Gặp một người bạn · Trao đổi cùng nhau</strong><br>
  Trò chơi mô phỏng cửa hàng hộp bí ẩn với 200 mẫu nhân vật, ví VCO và sổ giao dịch viết bằng Python.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Flask-3.1-222222?logo=flask&logoColor=white" alt="Flask 3.1">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white" alt="Database SQLite">
  <img src="https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?logo=javascript&logoColor=222" alt="JavaScript Vanilla">
  <img src="https://img.shields.io/badge/Figures-200-E17B9D" alt="Figures 200">
</p>

<p align="center"><a href="https://mochi-garden-vinh.vercel.app"><strong>Xem bản demo ↗</strong></a></p>

## 📖 Giới thiệu

Mochi Garden bắt đầu với một chiếc ví có **5 VCO**. Mỗi hộp giá **1 VCO** và chứa một mẫu nhân vật ngẫu nhiên. Bạn có thể giữ mẫu vừa mở trong bộ sưu tập hoặc đăng tin đổi ngang với người chơi khác.

Trang **Khám phá** cho phép xem lại các giao dịch VCO theo từng khối. Đây cũng là nơi thử kiểm tra chuỗi, xem dữ liệu JSON và tìm hiểu cách ứng dụng lưu số dư.

<p align="center">
  <img src="docs/screenshots/shop.jpg" alt="Cửa hàng hộp bí ẩn của Mochi Garden" width="820">
</p>

> VCO là đơn vị mô phỏng chỉ dùng bên trong trò chơi. VCO không có giá trị thanh toán và không thể rút ra ngoài.

## 🧭 Mục lục

- [Tính năng](#-tính-năng)
- [Luồng mở hộp và trao đổi](#-luồng-mở-hộp-và-trao-đổi)
- [Giao diện](#-giao-diện)
- [Độ hiếm và tỉ lệ mở hộp](#-độ-hiếm-và-tỉ-lệ-mở-hộp)
- [Ví VCO và sổ giao dịch](#-ví-vco-và-sổ-giao-dịch)
- [Công nghệ](#-công-nghệ)
- [Cấu trúc thư mục](#-cấu-trúc-thư-mục)
- [Cài đặt và chạy](#-cài-đặt-và-chạy)
- [Khu quản trị](#-khu-quản-trị)
- [Cấu hình và an toàn](#-cấu-hình-và-an-toàn)
- [API](#-api)
- [Triển khai lên Vercel](#-triển-khai-lên-vercel)
- [Giới hạn hiện tại](#-giới-hạn-hiện-tại)
- [Tác giả](#-tác-giả)

## ✨ Tính năng

| Khu vực | Chức năng |
| --- | --- |
| Tài khoản | Đăng ký, đăng nhập, đăng xuất và chọn ví đang dùng |
| Cửa hàng | Tìm theo tên, lọc theo độ hiếm, xem 20 mẫu mỗi trang và kiểm tra tỉ lệ mở hộp |
| Mở hộp | Chọn ngẫu nhiên theo trọng số, hiển thị hình nhân vật, độ hiếm và mã sưu tầm |
| Bộ sưu tập | Xem từng mẫu và đếm số vật phẩm theo độ hiếm |
| Trao đổi | Đăng tin kèm độ hiếm mong muốn, nhận đề nghị đổi 1:1 hoặc gỡ tin đang mở |
| Ví | Tạo tối đa 8 ví mỗi tài khoản, xem QR địa chỉ, chuyển nội bộ, khóa hoặc mở khóa VCO |
| Khám phá | Xem khối, giao dịch, kết quả kiểm tra chuỗi và tải sổ giao dịch ở `/explorer` |
| Giao diện | Theo dõi hành trình năm chương, chuyển sáng và tối, hỗ trợ giảm chuyển động |
| Quản trị | Chỉnh danh mục, độ hiếm và trọng số, xem tài khoản và kiểm tra sổ giao dịch |

### 🔄 Luồng mở hộp và trao đổi

1. Đăng ký tài khoản và chọn ví ở mục **Ví nhỏ xinh**. Mỗi ví giữ riêng số dư, hộp và vật phẩm.
2. Vào **Cửa hàng** rồi chọn **Mua một hộp**. Sau lần mua đầu tiên, ví mới còn 4 VCO và có một hộp chưa mở.
3. Chọn **Mở hộp** và tìm nhân vật vừa nhận trong **Bộ sưu tập**.
4. Muốn đổi mẫu, chọn **Đăng trao đổi** trên vật phẩm rồi đặt độ hiếm mong muốn.
5. Người chơi khác chọn một vật phẩm phù hợp để hoàn tất giao dịch 1:1. Hai bên trao đổi trực tiếp, không mất VCO.

## 🖼 Giao diện

| Đăng nhập | Khu vườn |
| :---: | :---: |
| <img src="docs/screenshots/login.jpg" alt="Trang đăng nhập" width="400"> | <img src="docs/screenshots/overview.jpg" alt="Trang tổng quan với ví và hộp chưa mở" width="400"> |
| **Bộ sưu tập** | **Chế độ tối** |
| <img src="docs/screenshots/collection.jpg" alt="Bộ sưu tập figure theo độ hiếm" width="400"> | <img src="docs/screenshots/dark.jpg" alt="Cửa hàng ở chế độ tối" width="400"> |
| **Quản trị sản phẩm** | |
| <img src="docs/screenshots/admin.jpg" alt="Khu quản trị danh mục sản phẩm" width="400"> | |

## 🌼 Độ hiếm và tỉ lệ mở hộp

Bộ mặc định có 20 nhân vật, mỗi nhân vật có 10 trang phục, mỗi mẫu có một hình SVG riêng.

| Độ hiếm | Mã | Số mẫu | Tỉ lệ ban đầu |
| --- | --- | ---: | ---: |
| 🌱 Mầm non | `common` | 140 | 70% |
| 🍃 Lá non | `uncommon` | 40 | 20% |
| 🌷 Nụ hoa | `rare` | 14 | 7% |
| 🌸 Hoa nở | `epic` | 4 | 2% |
| ⭐ Tinh tú | `legendary` | 2 | 1% |

Tỉ lệ được tính lại từ **trọng số của các mẫu đang hiển thị**. Khi admin đổi độ hiếm, trọng số hoặc ẩn một mẫu, tỉ lệ trên cửa hàng cập nhật theo. Món người chơi đã sở hữu không bị mất khi mẫu bị ẩn.

## 🪙 Ví VCO và sổ giao dịch

[blockchain.py](blockchain.py) quản lý VCO bằng số nguyên để biểu diễn chính xác đến tám chữ số thập phân.

| Quy tắc | Giá trị |
| --- | --- |
| Đơn vị nhỏ nhất | 1 VCO = 100.000.000 satoshi (8 chữ số thập phân) |
| Nguồn cung tối đa | 21.000.000 VCO |
| Phần thưởng khối | 50 VCO, giảm một nửa sau mỗi 210.000 khối |
| Độ khó đào | Hash khối phải bắt đầu bằng `000` |
| Tiền tặng khi đăng ký | 5 VCO cho ví đầu tiên. Admin nhận 100 VCO một lần |

Khi người chơi mua hộp, chuyển hoặc khóa VCO, máy chủ ghi giao dịch vào sổ. Hàm `validate_chain` kiểm tra mã băm SHA-256, liên kết `previous_hash`, độ khó và thời gian của từng khối. Mở [trình khám phá cục bộ](http://127.0.0.1:5000/explorer) để xem kết quả.

Máy chủ tự xử lý các khối trong ứng dụng. Mô hình này chưa có cơ chế đồng thuận giữa nhiều máy.

## 🧰 Công nghệ

- **Python 3.10+ và Flask 3.1** phục vụ trang người chơi, trang quản trị và API JSON.
- **SQLite** lưu dữ liệu cục bộ. Khi có `DATABASE_URL` phù hợp, [db.py](db.py) kết nối MySQL hoặc TiDB qua PyMySQL.
- **HTML, CSS và JavaScript thuần** dựng giao diện trực tiếp, không cần biên dịch.
- **SVG** cung cấp 200 hình nhân vật trong [static/products](static/products).
- **qrcode.js** tạo mã địa chỉ ví. Xem [giấy phép thư viện](static/vendor/qrcodejs-LICENSE.txt).

## 🗂 Cấu trúc thư mục

~~~text
Mochi-Garden/
├── app.py                  # Ứng dụng Flask, API người chơi, ví, hộp, trao đổi
├── admin.py                # Blueprint khu quản trị
├── blockchain.py           # Khối, giao dịch, satoshi, số dư, xác thực chuỗi
├── products.py             # 200 sản phẩm mặc định và độ hiếm
├── figure_art.py           # Sinh hình SVG cho figure
├── figure_factory.js       # Công cụ tạo hình figure
├── figure_products.json    # Dữ liệu cho công cụ tạo hình
├── package_figures.cjs     # Đóng gói bộ hình
├── main.py                 # Điểm vào cho Vercel
├── db.py                   # Kết nối SQLite / TiDB, dịch SQL, khóa sổ cái dùng chung
├── vercel.json             # Cấu hình vùng chạy hàm Vercel
├── requirements.txt
├── templates/
│   ├── index.html          # Ứng dụng người chơi (một trang, nhiều khu)
│   ├── explorer.html       # Trình khám phá khối
│   ├── admin.html          # Khu quản trị
│   ├── admin_login.html
│   └── admin_setup.html    # Tạo admin đầu tiên
├── static/
│   ├── app.js · admin.js · explorer.js
│   ├── styles.css · garden-extra.css · refresh.css   # Giao diện gốc
│   ├── polish.css          # Giao diện người chơi và explorer
│   ├── story.css · story.js # Hành trình, cảnh mở hộp và cánh hoa
│   ├── admin.css · admin-refresh.css · admin-polish.css
│   ├── favicon.svg
│   ├── vendor/             # qrcode.js
│   └── products/           # 200 hình figure
├── docs/screenshots/       # Ảnh dùng trong README
└── instance/               # SQLite cục bộ (tự tạo, không đưa lên Git)
~~~

## 🚀 Cài đặt và chạy

### Yêu cầu

Python 3.10 trở lên và trình duyệt hiện đại. Với bản chạy cục bộ, để trống `DATABASE_URL` để sử dụng SQLite.

### 1. Tải mã nguồn

~~~bash
git clone https://github.com/NguyenVinh68/Mochi-Garden.git
cd Mochi-Garden
~~~

### 2. Tạo môi trường ảo và cài thư viện

**Windows PowerShell**

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

**macOS hoặc Linux**

~~~bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~

### 3. Mở cửa hàng

Truy cập [http://127.0.0.1:5000](http://127.0.0.1:5000), đăng ký với mật khẩu từ 10 đến 128 ký tự rồi thử mở hộp đầu tiên. Đặt biến môi trường `PORT` trước khi chạy nếu cổng 5000 đã được sử dụng.

Dữ liệu mặc định nằm trong `instance/ledger.sqlite3`. Sao lưu tệp này khi ứng dụng đã đóng nếu muốn giữ tài khoản, bộ sưu tập và sổ giao dịch.

## 🔐 Khu quản trị

Nếu chưa có quản trị viên, mở [thiết lập ban đầu](http://127.0.0.1:5000/admin/setup) trong môi trường riêng. Chọn tên đăng nhập từ 3 đến 24 ký tự và mật khẩu từ 10 đến 128 ký tự. Hoàn tất bước này trước khi cho người khác truy cập.

| Trang | Đường dẫn | Dùng để |
| --- | --- | --- |
| Đăng nhập | `/admin/login` | Vào khu quản trị |
| Thiết lập lần đầu | `/admin/setup` | Tạo admin khi database chưa có |
| Sản phẩm | `/admin/products` | Tìm, lọc, thêm, sửa, đổi độ hiếm, chỉnh trọng số, ẩn/hiện |
| Sổ chuỗi khối | `/admin/chain` | Xem JSON từng khối, kiểm tra tính hợp lệ, tải sổ cái |
| Tài khoản | `/admin/accounts` | Xem vai trò, số ví và số vật phẩm của từng người |

Thẻ đầu trang sản phẩm cho biết tổng số mẫu, số mẫu đang hiển thị, số vật phẩm đã mở và giá hộp. Bên dưới là tỉ lệ rơi hiện tại theo độ hiếm. Không có mật khẩu mặc định trong mã nguồn.

Để tạo thêm quản trị viên, kích hoạt môi trường ảo rồi chạy `python app.py --create-admin` và nhập thông tin theo lời nhắc.

## ⚙ Cấu hình và an toàn

| Biến môi trường | Mục đích |
| --- | --- |
| `MOCHI_ADMIN_PASSWORD` | Khởi tạo quản trị viên khi cài mới. Giữ giá trị này trong môi trường máy chủ |
| `SECRET_KEY` | Khóa ký phiên dùng chung giữa các lần khởi chạy |
| `DATABASE_URL` | Kết nối MySQL hoặc TiDB theo dạng `mysql://USER:PASSWORD@HOST:4000/mochi_garden` |
| `VIETCOIN_COOKIE_SECURE` | Đặt `1` khi chạy qua HTTPS |
| `VIETCOIN_DATABASE` | Đổi đường dẫn tệp SQLite khi chạy cục bộ |

- Ứng dụng băm mật khẩu, kiểm tra CSRF khi ghi dữ liệu và giới hạn thao tác quản trị theo vai trò.
- Máy chủ kiểm tra số dư khả dụng sau khi trừ phần đã khóa. Mỗi vật phẩm chỉ có một tin trao đổi đang mở và người đăng không thể tự nhận tin của mình.
- Giữ tệp SQLite, thư mục `instance/` và khóa bí mật ngoài Git.

## 🔌 API

Mọi API trả JSON. Các yêu cầu ghi (`POST`, `PUT`, `DELETE`) cần header `X-CSRF-Token`, lấy từ `GET /api/session` hoặc thẻ `<meta name="csrf-token">`.

<details>
<summary><b>API người chơi</b></summary>

| Phương thức | Đường dẫn | Mô tả |
| --- | --- | --- |
| GET | `/api/session` | Người dùng hiện tại, ví đang chọn, CSRF token |
| POST | `/api/auth/register` · `/api/auth/login` · `/api/auth/logout` | Tài khoản |
| GET | `/api/dashboard` | Số dư, hộp, ví, hoạt động gần đây |
| GET | `/api/shop` | Danh mục và tỉ lệ rơi |
| POST | `/api/boxes/buy` · `/api/boxes/open` | Mua / mở hộp |
| GET | `/api/collection` | Bộ sưu tập |
| POST | `/api/wallets` | Tạo ví mới (danh sách ví có trong `/api/dashboard`) |
| POST | `/api/wallets/active` | Đổi ví đang chọn |
| POST | `/api/transactions` | Gửi VCO (`receiver`, `amount`) |
| POST | `/api/stake` · `/api/unstake` | Khóa / mở khóa VCO |
| GET | `/api/trades` | Tin trao đổi đang mở |
| POST | `/api/trades/list` · `/api/trades/accept` · `/api/trades/cancel` | Đăng, nhận, gỡ tin |
| GET | `/api/chain` · `/api/validate` · `/api/export` | Đọc, kiểm tra, xuất sổ cái |

</details>

<details>
<summary><b>API quản trị</b></summary>

| Phương thức | Đường dẫn | Mô tả |
| --- | --- | --- |
| GET | `/admin/api/session` | Thông tin phiên quản trị |
| POST | `/admin/api/login` · `/admin/api/logout` · `/admin/api/setup` | Phiên admin |
| GET · POST | `/admin/api/products` | Danh sách / thêm sản phẩm |
| PUT | `/admin/api/products/<product_id>` | Sửa tên, mô tả, độ hiếm, trọng số, trạng thái |
| DELETE | `/admin/api/products/<product_id>` | Ẩn mẫu khỏi cửa hàng |
| GET | `/admin/api/accounts` | Tài khoản |
| GET | `/admin/api/ledger` | Toàn bộ sổ cái dạng JSON |
| POST | `/admin/api/ledger/validate` | Kiểm tra tính hợp lệ của chuỗi |

</details>

## ☁ Triển khai lên Vercel

1. Chọn thư mục gốc để Vercel tải ứng dụng Flask từ [main.py](main.py). [vercel.json](vercel.json) đặt vùng chạy là `sin1`.
2. Chuẩn bị cơ sở dữ liệu MySQL hoặc TiDB dùng chung. Đặt `DATABASE_URL`, `SECRET_KEY` và `VIETCOIN_COOKIE_SECURE=1` trên máy chủ. Thiết lập quản trị viên trước khi mở công khai.
3. Sau khi triển khai, kiểm tra trạng thái đăng nhập, số dư và bộ sưu tập qua nhiều lần tải lại.

Ổ đĩa tạm trên Vercel không phù hợp để lưu SQLite lâu dài. Các phiên bản ứng dụng cần cùng truy cập một cơ sở dữ liệu để thấy cùng số dư và bộ sưu tập.

## 🧩 Giới hạn hiện tại

- Sổ giao dịch nằm trong một dòng JSON của bảng `app_state`. Mỗi lần ghi phải cập nhật cả sổ. Phía MySQL cần hỗ trợ `GET_LOCK` để tuần tự hóa thao tác ghi giữa nhiều phiên bản ứng dụng.
- Chưa có giới hạn số lần thử đăng nhập, xác minh email hay khôi phục mật khẩu.
- Quản trị viên chưa thể tải ảnh sản phẩm mới từ trình duyệt.
- Bản SQLite thích hợp cho một máy và cần được sao lưu thủ công.

## 👤 Tác giả

**Nguyễn Quang Vinh** · [GitHub](https://github.com/NguyenVinh68)

---

<p align="center"><sub>Mochi Garden · Một chiếc hộp, một người bạn ✿</sub></p>
