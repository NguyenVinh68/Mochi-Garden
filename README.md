<div align="center">

<img src="static/favicon.svg" alt="" width="72">

# Mochi Garden

**Mở một chiếc hộp · Gặp một người bạn · Góp nhặt niềm vui**

Trò chơi blindbox mô phỏng với 200 figure, ví VCO và sổ chuỗi khối tự viết bằng Python.

<a href="https://mochi-garden-vinh.vercel.app/"><strong>▶ Chơi thử trên Vercel</strong></a>
&nbsp;·&nbsp; <a href="#-cài-đặt-và-chạy">Chạy trên máy</a>
&nbsp;·&nbsp; <a href="#-khu-quản-trị">Khu quản trị</a>

<br><br>

<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
<img src="https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white" alt="Flask 3.1">
<img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
<img src="https://img.shields.io/badge/JavaScript-thuần-F7DF1E?logo=javascript&logoColor=black" alt="JavaScript thuần">
<img src="https://img.shields.io/badge/Figures-200-F28BA8" alt="200 figures">
<a href="https://mochi-garden-vinh.vercel.app/"><img src="https://img.shields.io/badge/Demo-Vercel-000000?logo=vercel&logoColor=white" alt="Demo trên Vercel"></a>

<br><br>

<img src="docs/screenshots/shop.jpg" alt="Cửa hàng blindbox của Mochi Garden" width="820">

</div>

> [!NOTE]
> Đây là đồ án học tập. **VCO** là đơn vị mô phỏng trong trò chơi: không phải Bitcoin, không có giá thị trường, không thể rút hay chuyển ra ngoài.

## 📖 Mục lục

