# Câu 02 · Giấu tin trong video, văn bản và âm thanh

**Lương Gia Huy · 2380600831**

Thực hành bảo mật nâng cao · Lab 05 · Mục 5.6

## 1. Mục tiêu và tiêu chí đánh giá

Bài 5.5.4 dùng ảnh làm vật mang tin. Khi chuyển sang phương tiện khác, cần xác định phần dữ liệu có thể thay đổi mà người xem hoặc người nghe khó nhận thấy. Ba tiêu chí chính là **sức chứa** (bao nhiêu dữ liệu có thể nhúng), **chất lượng cảm nhận** (mức độ thay đổi so với bản gốc) và **độ bền** (khả năng đọc lại sau các thao tác xử lý). Tăng sức chứa có thể làm thay đổi hình ảnh hoặc âm thanh rõ hơn [1, 2].

Giấu tin nhằm che sự hiện diện của thông điệp. Trong bài ảnh, bất kỳ ai biết quy ước đọc các bit RGB và dấu kết thúc đều có thể lấy lại văn bản. Do đó, chỉ giấu tin chưa đủ để bảo đảm tính bí mật của nội dung.

## 2. Video

Video có nhiều khung hình liên tiếp. Với video thô, có thể xem từng khung như một ảnh và thay đổi bit ít quan trọng nhất (LSB) của một số thành phần màu. Một hướng khác làm việc trên các hệ số biến đổi hoặc thông tin chuyển động trong quá trình nén video [1, 2].

**Ví dụ.** Khi gắn mã nhận diện vào video bài giảng, việc chọn vị trí nhúng phụ thuộc vào bản video sẽ được sử dụng. Nếu bản ghi được cắt bỏ đoạn đầu thì thông tin chỉ nằm trong đoạn đó cũng biến mất. Nếu nền tảng giảm độ phân giải hoặc nén lại video, các giá trị điểm ảnh có thể thay đổi. Cách đọc LSB của bài ảnh vì vậy khó duy trì kết quả trên các phiên bản đã xử lý.

## 3. Văn bản

Có hai nhóm dễ quan sát. Nhóm dựa trên định dạng dùng sự khác nhau ở khoảng trắng hoặc cách trình bày. Nhóm ngôn ngữ dựa trên việc lựa chọn từ hoặc cấu trúc câu có nghĩa gần nhau [3, 4].

**Ví dụ.** Hai cách viết “bắt đầu” và “khởi đầu” có thể được gán hai giá trị khác nhau trong một ngữ cảnh phù hợp. Tuy nhiên, thay từ một cách máy móc có thể khiến câu thiếu tự nhiên. Trình soạn thảo tự gộp khoảng trắng sẽ làm mất thông tin dựa vào định dạng. Biên tập lại hoặc dịch văn bản có thể thay đổi phương án lựa chọn từ.

## 4. Âm thanh

Trong âm thanh PCM, mỗi mẫu thể hiện một giá trị biên độ. Tương tự kênh màu của ảnh, thay đổi bit thấp nhất của giá trị mẫu chỉ làm thay đổi biên độ rất nhỏ. Các nghiên cứu về giấu tin âm thanh có khảo sát phương pháp thay LSB, trong đó WAV chứa PCM là một ví dụ phù hợp để minh họa [5, 6].

**Ví dụ tính sức chứa.** Một đoạn PCM đơn kênh dài 10 giây, tần số lấy mẫu 44.100 Hz, có 441.000 mẫu. Nếu dùng một bit trên mỗi mẫu thì sức chứa lý thuyết đạt 441.000 bit, tương đương 55.125 byte trước khi trừ dữ liệu mô tả. Khi chuyển sang MP3 hoặc thay đổi tần số lấy mẫu, giá trị từng mẫu có thể khác ban đầu và thông điệp có thể không còn nguyên vẹn.

## 5. So sánh và đề xuất kiểm tra

| Vật mang tin | Thành phần có thể thay đổi | Phép thử nên thực hiện | Kết quả cần quan sát |
|---|---|---|---|
| Ảnh | Bit thấp của RGB | Lưu PNG rồi thử nén lại JPEG | Văn bản đọc lại có khớp từng byte UTF-8? |
| Video | Điểm ảnh, hệ số biến đổi, chuyển động | Cắt đoạn, giảm độ phân giải | Đoạn nào còn khôi phục được thông tin? |
| Văn bản | Khoảng trắng, lựa chọn từ | Sao chép, chuẩn hóa định dạng, biên tập | Còn giữ được dấu hiệu ban đầu không? |
| Âm thanh | Bit thấp của mẫu PCM | Chuyển định dạng hoặc lấy mẫu lại | Có bao nhiêu bit sai và có nghe thấy khác biệt? |

Để so sánh công bằng, dùng cùng một thông điệp, giữ bản gốc và kiểm tra ngay sau khi nhúng trước khi thử từng phép biến đổi. Ghi số byte đã nhúng, số bit sai trên tổng số bit đối chiếu và nhận xét về chất lượng. Nếu không trích được thông điệp thì ghi riêng trường hợp thất bại. Các phép thử với ba phương tiện mở rộng là đề xuất nghiên cứu, chưa phải số liệu thực nghiệm.

**Kết luận.** Với mục tiêu minh họa tại lớp, PCM gần với bài ảnh nhất vì có thể đối chiếu mẫu âm thanh với kênh màu. Video cho nhiều vị trí nhúng nhưng phụ thuộc cách mã hóa và xử lý khung hình. Văn bản có ít thay đổi tự nhiên hơn và dễ bị ảnh hưởng khi người khác chỉnh sửa.

## Tài liệu tham khảo

1. Kunhoth và cộng sự (2023). [Video steganography: recent advances and challenges](https://link.springer.com/article/10.1007/s11042-023-14844-w). Multimedia Tools and Applications.
2. [Video steganography: A review](https://doi.org/10.1016/j.neucom.2018.09.091). Neurocomputing, tập 335, 2019, tr. 238–250.
3. [A Review on Text Steganography Techniques](https://www.mdpi.com/2227-7390/9/21/2829). Mathematics, 2021.
4. [Text based steganography](https://www.inderscience.com/info/inarticle.php?artid=88700). International Journal of Information Privacy, Security and Integrity, 2017.
5. [Digital audio steganography: Systematic review, classification, and analysis of the current state of the art](https://www.sciencedirect.com/science/article/pii/S1574013720304160).
6. [A Novel Steganography Approach for Audio Files](https://link.springer.com/article/10.1007/s42979-020-0080-2). SN Computer Science, 2020.
