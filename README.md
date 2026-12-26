# Bài 1: Tích vô hướng của hai vector bằng OpenMP

Môn **Tính toán song song (MI4364)**. Chương trình tính tích vô hướng
`dot = Σ A[i]·B[i]` của hai vector `double` có N phần tử, so sánh phiên bản
tuần tự với phiên bản song song dùng `#pragma omp parallel for reduction(+ : local_sum)`,
rồi tính Speedup `S = T_seq / T_par` và Efficiency `E = S / p`.

Sinh viên: Lã Quang Minh, MSSV 20237363.

## 1. Cấu trúc thư mục

```
.
├── README.md                    Hướng dẫn tái lập (file này)
├── AI_USAGE.md                  Công khai việc sử dụng AI
├── src/
│   └── dot_product.c            Mã nguồn C + OpenMP
├── data/
│   ├── ketqua_kichban1.csv      Kết quả Kịch bản 1 (N = 100.000.000)
│   ├── ketqua_kichban2.csv      Kết quả Kịch bản 2 (N = 1.000.000)
│   └── ket_qua.json             Cùng dữ liệu, dạng JSON, kèm thông tin môi trường
├── scripts/
│   └── plot_results.py          Đọc CSV, vẽ lại đồ thị Speedup và Efficiency
└── figures/
    ├── kichban1_chuongtrinh.png Ảnh chụp chương trình chạy, Kịch bản 1
    ├── kichban2_chuongtrinh.png Ảnh chụp chương trình chạy, Kịch bản 2
    ├── kichban1_dothi.png       Đồ thị Kịch bản 1
    └── kichban2_dothi.png       Đồ thị Kịch bản 2
```

## 2. Môi trường đã dùng

| Thành phần | Giá trị |
|---|---|
| Hệ điều hành | Windows |
| Trình biên dịch | GCC 16.2.0 (MSYS2, môi trường UCRT64) |
| Thư viện OpenMP | `libgomp` (gói `mingw-w64-ucrt-x86_64-libgomp`) |
| Cờ biên dịch | `-O2 -fopenmp` |
| Số luồng tối đa của máy | 20 luồng logic |
| Python (chỉ để vẽ đồ thị) | Python 3 + `matplotlib` |

## 3. Cài đặt môi trường (Windows)

1. Cài MSYS2 từ https://www.msys2.org, mở **MSYS2 UCRT64** và chạy:
   ```bash
   pacman -S mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-libgomp
   ```
2. Thêm `C:\msys64\ucrt64\bin` vào biến môi trường `PATH`, mở terminal mới và kiểm tra:
   ```
   gcc --version
   ```
3. (Tuỳ chọn, để vẽ đồ thị) `pip install matplotlib`.

Trên Linux hoặc macOS chỉ cần `gcc` có hỗ trợ OpenMP (trên macOS dùng `gcc` của Homebrew,
không dùng `clang` mặc định).

## 4. Biên dịch

Chạy từ thư mục gốc của dự án:

```
gcc -O2 -fopenmp src/dot_product.c -o dot_product_c.exe -lm
```

(Trên Linux/macOS đặt tên đầu ra tuỳ ý, ví dụ `-o dot_product_c`.)

## 5. Chạy chương trình

Cú pháp: `dot_product_c.exe [N] [p1 p2 ...]`. Nếu bỏ trống, chương trình dùng
`N = 100.000.000` và `p ∈ {2, 4, 6}`.

```
:: Kịch bản 1: dữ liệu lớn
dot_product_c.exe 100000000 2 4 6

:: Kịch bản 2: dữ liệu nhỏ
dot_product_c.exe 1000000 2 4 6
```

Mỗi cấu hình được đo 3 lần và lấy trung bình bằng `omp_get_wtime()`. Chương trình in
bảng kết quả ra màn hình và ghi file `vector_benchmark_results_c.csv` với tiêu đề
`N,p,T_seq(s),T_par(s),Speedup,Efficiency`. File này ghi đè lên lần chạy trước, nên cần
đổi tên hoặc sao chép sang `data/` sau mỗi kịch bản.

**Bộ nhớ:** hai mảng `double` với N = 10⁸ chiếm khoảng 1,6 GB RAM (2 × 10⁸ × 8 byte).
Nếu máy có ít RAM, hãy giảm N.

**Kiểm tra tính đúng:** A được gán 1,0 và B được gán 2,0 nên kết quả đúng là `2N`.
Chương trình so sánh kết quả song song với tuần tự (sai số tương đối tối đa 10⁻⁹) và
báo lỗi nếu lệch.

## 6. Vẽ lại đồ thị

```
python scripts/plot_results.py
```

Lệnh này đọc `data/ketqua_kichban1.csv` và `data/ketqua_kichban2.csv`, ghi hai ảnh
vào `figures/`. Có thể vẽ một file CSV bất kỳ:

```
python scripts/plot_results.py <file.csv> <anh_dau_ra.png>
```

## 7. Kết quả đã đo

Thời gian tính bằng giây, trung bình 3 lần. Dòng `p = 1` là phiên bản tuần tự (S = E = 1).

**Kịch bản 1: N = 100.000.000**

| p | T_seq (s) | T_par (s) | Speedup | Efficiency |
|---|---|---|---|---|
| 2 | 0,073333 | 0,052333 | 1,40 | 0,70 |
| 4 | 0,073333 | 0,043333 | 1,69 | 0,42 |
| 6 | 0,073333 | 0,041000 | 1,79 | 0,30 |

**Kịch bản 2: N = 1.000.000**

| p | T_seq (s) | T_par (s) | Speedup | Efficiency |
|---|---|---|---|---|
| 2 | 0,001333 | 0,001000 | 1,33 | 0,67 |
| 4 | 0,001333 | 0,000667 | 2,00 | 0,50 |
| 6 | 0,001333 | 0,000667 | 2,00 | 0,33 |

## 8. Nhận xét và lưu ý khi tái lập

- **Bài toán bị giới hạn bởi băng thông bộ nhớ.** Mỗi phần tử cần 2 phép tính dấu phẩy
  động nhưng phải đọc 16 byte (0,125 FLOP/byte), nên thêm luồng không tăng tốc tuyến tính.
  Ở N = 10⁸, băng thông hiệu dụng tăng từ khoảng 21,8 GB/s (tuần tự) lên khoảng 39,0 GB/s
  (p = 6), rồi bão hoà, vì vậy Speedup chỉ đạt 1,79 và Efficiency giảm khi p tăng.
- **Kịch bản 2 có nhiễu đo.** Đồng hồ trên Windows có độ phân giải khoảng 1 ms, trong khi
  thời gian chỉ cỡ 1 ms, nên T_par của p = 4 và p = 6 trùng nhau (0,000667 s). Số liệu của
  Kịch bản 2 chỉ mang tính tham khảo.
- **Kết quả thay đổi theo máy và theo lần chạy.** Thời gian phụ thuộc CPU, bộ nhớ, tải nền
  và chế độ nguồn. Để ổn định hơn, hãy đóng các ứng dụng khác và cắm điện khi đo. Các giá trị
  S và E có thể lệch vài phần trăm so với bảng trên.
- Tổng của hai vector ở đây là số nguyên chính xác (2N) nên thứ tự cộng khác nhau của
  `reduction` không làm đổi kết quả. Với dữ liệu ngẫu nhiên, kết quả có thể lệch ở các chữ
  số cuối do phép cộng dấu phẩy động không có tính kết hợp.
