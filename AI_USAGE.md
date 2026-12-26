# Nhật ký sử dụng AI

Bài 1: Tích vô hướng của hai vector bằng OpenMP (môn Tính toán song song, MI4364).

Sinh viên thực hiện: Lã Quang Minh, MSSV 20237363.

AI được dùng cho hai mục đích: **hỗ trợ viết mã (code)** và **hỗ trợ đọc hiểu tài liệu**. Toàn bộ số liệu thực nghiệm do sinh viên tự chạy chương trình trên máy của mình. Các mục có dấu `[điền]` là thông tin sinh viên cần tự điền cho đúng.

### 1. Đọc hiểu tài liệu yêu cầu và chọn ngôn ngữ cài đặt

- **Thời gian** — 7/12/2026.
- **Người sử dụng** — Lã Quang Minh (MSSV 20237363).
- **Công cụ/mô hình** — Claude (Anthropic).
- **Mục đích** — Đọc hiểu tài liệu yêu cầu của Bài 1 (tích vô hướng bằng OpenMP), xác định phạm vi cần làm và chọn ngôn ngữ cài đặt.
- **Prompt hoặc tóm tắt prompt** — Hỏi Python có tính toán song song được không, và Bài 1 có thể làm bằng Python hay không.
- **Kết quả** — AI giải thích Python song song được nhưng bị giới hạn bởi GIL (các hướng thay thế: `multiprocessing`, Numba, NumPy/BLAS, `mpi4py`), và tóm tắt yêu cầu cốt lõi của Bài 1: tính tích vô hướng với `reduction`, hai kịch bản kích thước dữ liệu, đo Speedup và Efficiency.
- **Phần đã sử dụng** — Chỉ phần tóm tắt yêu cầu và nhận định về GIL để quyết định cách làm.
- **Chỉnh sửa của sinh viên** — Sinh viên quyết định dùng ngôn ngữ C với OpenMP để đúng với yêu cầu môn học, thay vì Python hoặc C++.
- **Kiểm chứng** — Đối chiếu nội dung tóm tắt với yêu cầu trong tài liệu của Bài 1.
- **Commit/issue liên quan** — Không có.

### 2. Cài đặt môi trường biên dịch OpenMP trên Windows

- **Thời gian** — 7/12/2026.
- **Người sử dụng** — Lã Quang Minh (MSSV 20237363).
- **Công cụ/mô hình** — Claude (Anthropic); MSYS2 UCRT64 với GCC 16.2.0.
- **Mục đích** — Kiểm tra và cài đặt trình biên dịch có hỗ trợ OpenMP trên máy cá nhân.
- **Prompt hoặc tóm tắt prompt** — Hỏi cách kiểm tra máy đã có trình biên dịch C/C++ chưa; gửi ảnh chụp lỗi `g++` không nhận diện được và lỗi `cannot find -lgomp` khi liên kết.
- **Kết quả** — AI hướng dẫn cài MSYS2, thêm `C:\msys64\ucrt64\bin` vào `PATH`, và cài thêm gói `mingw-w64-ucrt-x86_64-libgomp` để khắc phục lỗi thiếu thư viện OpenMP.
- **Phần đã sử dụng** — Toàn bộ các bước cài đặt sau khi sửa lỗi.
- **Chỉnh sửa của sinh viên** — Sinh viên tự thao tác cài đặt trên máy và báo lại kết quả từng bước.
- **Kiểm chứng** — Lệnh `gcc --version` in ra GCC 16.2.0; chương trình biên dịch và chạy được với cờ `-O2 -fopenmp`.
- **Commit/issue liên quan** — Không có.

### 3. Viết mã nguồn chương trình tích vô hướng

- **Thời gian** — `7/12/2026.
- **Người sử dụng** — Lã Quang Minh (MSSV 20237363).
- **Công cụ/mô hình** — Claude (Anthropic); GCC 16.2.0 (`-O2 -fopenmp`).
- **Mục đích** — Viết chương trình C cho Bài 1: bản tuần tự, bản song song dùng `#pragma omp parallel for reduction(+ : local_sum)`, đo thời gian và tính Speedup, Efficiency.
- **Prompt hoặc tóm tắt prompt** — Yêu cầu tạo các đoạn mã cần thiết cho Bài 1, sau đó yêu cầu chuyển sang ngôn ngữ C và hỏi có cần cài thêm gì không.
- **Kết quả** — AI viết `dot_product.c`: khởi tạo A = 1,0 và B = 2,0 (kết quả đúng là 2N), đo mỗi cấu hình 3 lần và lấy trung bình bằng `omp_get_wtime()`, so sánh kết quả song song với tuần tự (sai số tương đối tối đa 10⁻⁹), in bảng và ghi file CSV. AI cũng viết một bản C++ và một bản giao diện đồ họa (ImGui) trong quá trình thử nghiệm.
- **Phần đã sử dụng** — Chỉ bản C (`src/dot_product.c`). Bản C++ và bản đồ họa không dùng trong bài nộp.
- **Chỉnh sửa của sinh viên** — Sinh viên tự biên dịch và chạy trên máy của mình với `N = 100.000.000` và `N = 1.000.000`, `p = 2, 4, 6`, chụp ảnh kết quả.
- **Kiểm chứng** — Kết quả tích vô hướng bằng đúng 2N ở mọi cấu hình; chương trình tự kiểm tra sai số giữa bản tuần tự và song song; số liệu in ra màn hình khớp với file CSV.
- **Commit/issue liên quan** — Tải `dot_product.c` lên kho `HopTron0104/programming`, `[điền mã commit]`.

