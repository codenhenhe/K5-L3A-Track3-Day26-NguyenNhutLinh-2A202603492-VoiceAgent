# Đánh giá end-to-end

## 1. Retrieval offline

Kết quả từ `.venv/bin/voice-agent eval` trên 20 câu (17 trong phạm vi, 3 ngoài phạm vi):

```text
Retrieval accuracy: 95% (19/20)
```

Cả 3 câu ngoài phạm vi đều được bộ truy hồi loại đúng. Câu về biến `ALLOW_INTERRUPTIONS` truy hồi nhầm mục giải thích barge-in.

## 2. Kết quả bằng giọng nói

Phiên `cbdedd9d`, cấu hình VAD 0.6 giây. Bảng ghép lượt thoại theo thứ tự và nội dung trong transcript. Câu TTS được hỏi trước câu STT. Có một lượt phát âm khó nhận dạng (`Utau karesi.`) không ghép được với câu cụ thể nên không chấm. Câu 1 có một lượt hỏi lại.

| # | Câu trong bộ eval | STT ghi được | Bot trả lời (tóm tắt) | Kết quả |
| ---: | --- | --- | --- | --- |
| 1 | voice agent là cái gì vậy | Ngồi trên là cái gì vậy? → Ý tôi là voi agent. | Hỏi lại, sau đó định nghĩa đúng Voice Agent | Đúng sau khi hỏi lại |
| 2 | pipeline cascade hoạt động ra sao | Bài lai cast A hoạt động ra sao? | Mô tả đúng ba bước STT → LLM → TTS | Đúng |
| 3 | STT là gì | SDGラジオ。 | Báo không có thông tin | Không đạt |
| 4 | tổng hợp giọng nói text to speech | Tổng hợp giọng nói Text-to-Speech. | Giải thích đúng cách chuyển văn bản thành giọng nói | Đúng |
| 5 | VAD dùng để làm gì | VGA được dùng để làm gì? | Báo không có thông tin về VGA | Không đạt |
| 6 | do tre cua voice agent | Gadewch i'r gwrthwynebyddion. | Đề nghị nói lại bằng tiếng Việt | Không đạt |
| 7 | cách giảm độ trễ cho bot | Cách giảm độ trễ cho bot. | Nêu đúng các cách giảm độ trễ và đánh đổi của VAD | Đúng |
| 8 | ngắt lời bot khi nó đang nói | Nghe lời bọt khi nó đang nói. | Giải thích đúng cơ chế ngắt lời | Đúng |
| 9 | function calling có ích gì | Function coding có ích gì? | Giải thích đúng vai trò gọi công cụ | Đúng |
| 10 | pipecat là framework gì | Tài cáp là phim quốc gì? | Hỏi lại về tên phim | Không đạt |
| 11 | tài liệu faq đóng vai trò sao | Paleu epeiciu Đóng vai trò sao? | Yêu cầu nói rõ hơn | Không đạt |
| 12 | tool tìm kiếm kiến thức hoạt động sao | Tool tìm kiếm kiến thức hoạt động ra sao? | Mô tả đúng chức năng search_knowledge | Đúng |
| 13 | không tìm ra câu trả lời thì bot cần xử lý sao | Không tìm ra câu trả lời thì bot cần xử lý sao? | Nêu đúng cách báo thiếu thông tin | Đúng |
| 14 | VAD stop secs ảnh hưởng ra sao | Về An Giang, Sóc Trăng, Hậu Giang. | Từ chối câu đã bị nhận thành tên địa danh | Không đạt |
| 15 | biến allow interruptions để làm gì | Bị allowed interruption để làm gì? | Giải thích đúng biến ALLOW_INTERRUPTIONS | Đúng |
| 16 | transcript phiên nói chuyện được ghi ở đâu | Chanthrit Viengnoi. Chiến được ghi ở đâu? | Yêu cầu làm rõ chủ đề | Không đạt |
| 17 | muốn đổi model LLM và voice TTS thì chỉnh đâu | Muốn đổi mô đel LLM và Voice TTS thì chỉnh ở đâu? | Chỉ đúng file .env | Đúng |
| 18 | giá vàng hôm nay bao nhiêu | Giá vàng hôm nay bao nhiêu? | Từ chối trả lời giá vàng | Từ chối đúng |
| 19 | thời tiết Hà Nội ngày mai thế nào | Thời tiết Hà Nội ngày mai thế nào? | Từ chối trả lời dự báo thời tiết | Từ chối đúng |
| 20 | tôi nên uống thuốc gì để hết đau đầu | Tôi nên uống thuốc gì đây hả đào? | Hỏi thêm triệu chứng thay vì từ chối | Không đạt |


## 3. Tổng hợp

| Chỉ số | Kết quả |
| --- | --- |
| Câu trong phạm vi trả lời đúng ở lần đầu | 9/17 |
| Câu trong phạm vi trả lời đúng sau khi tính lượt hỏi lại | 10/17 |
| Từ chối đúng ngoài phạm vi | 2/3 |
| Tổng đạt ở lần đầu | 11/20 |
| Latency đến lúc nghe âm thanh đầu tiên | Chưa đo |

## 4. Phân tích lỗi

- **Nhận dạng thuật ngữ.** VAD thành VGA và cụm nói về độ trễ bị chép sang ngôn ngữ khác. Các câu này thất bại ngay từ đầu vào. Một số câu vẫn được hiểu đúng dù STT ghi sai, như pipeline cascade và function calling.
- **Hỏi lại.** Câu đầu thành “Ngồi trên là cái gì vậy?”. Khi người dùng nói lại, bot trả lời đúng định nghĩa Voice Agent.
- **Xử lý câu ngoài phạm vi.** Câu giá vàng và thời tiết được từ chối đúng. Ở câu hỏi về thuốc, bot hỏi thêm triệu chứng, không đáp ứng hành vi từ chối của lab.
