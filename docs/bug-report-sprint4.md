# Bug Report — Sprint 4 (US24)

- **Người kiểm thử:** TV6 (Nguyễn Thị Cẩm Tú)
- **Nhánh:** `test/us24-sprint4`
- **Môi trường:** Chrome Desktop & DevTools Mobile (`375px`, `430px`) trên `studypacing.onrender.com` và local `127.0.0.1:8000`

## BUG-01: Cấu hình âm thanh bị reset sau khi reload (F5)
- **Mức độ:** Trung bình (liên quan lưu cấu hình âm thanh theo AC1/AC2)
- **Các bước tái hiện:**
  1. Mở giao diện StudyPacing, thay đổi âm lượng hoặc cấu hình âm thanh.
  2. Nhấn **F5** tải lại trang.
- **Thực tế:** Cấu hình âm thanh quay về mặc định, không giữ lại giá trị đã chỉnh.
- **Kỳ vọng:** Cấu hình âm thanh được lưu và khôi phục đúng sau khi reload.

## Ghi chú quan sát (không xếp bug chặn)
- **Nút "Ghi chú nhanh" trên màn hẹp (375px):** Ở khung thấp (`375 × 545`), nút nổi hơi chạm/đè nhẹ phần nhãn trạng thái dưới đồng hồ; trên `430px` thoáng hơn.
- **Console warning PWA / meta:** Cảnh báo `apple-mobile-web-app-capable` deprecated và `beforeinstallpromptevent` chưa gọi `prompt()`.
- **Log 404 file `.mp3`:** Từng xuất hiện ở lần kiểm tra trước nhưng thực tế âm thanh vẫn phát bình thường.
