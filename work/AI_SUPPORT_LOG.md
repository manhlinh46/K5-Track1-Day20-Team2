# AI Support Log

| Chặng | Dùng AI để làm gì (công cụ, model) | AI sai, hời hợt hoặc bỏ sót ở đâu | Chúng tôi tự sửa hay tự quyết lại điều gì |
|---|---|---|---|
| 1 | Claude Code (Claude Opus 5.5): đọc đề và từ điển data, viết script Python (thư viện chuẩn) trong `work/analysis/` để xem nhịp theo ngày, giờ, tuần, theo nhóm lớp, và kiểm các chỗ dấu vết có thể nói sai; soạn nháp bản đồ dấu vết, Core Action Card, kết luận nhịp | Bản đầu của script dùng pandas, nhưng máy bị chính sách Application Control chặn DLL nên phải viết lại. Các số ở Chặng 1 tính trên data **chưa lọc** test/UAT. "Ngày đỉnh" của mỗi bài là cách suy ra ngày học từ hành vi, không phải lịch lớp thật | _TODO: nhóm kiểm lại các số chính (đỉnh 9h, 59% người×tuần chỉ 1 ngày, 15% mở bài trước ngày đỉnh) và tự viết phần dùng thử app và ảnh Snoop_ |
