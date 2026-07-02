# Hướng dẫn chạy thử Backend Football Hub

Backend này được viết bằng **FastAPI** kết hợp **SQLAlchemy** và sử dụng cơ sở dữ liệu **SQLite** (được cấu hình mặc định để bạn chạy thử nghiệm dễ dàng mà không cần cài đặt Postgres).

Môi trường ảo và thư viện đã được cài đặt đầy đủ tại thư mục:
`D:\All Code\New folder\wc score\backend`

---

## 1. Kích hoạt môi trường ảo (venv)

Mở terminal/CMD tại thư mục `D:\All Code\New folder\wc score\backend` và kích hoạt môi trường ảo:

* **CMD (Windows):**
  ```cmd
  .\venv\Scripts\activate.bat
  ```
* **PowerShell:**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```

*(Khi kích hoạt thành công, bạn sẽ thấy ký tự `(venv)` ở đầu dòng lệnh).*

---

## 2. Điền API Key (Không bắt buộc để chạy thử, nhưng bắt buộc để lấy dữ liệu thật)

1. Đăng ký một tài khoản API miễn phí tại: [football-data.org](https://www.football-data.org/client/register). Bạn sẽ nhận được một API Key qua email.
2. Mở file [.env](file:///D:/All%20Code/New%20folder/wc%20score/backend/.env) trong dự án.
3. Thay thế giá trị của `FOOTBALL_DATA_API_KEY` bằng Key bạn nhận được:
   ```ini
   FOOTBALL_DATA_API_KEY=your_api_key_here
   ```

---

## 3. Khởi chạy Server

Khi đã kích hoạt môi trường ảo, bạn chạy lệnh sau để khởi động server FastAPI:

```bash
python -m uvicorn app.main:app --reload
```

* Server sẽ chạy tại địa chỉ: **http://127.0.0.1:8000**
* Khi khởi động lần đầu, chương trình sẽ tự động tạo file database SQLite `football_hub.db` ngay trong thư mục backend này.

---

## 4. Xem tài liệu API (Swagger UI Docs)

Mở trình duyệt và truy cập: **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)** để xem và test thử các API trực quan (Swagger UI).

### Một số endpoint chính để test thử:
* **Health Check**: `GET http://127.0.0.1:8000/health`
* **Trigger đồng bộ dữ liệu bằng tay**: `POST http://127.0.0.1:8000/sync/WC` (nếu đã cấu hình API Key)
* **Lấy danh sách các giải đấu**: `GET http://127.0.0.1:8000/tournaments`
* **Lấy các trận đấu**: `GET http://127.0.0.1:8000/matches/upcoming` hoặc `live` hoặc `finished`
