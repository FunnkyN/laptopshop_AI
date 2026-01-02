Hướng dẫn chạy dự án Flask Laptop Search

Dự án này là một hệ thống Backend hỗ trợ tìm kiếm laptop dựa trên hình ảnh bằng cách sử dụng các vector đặc trưng (embeddings).

1. Chuẩn bị môi trường

Đảm bảo bạn đã cài đặt Python (phiên bản 3.10 trở lên được khuyến nghị).

Tạo môi trường ảo (Virtual Environment)

Mở terminal tại thư mục gốc của dự án và chạy:

python -m venv venv


Kích hoạt môi trường ảo

Windows: venv\Scripts\activate

macOS/Linux: source venv/bin/activate

2. Cài đặt thư viện

Cài đặt các gói phụ thuộc từ tệp requirements.txt và các gói bổ sung cần thiết:

pip install -r requirements.txt
pip install cryptography


Lưu ý: Nếu bạn gặp lỗi khi cài đặt faiss-cpu trên Windows, hãy đảm bảo đã cài đặt Microsoft Visual C++ Redistributable.

3. Cấu hình biến môi trường (QUAN TRỌNG)

Tạo một tệp tên là .env tại thư mục gốc của dự án. Bạn PHẢI thay đổi các thông tin dưới đây để khớp với hệ thống của mình:

DB_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/YOUR_DATABASE_NAME
SECRET_KEY=your_secret_key_here


Chi tiết các thông số:

DB_URL: Địa chỉ kết nối đến MySQL. Thay YOUR_PASSWORD bằng mật khẩu của bạn và YOUR_DATABASE_NAME bằng tên database chứa bảng laptop.

SECRET_KEY: Đây là chìa khóa dùng để mã hóa session và bảo mật ứng dụng.

Trong quá trình phát triển, bạn có thể đặt một chuỗi ký tự bất kỳ.

Để tạo một khóa an toàn, bạn có thể chạy lệnh này trong terminal và copy kết quả vào file .env:

python -c "import os; print(os.urandom(24).hex())"


4. Chuẩn bị dữ liệu hình ảnh và Training

Dự án sử dụng cơ sở dữ liệu vector để tìm kiếm. Bạn cần chạy tệp train để tạo ra các chỉ mục (index) cần thiết.

Đảm bảo các hình ảnh pc đã được đặt trong thư mục app/static/pc/.

Chạy lệnh sau để tạo file faiss_index.bin, embedding_model.h5 và image_embeddings.db:

python app/static/train.py


5. Chạy ứng dụng

Sau khi đã hoàn tất các bước trên, khởi động Server Flask bằng lệnh:

python run.py


Ứng dụng sẽ mặc định chạy tại địa chỉ: http://localhost:5000.

6. Xử lý lỗi thường gặp (Troubleshooting)

Lỗi: Access denied for user 'username'@'localhost'

Nguyên nhân: Sai thông tin đăng nhập MySQL hoặc chưa cập nhật file .env.

Khắc phục: Kiểm tra lại DB_URL trong .env. Đảm bảo tên User, Mật khẩu và Tên Database là chính xác.

Lỗi: 'cryptography' package is required...

Nguyên nhân: MySQL sử dụng cơ chế xác thực mới.

Khắc phục: Chạy lệnh pip install cryptography.

Lỗi: No training configuration found...

Cảnh báo này của TensorFlow là bình thường khi tải mô hình chỉ để dự đoán, không ảnh hưởng đến ứng dụng.