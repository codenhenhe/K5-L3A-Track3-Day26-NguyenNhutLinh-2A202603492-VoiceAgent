# Kiến thức nền — Voice Agent

Phạm vi tài liệu này là khái niệm, thành phần và cách vận hành voice agent hỏi đáp trong lab Day 26. Câu hỏi ngoài phạm vi cần được từ chối lịch sự.

## Voice agent là gì?
Voice agent là hệ thống trò chuyện bằng giọng nói: nghe người dùng nói, hiểu ý định, có thể gọi công cụ để lấy thông tin, rồi trả lời lại bằng giọng nói theo thời gian thực.

## Pipeline cascade STT LLM TTS hoạt động như thế nào?
Pipeline cascade gồm ba bước nối tiếp. Speech-to-Text chuyển giọng nói thành văn bản, mô hình ngôn ngữ LLM đọc văn bản và tạo câu trả lời, sau đó Text-to-Speech đọc câu trả lời thành giọng nói. Ưu điểm là dễ thay từng thành phần và dễ debug.

## Speech-to-Text STT là gì?
Speech-to-Text, hay nhận dạng giọng nói, là mô hình chuyển âm thanh thành văn bản. Ví dụ Whisper, GPT-4o Transcribe hoặc Deepgram Nova. Chất lượng STT ảnh hưởng trực tiếp tới việc agent hiểu đúng câu hỏi.

## Text-to-Speech TTS là gì?
Text-to-Speech là mô hình tổng hợp giọng nói từ văn bản. Có thể chỉnh giọng đọc, tốc độ và phong cách. TTS dạng streaming giúp phát âm thanh ngay khi có câu đầu tiên, giảm thời gian chờ.

## VAD phát hiện giọng nói là gì?
VAD, viết tắt của Voice Activity Detection, xác định lúc nào người dùng đang nói và lúc nào im lặng. Dự án này dùng Silero VAD. Tham số stop secs quyết định im lặng bao lâu thì coi là người dùng đã nói xong.

## Độ trễ latency trong voice agent là gì?
Độ trễ là khoảng thời gian từ lúc người dùng ngừng nói đến lúc nghe được âm thanh đầu tiên của bot. Hội thoại tự nhiên cần độ trễ thấp. Độ trễ gồm thời gian chờ VAD, STT, thời gian ra token đầu tiên của LLM và thời gian ra âm thanh đầu tiên của TTS.

## Làm sao để giảm độ trễ?
Có thể giảm stop secs của VAD, chọn model LLM nhỏ và nhanh, giới hạn số token trả lời, dùng TTS streaming và đặt server gần người dùng. Đổi lại, stop secs quá nhỏ sẽ dễ cắt ngang khi người dùng ngập ngừng.

## Barge-in hay ngắt lời là gì?
Barge-in là khả năng người dùng nói chen ngang khi bot đang nói. Khi phát hiện người dùng nói, bot dừng phát âm thanh và lắng nghe câu mới. Trong dự án này bật tắt bằng biến ALLOW_INTERRUPTIONS.

## Function calling giúp gì cho voice agent?
Function calling cho phép LLM gọi công cụ như tra cứu tài liệu, kiểm tra đơn hàng hay đặt lịch. Nhờ vậy câu trả lời dựa trên dữ liệu thật thay vì mô hình tự đoán, giảm hiện tượng bịa thông tin.

## Pipecat là gì?
Pipecat là framework mã nguồn mở bằng Python để xây dựng voice agent thời gian thực. Pipecat ghép các thành phần như transport, STT, LLM, TTS thành một pipeline và hỗ trợ nhiều nhà cung cấp dịch vụ khác nhau.

## Knowledge base có vai trò gì?
Knowledge base là tài liệu nguồn mà agent được phép dùng để trả lời câu hỏi thuộc domain. Trong lab, dữ liệu nằm ở knowledge/faq.md và mỗi mục có một heading câu hỏi cùng phần trả lời.

## Tool search_knowledge làm gì?
search_knowledge tìm các mục liên quan trong knowledge base theo nội dung câu hỏi và trả về kết quả cùng điểm phù hợp. LLM dùng kết quả này làm căn cứ trả lời, thay vì tự suy diễn kiến thức ngoài tài liệu.

## Xử lý câu hỏi không tìm thấy thông tin trong tài liệu
Khi search_knowledge không tìm ra câu trả lời đủ liên quan, agent cần nói rõ tài liệu hiện chưa có thông tin và có thể gợi ý người dùng hỏi chủ đề nằm trong phạm vi. Agent không được bịa đáp án.

## VAD_STOP_SECS ảnh hưởng thế nào đến hội thoại?
VAD_STOP_SECS là khoảng im lặng cần chờ trước khi xác định người dùng đã nói xong. Giá trị thấp giúp phản hồi sớm nhưng có thể cắt câu khi người dùng ngập ngừng; giá trị cao giảm cắt câu nhưng làm tăng thời gian chờ.

## Cấu hình cho phép ngắt lời bằng ALLOW_INTERRUPTIONS
ALLOW_INTERRUPTIONS điều khiển việc có cho người dùng ngắt lời khi bot đang phát giọng nói hay không. Bật cho phép bot dừng để nghe câu mới; tắt sẽ tránh tiếng loa vọng làm kích hoạt nhầm nhưng người dùng khó chen ngang.

## Transcript của phiên voice agent được lưu thế nào?
Ứng dụng ghi transcript dạng JSONL theo từng phiên trong thư mục logs, gồm nội dung hội thoại dạng văn bản. Pipeline không cần lưu âm thanh người dùng vào transcript.

## Đổi model LLM và voice TTS ở đâu?
Các lựa chọn provider, model LLM, voice TTS và tham số vận hành được khai báo trong file .env. Có thể đổi cấu hình mà không sửa mã nguồn, miễn provider tương ứng có API key hợp lệ và giá trị cấu hình được hỗ trợ.

## Phạm vi tài liệu của trợ lý lab gồm những gì?
Trợ lý chỉ trả lời tài liệu về voice agent và lab Day 26. Các câu hỏi như dự báo thời tiết, giá cả thị trường, tư vấn y tế hoặc thông tin cá nhân không nằm trong tài liệu và cần được từ chối.
