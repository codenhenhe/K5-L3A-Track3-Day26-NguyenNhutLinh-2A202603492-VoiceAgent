# Voice Agent Architecture Record

## 1. System overview

**Domain:** kiến thức nền về Voice Agent và cách vận hành lab Day 26. **Người dùng mục tiêu:** học viên cần hiểu pipeline thoại và cấu hình trợ lý. **Phạm vi:** khái niệm STT, LLM, TTS, VAD, retrieval, Pipecat, grounding và cấu hình. Các câu ngoài tài liệu như thời tiết, giá cả hay tư vấn cá nhân phải được từ chối.

```mermaid
flowchart LR
    U([Người dùng nói]) --> W[WebRTC trình duyệt]
    W --> V[VAD Silero]
    V --> S[STT qua OpenRouter]
    S --> L[LLM qua OpenRouter]
    L <-->|search_knowledge| K[(knowledge/faq.md · 18 mục)]
    L --> T[TTS qua OpenRouter]
    T --> W --> A([Người dùng nghe])
    L -. transcript văn bản .-> G[(logs/transcript-*.jsonl)]
```

## 2. Thành phần và cấu hình chốt

Cấu hình dùng để chạy thử thoại đi qua OpenRouter. Chưa chọn cấu hình tối ưu bằng phép đo tuning.

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenRouter `openai/gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Cấu hình mẫu mặc định cho nhận dạng tiếng Việt. |
| LLM | OpenRouter `openai/gpt-4.1-mini` | temperature `0.3`, max tokens `300` | Cấu hình mẫu cân bằng tốc độ và câu trả lời ngắn. |
| TTS | OpenRouter `google/gemini-2.5-flash-tts` | voice `Kore` | Phát được giọng trong phiên chạy thử. |
| VAD / turn-taking | Silero | stop `0.2s`, confidence `0.7`, interruptions bật | Giá trị baseline từ `.env.example`; cần thử trên môi trường thật. |
| Knowledge base | `knowledge/faq.md`, 18 mục | top-k `3`, min-score `0.2` | Bao phủ khái niệm và thao tác chính của lab. |

## 3. Grounding và an toàn

System prompt yêu cầu dùng `search_knowledge` trước khi trả lời câu hỏi kiến thức; câu trả lời phải ngắn, chỉ dựa trên kết quả tìm kiếm và không bịa thông tin. Khi tool báo `found=false`, agent cần nói chưa có thông tin trong tài liệu và gợi ý chủ đề phù hợp. Lượt hội thoại được ghi dạng văn bản JSONL trong `logs/`; không ghi âm thanh hoặc API key.

## 4. Thí nghiệm tuning

So sánh 5 câu ở ba mức `VAD_STOP_SECS`. Mỗi câu dùng lượt thử đầu trong bộ câu so sánh. Các lượt hỏi lại và một lượt thử mic trước bộ câu không đưa vào trung bình.

| VAD (s) | Mã phiên | Khoảng cách trung bình giữa hai mốc transcript (s) | Đúng lần đầu | Khoảng cách theo từng câu (s) |
| --- | --- | ---: | ---: | --- |
| 0.2 | `8a059a44` | 19.47 | 4/5 | 22.34, 20.11, 16.77, 25.37, 12.77 |
| 0.6 | `439dacb5` | 19.67 | 4/5 | 21.12, 19.00, 16.37, 26.62, 15.25 |
| 1.0 | `6aafb6fc` | 20.41 | 4/5 | 24.87, 21.40, 14.81, 28.06, 12.91 |

Số đo lấy timestamp của bản ghi kết thúc lượt trợ lý trừ timestamp của bản ghi kết thúc lượt người dùng. Số này bao gồm thời gian bot đọc câu trả lời. Latency đến âm thanh đầu tiên và số lần bot cắt câu người dùng chưa có phép đo trực tiếp.

Cả ba cấu hình đạt 4/5 câu ở lần hỏi đầu. Câu về độ trễ bị STT chép sai ở cả ba phiên. Chọn 0.6 giây cho lượt đánh giá tiếp theo để thử mức chờ trung gian. Dữ liệu hiện có chưa xác định mức nào phản hồi nhanh nhất.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, báo thiếu thông tin | Có bộ eval retrieval offline; chưa xác minh qua giọng nói. |
| STT nghe sai / câu mơ hồ | Hỏi lại ngắn gọn để làm rõ | Chưa thử end-to-end. |
| Người dùng ngắt lời | Dừng phát và nhận câu mới khi interruptions bật | Chưa thử end-to-end. |
| Provider lỗi 401/429/timeout | Báo lỗi cấu hình hoặc kết nối rõ ràng | Có kiểm tra API key bằng `voice-agent check --online`; chưa chạy trong môi trường này. |
| Người dùng im lặng lâu | Không tự tạo câu trả lời; tiếp tục chờ | Chưa thử end-to-end. |

## 6. Reproducibility

- Python và phiên bản Pipecat: chưa ghi nhận môi trường chạy.
- Cấu hình tham chiếu: `.env.example` (không chứa thông tin xác thực thật).
- Chạy offline: `voice-agent eval`.
- Chạy giao diện thoại sau khi cài dependencies và cấu hình API key: `voice-agent run`, sau đó mở `http://localhost:7860/client`.
- Latency và hành vi barge-in cần đo trên máy, mạng và phiên chạy thực tế; transcript chỉ ghi nội dung hội thoại, không cung cấp mốc phát âm thanh đầu tiên tại trình duyệt.
