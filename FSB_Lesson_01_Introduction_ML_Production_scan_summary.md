# Báo cáo scan PowerPoint

**File được kiểm tra:** `FSB_Lesson_01_Introduction_ML_Production.pptx`

## Tổng quan

- **Số slide:** 42
- **Tổng số shape:** 533
- **Text box:** 511
- **Số từ:** 1.823
- **Hình ảnh:** Không có
- **Slide không có title rõ ràng:** 20
- **Font sử dụng:**
  - Arial: 407 lần
  - Theme font `+mj-lt`: 19 lần
  - Noto Sans: 8 lần
  - Open Sans: 3 lần

## Kết quả kỹ thuật

- **Validation PPTX:** Đạt, không phát hiện lỗi cấu trúc XML.
- **Lỗi định dạng phát hiện:** 70 lỗi text overflow.
- Các lỗi xuất hiện trên nhiều slide, từ slide 2 đến slide 41.
- Slide 24 và slide 39 có nhiều shape bị cảnh báo overflow.
- Một số shape có chiều cao nhỏ hơn chiều cao chữ cộng phần margin, vì vậy text có thể bị cắt hoặc hiển thị không đầy đủ.
- Một số tiêu đề có ký tự xuống dòng/control character bất thường, hiển thị như `\u000b` hoặc `\v`, ví dụ ở slide 1, 4 và 9.

## Nội dung chính của deck

1. Giới thiệu ML trong production.
2. Phân biệt ML model và ML-enabled system.
3. Các thành phần của hệ thống ML production.
4. Vòng đời ML production.
5. Case study Netflix.
6. Khung quyết định khi nào nên sử dụng ML.
7. Case study Knight Capital.
8. Vai trò của Data Scientist, ML Engineer và Data Engineer.
9. Các nguyên tắc software engineering cho ML.
10. Reading assignment và references.

## Nội dung cần rà soát

- Các số liệu trong phần Netflix ở slide 19–24 nên được kiểm chứng lại với nguồn gốc đáng tin cậy.
- Slide 39 ghi nhận định **“87% of ML projects fail to reach production”** nhưng chưa có nguồn cụ thể ngay trên slide.
- Slide 16 nêu **“Data Scientists spend 80% of time on data preparation”**; nên bổ sung hoặc kiểm tra nguồn.
- Slide 14 nêu **“70–80% of effort goes into maintenance after initial deployment”**; nên bổ sung nguồn hoặc làm rõ phạm vi của nhận định.
- Slide 41 có references nhưng một số nguồn là nguồn thứ cấp; nên ưu tiên tài liệu chính thức hoặc nghiên cứu gốc.

## Vấn đề trình bày

- Deck không có hình ảnh hoặc biểu đồ, nên các slide chứa nhiều số liệu và bullet có thể bị nặng chữ.
- Một số slide không có title rõ ràng, gây khó khăn khi điều hướng trong outline.
- Một số slide sử dụng font rất nhỏ, đặc biệt ở các slide case study và slide tổng hợp.
- Cần thống nhất font giữa Arial, Noto Sans, Open Sans và theme font nếu không có lý do thiết kế cụ thể.

## Ưu tiên khắc phục

1. Sửa 70 lỗi text overflow, bắt đầu với slide 24 và slide 39.
2. Tăng chiều cao text box hoặc giảm nội dung/font size một cách có kiểm soát.
3. Xóa hoặc thay thế các ký tự control character trong tiêu đề.
4. Kiểm tra và bổ sung nguồn cho các số liệu quan trọng.
5. Bổ sung biểu đồ/hình minh họa cho các slide có nhiều số liệu.
6. Đặt title rõ ràng cho các slide đang không có title trong outline.
7. Chạy lại `officecli view ... issues` và `officecli validate` sau khi chỉnh sửa.

## Kết luận

File PPTX có cấu trúc hợp lệ và không có lỗi XML, nhưng còn nhiều vấn đề về bố cục hiển thị. Ưu tiên lớn nhất là xử lý các lỗi text overflow và xác minh nguồn của các số liệu trước khi sử dụng deck để trình bày.