- [Giới thiệu](#-giới-thiệu)
- [Ảnh màn hình](#-ảnh-màn-hình)
- [Tính năng](#-tính-năng)
- [Cách chơi](#-cách-chơi)
- [Độ hiếm và tỉ lệ rơi](#-độ-hiếm-và-tỉ-lệ-rơi)
- [VCO và sổ chuỗi khối](#-vco-và-sổ-chuỗi-khối)
- [Công nghệ](#-công-nghệ)
- [Cấu trúc thư mục](#-cấu-trúc-thư-mục)
- [Cài đặt và chạy](#-cài-đặt-và-chạy)
- [Khu quản trị](#-khu-quản-trị)
- [API](#-api)
- [Triển khai lên Vercel](#-triển-khai-lên-vercel)
- [Bảo mật](#-bảo-mật)
- [Giới hạn hiện tại](#-giới-hạn-hiện-tại)
- [Nhật ký thay đổi](#-nhật-ký-thay-đổi)
- [Tác giả](#-tác-giả)

## 🌱 Giới thiệu

Mochi Garden mô phỏng một cửa hàng blindbox figure. Người chơi tạo tài khoản và nhận 5 VCO. Họ dùng VCO mua hộp, mở hộp để gặp ngẫu nhiên một trong 200 nhân vật, giữ figure trong bộ sưu tập hoặc đổi 1:1 với người chơi khác.

Mọi giao dịch VCO được ghi vào một sổ chuỗi khối nhỏ: mỗi khối có hash SHA-256, liên kết tới khối trước và phải đạt độ khó đào. Có thể kiểm tra toàn bộ chuỗi bất cứ lúc nào.

Dự án phù hợp để tìm hiểu các phần sau:

- Flask và SQLite
- Đăng nhập, phiên và CSRF
- Rút thăm theo trọng số
- Chia đơn vị theo kiểu satoshi
- Cách một chuỗi khối phát hiện dữ liệu bị sửa

## 🖼️ Ảnh màn hình

| Đăng nhập | Khu vườn |
| :---: | :---: |
| <img src="docs/screenshots/login.jpg" alt="Trang đăng nhập" width="400"> | <img src="docs/screenshots/overview.jpg" alt="Trang tổng quan với ví và hộp chưa mở" width="400"> |
| **Bộ sưu tập** | **Chế độ tối** |
| <img src="docs/screenshots/collection.jpg" alt="Bộ sưu tập figure theo độ hiếm" width="400"> | <img src="docs/screenshots/dark.jpg" alt="Cửa hàng ở chế độ tối" width="400"> |
| **Quản trị sản phẩm** | |
| <img src="docs/screenshots/admin.jpg" alt="Khu quản trị danh mục sản phẩm" width="400"> | |

## ✨ Tính năng

| Khu vực | Có gì |
| --- | --- |
| 👤 **Tài khoản** | Đăng ký, đăng nhập, đăng xuất. Mật khẩu từ 10 ký tự, được băm trước khi lưu. |
| 🎁 **Cửa hàng** | 200 mẫu, chia trang (20 mẫu/trang), tìm theo tên, lọc theo độ hiếm. Mỗi hộp giá 1 VCO. |
| ✨ **Mở hộp** | Rút ngẫu nhiên theo trọng số. Cửa sổ chúc mừng hiện ảnh, độ hiếm và mã sưu tầm riêng. |
| 🧺 **Bộ sưu tập** | Thẻ figure theo màu độ hiếm, có hiệu ứng ánh kim cho Hoa nở và Tinh tú. Đếm số món theo từng độ hiếm. |
| 💌 **Trao đổi** | Đăng một món kèm độ hiếm muốn nhận. Người khác chọn một món của họ để đổi 1:1, không dùng VCO. Có thể gỡ tin khi chưa ai nhận. |
| 👛 **Ví** | Tối đa 8 ví mỗi tài khoản. Có mã QR địa chỉ, **gửi VCO**, **stake / mở khóa** và lịch sử hoạt động. |
| 🔎 **Trình khám phá** | Trang `/explorer` cho người tò mò: xem từng khối, giao dịch và JSON. |
| 📖 **Câu chuyện** | 5 chương có lời dẫn, thanh hành trình, cảnh mở hộp 3 bước, cánh hoa và hiệu ứng khi cuộn. |
| 🌙 **Giao diện** | Chế độ sáng/tối, chạy tốt trên điện thoại, tôn trọng thiết lập "giảm chuyển động". Chữ đạt độ tương phản 4.5:1. |
| ⚙️ **Quản trị** | Quản lý danh mục, độ hiếm, trọng số rơi, ẩn/hiện sản phẩm. Xem tài khoản, đọc và kiểm tra sổ cái. |

## 🎮 Cách chơi

1. **Tạo tài khoản**: ví đầu tiên có sẵn **5 VCO**.
2. Vào **Cửa hàng** và bấm **Mua một hộp** (1 VCO).
3. Bấm **Mở hộp** để gặp một người bạn ngẫu nhiên.
4. Xem lại mọi figure trong **Bộ sưu tập**.
5. Muốn đổi? Chọn **Đăng trao đổi** trên một figure và chọn độ hiếm mong muốn.
6. Thấy tin của người khác ưng ý? Vào **Trao đổi**, chọn một món của bạn để đổi lấy.
7. Còn VCO? **Gửi VCO** cho bạn bè bằng địa chỉ ví, hoặc **stake** để khóa lại.

> [!TIP]
> Mỗi ví giữ số dư, hộp và vật phẩm riêng. Hãy chọn đúng ví ở thẻ **Ví nhỏ xinh** trước khi mua hoặc mở hộp.

## 🌼 Độ hiếm và tỉ lệ rơi

Bộ mặc định có 20 nhân vật, mỗi nhân vật có 10 trang phục, mỗi mẫu có một hình SVG riêng.

| Độ hiếm | Mã | Số mẫu | Tỉ lệ ban đầu |
| --- | --- | ---: | ---: |
| 🌱 Mầm non | `common` | 140 | 70% |
| 🍃 Lá non | `uncommon` | 40 | 20% |
| 🌷 Nụ hoa | `rare` | 14 | 7% |
| 🌸 Hoa nở | `epic` | 4 | 2% |
| ⭐ Tinh tú | `legendary` | 2 | 1% |

Tỉ lệ được tính lại từ **trọng số của các mẫu đang hiển thị**. Khi admin đổi độ hiếm, trọng số hoặc ẩn một mẫu, tỉ lệ trên cửa hàng cập nhật theo. Món người chơi đã sở hữu không bị mất khi mẫu bị ẩn.

## 🪙 VCO và sổ chuỗi khối

VCO mượn quy tắc tiền tệ của Bitcoin (xem `blockchain.py`):

| Quy tắc | Giá trị |
| --- | --- |
| Đơn vị nhỏ nhất | 1 VCO = 100.000.000 satoshi (8 chữ số thập phân) |
| Nguồn cung tối đa | 21.000.000 VCO |
| Phần thưởng khối | 50 VCO, giảm một nửa sau mỗi 210.000 khối |
| Độ khó đào | Hash khối phải bắt đầu bằng `000` |
| Tiền tặng khi đăng ký | 5 VCO cho ví đầu tiên; admin nhận 100 VCO một lần |

Mỗi hành động có dùng VCO (mua hộp, gửi coin, stake) tạo một giao dịch và được đóng vào khối mới. Hàm `validate_chain` lần lượt kiểm tra hash, liên kết `previous_hash`, độ khó và thời gian của từng khối. Chỉ cần sửa một số trong một khối là chuỗi sẽ báo không hợp lệ.

Người chơi không cần đào. Đây là sổ cái chạy trong ứng dụng, không kết nối mạng blockchain thật và không có cơ chế đồng thuận giữa nhiều máy.

## 🧰 Công nghệ

- **Python 3.10+, Flask 3.1**: máy chủ, trang và API JSON.
- **SQLite** khi chạy trên máy, **TiDB** (tương thích MySQL, qua PyMySQL) khi chạy trên Vercel: tài khoản, danh mục, bộ sưu tập, tin trao đổi và trạng thái sổ cái. `db.py` chọn database theo biến `DATABASE_URL`.
- **HTML, CSS, JavaScript thuần**: không framework, không bước build.
- **Google Fonts**: Fraunces (tiêu đề) và Be Vietnam Pro (nội dung), cả hai hỗ trợ tiếng Việt. Khi không có mạng, trang dùng Segoe UI.
- **SVG**: 200 hình figure đi kèm repo, sinh bằng `figure_art.py` / `figure_factory.js`.
- **qrcode.js**: mã QR cho địa chỉ ví (có sẵn trong `static/vendor/`).
- **Vercel Python Functions**: bản demo trực tuyến.

## 🗂️ Cấu trúc thư mục

```text
Mochi-Garden/
├── app.py                  # Ứng dụng Flask: trang, API người chơi, ví, hộp, trao đổi
├── admin.py                # Blueprint khu quản trị
├── blockchain.py           # Khối, giao dịch, satoshi, số dư, xác thực chuỗi
├── products.py             # 200 sản phẩm mặc định và độ hiếm
├── figure_art.py           # Sinh hình SVG cho figure
├── figure_factory.js       # Công cụ tạo hình figure
├── figure_products.json    # Dữ liệu cho công cụ tạo hình
├── package_figures.cjs     # Đóng gói bộ hình
├── main.py                 # Điểm vào cho Vercel
├── db.py                   # Kết nối SQLite / TiDB, dịch SQL, khóa sổ cái dùng chung
├── vercel.json             # Chạy Function ở Singapore, cạnh cụm TiDB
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
│   ├── polish.css          # Lớp giao diện mới cho người chơi và explorer
│   ├── story.css · story.js # Lớp kể chuyện: chương, hành trình, cảnh mở hộp, cánh hoa
│   ├── admin.css · admin-refresh.css · admin-polish.css
│   ├── favicon.svg
│   ├── vendor/             # qrcode.js
│   └── products/           # 200 hình figure
├── docs/screenshots/       # Ảnh dùng trong README
└── instance/               # SQLite cục bộ (tự tạo, không đưa lên Git)
```

## 🚀 Cài đặt và chạy

**Cần có:** Python 3.10 trở lên và một trình duyệt hiện đại. Không cần cài database riêng.

### 1. Tải mã nguồn

```bash
git clone https://github.com/NguyenVinh68/Mochi-Garden.git
cd Mochi-Garden
```

### 2. Tạo môi trường ảo và cài thư viện

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. (Tùy chọn) Đặt mật khẩu admin cho lần chạy đầu

Chỉ có tác dụng khi database còn trống. Mật khẩu dài 10–128 ký tự.

```powershell
$env:MOCHI_ADMIN_PASSWORD = Read-Host "Mật khẩu riêng cho admin"
```

Nếu bỏ qua bước này, khi mở **/admin/setup** lần đầu bạn sẽ được mời tạo tài khoản admin.

### 4. Chạy

```bash
python app.py
```

Mở <http://127.0.0.1:5000>. Muốn đổi cổng, đặt biến `PORT` (ví dụ `$env:PORT = "5050"`).

Dữ liệu nằm trong `instance/ledger.sqlite3`. Sao lưu tệp này nếu muốn giữ tài khoản, vật phẩm và sổ cái. Tạo thêm admin từ dòng lệnh bằng `python app.py --create-admin`.

## 🔐 Khu quản trị

| Trang | Đường dẫn | Dùng để |
| --- | --- | --- |
| Đăng nhập | `/admin/login` | Vào khu quản trị |
| Thiết lập lần đầu | `/admin/setup` | Tạo admin khi database chưa có |
| Sản phẩm | `/admin/products` | Tìm, lọc, thêm, sửa, đổi độ hiếm, chỉnh trọng số, ẩn/hiện |
| Sổ chuỗi khối | `/admin/chain` | Xem JSON từng khối, kiểm tra tính hợp lệ, tải sổ cái |
| Tài khoản | `/admin/accounts` | Xem vai trò, số ví và số vật phẩm của từng người |

Thẻ đầu trang sản phẩm cho biết tổng số mẫu, số mẫu đang hiển thị, số vật phẩm đã mở và giá hộp. Bên dưới là tỉ lệ rơi hiện tại theo độ hiếm. Không có mật khẩu mặc định trong mã nguồn.

## 🔌 API

Mọi API trả JSON. Các yêu cầu ghi (`POST`) cần header `X-CSRF-Token`, lấy từ `GET /api/session` hoặc thẻ `<meta name="csrf-token">`.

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
<summary><b>API quản trị</b> (cần đăng nhập admin)</summary>

| Phương thức | Đường dẫn | Mô tả |
| --- | --- | --- |
| POST | `/admin/api/login` · `/admin/api/logout` · `/admin/api/setup` | Phiên admin |
| GET · POST | `/admin/api/products` | Danh sách / thêm sản phẩm |
| PUT | `/admin/api/products/<id>` | Sửa tên, mô tả, độ hiếm, trọng số, trạng thái |
| GET | `/admin/api/accounts` | Tài khoản |
| GET | `/admin/api/ledger` | Toàn bộ sổ cái dạng JSON |
| POST | `/admin/api/ledger/validate` | Kiểm tra tính hợp lệ của chuỗi |

</details>

## ☁️ Triển khai lên Vercel

Bản demo: **<https://mochi-garden-vinh.vercel.app/>**

Repo đã nối với Vercel: mỗi lần push lên nhánh `main`, Vercel tự build và đưa bản mới lên. Vercel nhận diện ứng dụng Flask qua `main.py`.

| Biến môi trường | Mục đích |
| --- | --- |
| `MOCHI_ADMIN_PASSWORD` | Mật khẩu tạo admin, chỉ dùng khi database mới |
| `SECRET_KEY` | Khóa ký cookie phiên. Nên đặt cố định để không bị đăng xuất khi Function khởi động lại |
| `DATABASE_URL` | Chuỗi kết nối TiDB/MySQL: `mysql://USER:PASSWORD@HOST:4000/mochi_garden`. Có biến này thì app dùng TiDB; không có thì dùng SQLite. Thêm `?ssl=false` chỉ khi kết nối MySQL cục bộ không có TLS |
| `VIETCOIN_COOKIE_SECURE` | Đặt `1` để cookie chỉ gửi qua HTTPS |

### Vì sao cần TiDB

Vercel chạy app thành nhiều bản song song và xóa ổ đĩa tạm (`/tmp`) khi một bản ngừng chạy. Nếu SQLite nằm ở đó, mỗi bản có dữ liệu riêng, nên chỉ cần tải lại trang là có thể "mất" tài khoản hoặc vật phẩm. Với `DATABASE_URL`:

- Mọi bản app đọc và ghi cùng một cụm **TiDB Cloud Starter** (gói miễn phí).
- Sổ cái được đọc lại từ database ở mỗi request API. Các lệnh ghi xếp hàng qua khóa `GET_LOCK`, nên hai bản app không ghi đè sổ cái của nhau.
- Lần khởi động đầu tiên tự tạo database, bảng và 200 sản phẩm. Những lần sau chỉ đọc dữ liệu.
- `vercel.json` đặt Function ở vùng `sin1`, cạnh cụm TiDB ở Singapore. Khi Function chạy ở Mỹ, mỗi lần tải dashboard mất khoảng 7 giây. Ở Singapore chỉ còn khoảng 0,6 giây.

Thiết lập: tạo cụm TiDB Cloud Starter, bấm **Connect → Generate Password**, rồi đặt `DATABASE_URL` trong **Vercel → Settings → Environment Variables** cho Production và Preview.

## 🛡️ Bảo mật

- Mật khẩu được băm. API quản trị không bao giờ trả mật khẩu.
- Mọi yêu cầu ghi đều kiểm tra CSRF token.
- Có các header Content-Security-Policy, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy` và `Permissions-Policy`. CSP chỉ cho phép tải thêm từ `fonts.googleapis.com` và `fonts.gstatic.com`.
- Số VCO được kiểm tra chặt: phải lớn hơn 0, tối đa 8 chữ số thập phân, không vượt số dư khả dụng (đã trừ phần stake).
- Trao đổi được kiểm tra phía máy chủ:
  - không nhận tin của chính mình;
  - không dùng món đang được đăng trao đổi;
  - mỗi món chỉ có một tin đang mở.
- `.env`, `instance/` và các tệp SQLite không được đưa lên Git hay Vercel.

## 🧩 Giới hạn hiện tại

- VCO và chuỗi khối chỉ là mô phỏng, không có giá trị thanh toán.
- Sổ cái được lưu thành một dòng JSON trong bảng `app_state`. Mỗi lệnh ghi phải chép lại cả sổ và chờ khóa chung, nên số người ghi cùng lúc bị giới hạn. Muốn mở rộng nên lưu mỗi khối thành một dòng riêng.
- Chưa có:
  - giới hạn số lần thử đăng nhập;
  - khôi phục mật khẩu hoặc xác minh email;
  - tải ảnh sản phẩm mới từ trình duyệt.
- Chạy cục bộ phù hợp cho một máy; cần tự sao lưu dữ liệu.

## 📝 Nhật ký thay đổi

### Tháng 12/2026: Dữ liệu bền vững với TiDB

- Sửa lỗi tải lại trang (F5) trên bản Vercel làm mất dữ liệu. Nguyên nhân: SQLite nằm trong `/tmp`, nơi mỗi bản app có ổ đĩa riêng và bị xóa khi khởi động lại.
- Thêm `db.py`: một lớp kết nối dùng cho cả SQLite lẫn TiDB, tự dịch các câu SQL riêng của SQLite (`INSERT OR IGNORE`, `ON CONFLICT`, cột `key`).
- Sổ cái được đọc lại từ database ở mỗi request và được khóa bằng `GET_LOCK` giữa các bản app.
- Function chạy ở Singapore (`sin1`): thời gian tải dashboard giảm từ khoảng 7 giây xuống khoảng 0,6 giây.

### Tháng 12/2026: Kể chuyện bằng chuyển động

- Trò chơi được kể thành **5 chương**: Khu vườn của bạn → Chiếc hộp bí mật → Cuộc gặp gỡ → Những người bạn → Trao gửi. Mỗi trang mở đầu bằng một lời dẫn chuyện.
- Thanh **Hành trình của bạn** ở trang chủ cho biết bạn đang ở chương nào. Số liệu được máy chủ đếm từ sổ cái trên mọi ví (trường `journey` trong `/api/dashboard`).
- Mở hộp thành **ba cảnh**:
  1. hộp rung;
  2. nắp bật ra, tia sáng theo màu độ hiếm;
  3. bạn mới xuất hiện cùng mưa cánh hoa (hiếm càng nhiều cánh).

  Chạm vào cảnh để bỏ qua.
- Thẻ hiện dần khi cuộn, linh vật và hình minh họa nghiêng theo chuột, số dư "nảy" khi thay đổi, cánh hoa trôi ở trang đăng nhập.
- Không dùng thư viện ngoài (giữ CSP chặt). Tất cả hiệu ứng tắt khi máy bật "giảm chuyển động".
- `story.js` chỉ lắng nghe sự kiện `mochi:view`, `mochi:dashboard`, `mochi:reveal` do `app.js` phát ra. Bỏ file này đi, trò chơi vẫn chạy.

### Tháng 12/2026: Giao diện mới và sửa lỗi

**Giao diện**
- Font mới Fraunces + Be Vietnam Pro, kèm chữ nhỏ dễ đọc hơn.
- Thẻ sản phẩm, bộ sưu tập và trao đổi mang màu theo độ hiếm, có hiệu ứng ánh kim cho món hiếm.
- Hiệu ứng mở hộp mới, header kính mờ.
- Chế độ tối đầy đủ hơn, chữ đạt độ tương phản 4.5:1.
- Thêm favicon. Nút biểu tượng có nhãn cho trình đọc màn hình.
- Thêm hộp thoại **Gửi VCO** trong thẻ ví.

**Sửa lỗi**
- Trước đây có thể dùng một món đang đăng trao đổi để nhận tin của người khác. Món đó đổi chủ nhưng tin cũ vẫn mở. Giờ máy chủ từ chối trường hợp này.
- Admin:
  - ô "Hiển thị trong cửa hàng" hoạt động lại khi sửa và khi thêm sản phẩm;
  - nút "Ẩn sản phẩm" không còn lọt vào hộp thoại thêm mới;
  - có giới hạn độ dài tên bộ sưu tập và mô tả.
- Bấm nhanh nhiều lần không còn mua hay mở nhiều hộp.
- Hai người đăng cùng một món cùng lúc không còn gây lỗi 500.
- Cửa sổ chúc mừng luôn ở giữa màn hình, kể cả khi trang đã cuộn.
- Ảnh trong thẻ bộ sưu tập không còn che chữ.
- `/explorer` chuyển về trang chủ khi chưa đăng nhập.
- Lời chào hiện đúng thứ trong tuần.
- Tỉ lệ hiển thị trước khi tải xong đã đúng 70/20/7/2/1.

## 👤 Tác giả

**Nguyễn Quang Vinh** · [GitHub @NguyenVinh68](https://github.com/NguyenVinh68)

<div align="center"><sub>Mochi Garden · Một chiếc hộp. Một người bạn. ✿</sub></div>
