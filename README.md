# Caelestia Shell cho iOS (Rootless Jailbreak)

**Caelestia Shell & Lock (`v4.4.0`)** mang trải nghiệm desktop shell Caelestia (phong cách Hyprland + Material You) lên thẳng **SpringBoard** của iPhone đã jailbreak **Rootless** (`iOS 15.0+`), được Việt hóa và tối ưu sâu để chạy mượt ngay cả trên các dòng máy chip **Apple A9** (như iPhone 6s / 6s Plus).

<p align="center">
  <img
    src="./assets/preview/iphone-caelestia.jpg"
    alt="Caelestia Shell chạy thực tế trên iPhone Jailbreak"
    width="420"
  />
</p>

> [!IMPORTANT]
> Bản đóng gói này dành cho môi trường **Rootless Jailbreak** (`/var/jb` — ví dụ **Dopamine**, **palera1n rootless**) trên **iOS 15.0 trở lên** (`iphoneos-arm64`), yêu cầu đã cài **ElleKit** và **fish**.

## Tính năng nổi bật

- **Thanh Sidebar & 4 Workspace:** Chuyển đổi không gian làm việc bằng thao tác vuốt mượt mà trên thanh bên trái, mở nhanh App Launcher, khóa xoay màn hình, bật đèn pin, xem % pin và menu nguồn.
- **Desktop Widget & Media Pill:** Đồng hồ lớn kèm ngày tháng tiếng Việt, thanh điều khiển nhạc nổi (Media Pill) kết hợp dải sóng âm thanh kiểu Cava.
- **Màn hình khóa đồng bộ Material You:** Hiển thị vòng/thanh tài nguyên trực quan (`CPU`, `RAM`, `Disk`, `Battery`) và tích hợp sẵn `fastfetch` (`caelestia-fetch`).
- **Tương thích dọc & xoay ngang (16:9):** Tự động thích ứng bố cục chuẩn ở cả chế độ Portrait và Landscape, không lỗi lệch khung hình.
- **Tự ẩn thông minh khi giải trí:** Tự động ẩn hoàn toàn lớp phủ (overlay) khi mở ứng dụng toàn màn hình như **TikTok**, xem video hoặc chơi **Game**.
- **Tối ưu hiệu năng & Pin:** Đã xử lý triệt để rò rỉ Mach port, đưa mức tải GPU blur về **0%** khi màn hình nghỉ, tối ưu RAM/CPU cho thiết bị đời cũ lẫn đời mới.

## Yêu cầu hệ thống

| Thành phần | Yêu cầu |
| --- | --- |
| Phiên bản iOS | `iOS 15.0` trở lên |
| Loại Jailbreak | Rootless (`/var/jb` — kiến trúc `iphoneos-arm64`) |
| Gói phụ thuộc | `ellekit`, `fish` (tự động cài khi thêm qua Sileo/Zebra) |

## Cài đặt nhanh

### Cách 1: Cài qua Sileo / Zebra Repo (Khuyên dùng)

1. Mở **Sileo** hoặc **Zebra** trên iPhone, chuyển sang tab **Sources (Nguồn)** và thêm địa chỉ sau:

```text
https://conlongnhong.github.io/caelestia-ios/
```

Hoặc mở trực tiếp trang chủ [https://conlongnhong.github.io/caelestia-ios/](https://conlongnhong.github.io/caelestia-ios/) bằng Safari trên iPhone để bấm nút **Thêm vào Sileo** / **Thêm vào Zebra** một chạm.

2. Tìm gói **Caelestia Shell & Lock (Authentic Portrait + Landscape)** (`com.local.caelestiashell`).
3. Nhấn **Get / Install** (Sileo/Zebra sẽ tự tải `ellekit` và `fish` nếu máy chưa có), sau đó **Restart SpringBoard (Respring)**.

### Cách 2: Cài thủ công bằng file `.deb`

1. Tải tệp `CaelestiaShell_4.4.0_rootless.deb` tại mục [**Releases**](https://github.com/conlongnhong/caelestia-ios/releases/latest) (hoặc trong thư mục [`debs/`](./debs/)).
2. Chia sẻ tệp sang **Sileo** / **Zebra** / **Filza** để cài đặt, hoặc chạy qua **SSH / NewTerm** trên iPhone:

```bash
sudo apt update
sudo apt install -y fish
sudo dpkg -i CaelestiaShell_4.4.0_rootless.deb
sudo apt-get install -f -y
killall -9 SpringBoard
```

## Gỡ cài đặt

Bạn có thể gỡ trực tiếp trong **Sileo / Zebra**, hoặc chạy lệnh sau qua SSH / Terminal trên máy:

```bash
sudo dpkg -r com.local.caelestiashell
killall -9 SpringBoard
```

## Cấu trúc kho lưu trữ

```text
.
├── debs/                        # Gói cài đặt .deb (Rootless iphoneos-arm64)
├── depictions/                  # Giao diện mô tả gói chuẩn Native Sileo JSON
├── assets/
│   ├── preview/                 # Ảnh chụp thực tế trên iPhone Jailbreak
│   └── donate/                  # Mã QR ủng hộ tác giả
├── scripts/
│   └── update-repo.py           # Công cụ tự động cập nhật Packages.*, Release và icon
├── index.html                   # Trang đích thêm nhanh nguồn Sileo / Zebra
└── Release / Packages*          # Chỉ mục APT cho Sileo, Zebra và Procursus
```

Khi cập nhật hoặc thêm bản `.deb` mới vào thư mục `debs/`, chỉ cần chạy:

```bash
python scripts/update-repo.py
```

## ☕ Donate cà phê

Nếu **Caelestia Shell cho iOS** hữu ích với bạn, hãy cân nhắc ủng hộ mình một ly cà phê để duy trì và phát triển dự án.

<p align="center">
  <img
    src="./assets/donate/momo-qr.jpg"
    alt="QR MoMo donate cho Nguyễn Nam Dương"
    width="340"
  />
</p>

<p align="center">
  <strong>Nguyễn Nam Dương</strong><br>
  Quét mã bằng MoMo hoặc ứng dụng ngân hàng hỗ trợ VietQR/Napas 247.
</p>

## Nguồn cảm hứng

- Lấy cảm hứng thiết kế từ [caelestia-dots](https://github.com/caelestia-dots) trên Linux/Hyprland và hệ sinh thái [Caelestia Pro](https://github.com/conlongnhong/caelestia-pro).
- Phiên bản iOS được viết lại độc lập dành riêng cho `SpringBoard` trên nền tảng iOS Rootless Jailbreak.
