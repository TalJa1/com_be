# Backend (com_be) - Báo cáo Thay đổi & Nâng cấp (afterChange)

Tài liệu này ghi chú chi tiết tất cả những thay đổi, bổ sung, và tối ưu đã được thực hiện trong dự án backend `com_be` kể từ khi dự án bắt đầu cho tới thời điểm hiện tại, so với bản gốc tại `https://github.com/TalJa1/com_be`. 

## 1. Hệ thống Cấu hình & Biến môi trường (.env)
- **Tối ưu `.env.example` và `.env`:** Thêm mẫu chuẩn cho người dùng mới tham khảo. Cụ thể hóa các thông số Cloudinary, Firebase, Database.
- **Bảo mật JWT (`JWT_SECRET`):** Đã xóa bỏ chuỗi khóa mặc định `change-me`, tạo và áp dụng chuỗi `JWT_SECRET` siêu ngẫu nhiên dài 64 ký tự nhằm chống giả mạo token.
- **CORS Config:** Mở rộng `CORS_ORIGINS` cho phép liên kết trực tiếp với Vercel (`https://donationweb-ovd9.onrender.com`), chống lỗi Cross-Origin khi gọi API.

## 2. Hệ thống Xác thực (Authentication) & User
- **Chuyển đổi hoàn toàn sang Firebase Auth:**
  - Lược bỏ luồng xác thực Google OAuth trực tiếp trên server cũ.
  - Sửa đổi `app/api/routes/auth.py`, tích hợp Firebase Admin SDK. Giờ đây Backend làm nhiệm vụ lấy `id_token` từ Frontend, ném cho hàm `verify_id_token` của Firebase để xác thực cực kỳ bảo mật, sau đó tự sinh ra thẻ `JWT` riêng trả về trình duyệt.
- Bổ sung trường dữ liệu `avatar` (dưới dạng URL Cloudinary) vào model User.

## 3. Quản lý Đơn hàng (Orders) & Logic Thống Kê (Impact)
- Sửa đổi `app/api/routes/orders.py`: Khi tạo một đơn hàng (`POST /orders`), hệ thống không chỉ lưu vào Database mà còn tự động tính toán tổng số tiền (funds), số bữa ăn (meals) và cập nhật số liệu tương ứng vào bảng `ImpactStat`. Tự động tạo và cập nhật các chỉ số phân bổ Quỹ (Report) hàng tháng.
- Thiết kế hệ thống in ấn Hóa đơn với API lấy số liệu trực tiếp.

## 4. Các Chức năng Mới
- **Hệ thống Upload Ảnh (Cloudinary):**
  - Tạo mới file `app/api/routes/upload.py`.
  - Thiết kế luồng cho phép nhận ảnh qua chuẩn `multipart/form-data`, nén và đẩy thẳng lên Cloudinary (vào folder `avatars`), sau đó trả về `secure_url`. Tích hợp trực tiếp với tính năng cập nhật Hồ sơ người dùng và Sản phẩm.

## 5. Cập nhật Thư viện (`requirements.txt`)
So sánh với dự án gốc, hệ thống đã được cài cắm thêm rất nhiều "vũ khí" hạng nặng. Đã bổ sung chuẩn xác các gói sau vào `requirements.txt`:
- `cloudinary`: Phục vụ API upload ảnh.
- `passlib[bcrypt]`, `bcrypt`: Hỗ trợ mã hóa.
- `firebase-admin`, `google-auth`, `requests`: Bộ công cụ bắt buộc để chạy Firebase Admin, chữa triệt để lỗi `ModuleNotFoundError` khi deploy lên Render.

## 6. Triển khai đám mây (Render Deployment)
- Đổi lệnh khởi chạy Web (Start Command) thành: `uvicorn app.main:app --host 0.0.0.0 --port $PORT` để Render có thể tự động bắt được tín hiệu mạng mở của máy chủ. Khắc phục lỗi `No open ports detected on 0.0.0.0`.
- Thiết lập Database cho PostgreSQL (từ Neon) chuẩn xác thông qua biến `DATABASE_URL`.
