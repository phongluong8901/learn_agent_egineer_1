import gradio as gr
from sidekick import Sidekick


async def setup():
    sidekick = Sidekick()
    await sidekick.setup()
    return sidekick


async def process_message(sidekick, message, success_criteria, history):
    results = await sidekick.run_superstep(message, success_criteria, history)
    return results, sidekick


async def reset():
    new_sidekick = Sidekick()
    await new_sidekick.setup()
    return "", "", None, new_sidekick


def free_resources(sidekick):
    print("Cleaning up")
    try:
        if sidekick:
            sidekick.cleanup()
    except Exception as e:
        print(f"Exception during cleanup: {e}")


with gr.Blocks(title="Sidekick", theme=gr.themes.Default(primary_hue="emerald")) as ui:
    gr.Markdown("## Sidekick Personal Co-Worker")
    sidekick = gr.State(delete_callback=free_resources)

    with gr.Row():
        chatbot = gr.Chatbot(label="Sidekick", height=300, type="messages")
    with gr.Group():
        with gr.Row():
            message = gr.Textbox(show_label=False, placeholder="Your request to the Sidekick")
        with gr.Row():
            success_criteria = gr.Textbox(
                show_label=False, placeholder="What are your success critiera?"
            )
    with gr.Row():
        reset_button = gr.Button("Reset", variant="stop")
        go_button = gr.Button("Go!", variant="primary")

    ui.load(setup, [], [sidekick])
    message.submit(
        process_message, [sidekick, message, success_criteria, chatbot], [chatbot, sidekick]
    )
    success_criteria.submit(
        process_message, [sidekick, message, success_criteria, chatbot], [chatbot, sidekick]
    )
    go_button.click(
        process_message, [sidekick, message, success_criteria, chatbot], [chatbot, sidekick]
    )
    reset_button.click(reset, [], [message, success_criteria, chatbot, sidekick])


ui.launch(inbrowser=True)


# Đây là phần cuối của dự án: Giao diện người dùng (UI). Đoạn code này sử dụng thư viện Gradio để biến toàn bộ logic phía sau (Agent, LangGraph, Tools) thành một ứng dụng web có thể tương tác trực tiếp.

# Dưới đây là giải thích từng phần:

# 1. Hàm điều khiển chính
# setup(): Được gọi khi ứng dụng vừa khởi động (ui.load). Nó khởi tạo đối tượng Sidekick và thực hiện các công việc thiết lập cần thiết (như mở trình duyệt, khởi tạo LLM).

# process_message(): Đây là "cầu nối". Khi bạn nhấn nút Go! hoặc nhấn Enter, hàm này lấy tin nhắn, tiêu chí thành công và lịch sử chat, sau đó chuyển vào sidekick.run_superstep() để Agent bắt đầu quá trình suy luận.

# reset(): Dùng để xóa sạch trạng thái cũ, tạo một instance Sidekick hoàn toàn mới (cần thiết nếu bạn muốn bắt đầu một tác vụ mới mà không bị dính dữ liệu cũ).

# free_resources(): Hàm dọn dẹp quan trọng. Khi ứng dụng đóng lại hoặc sidekick bị thay thế, nó gọi sidekick.cleanup() để đóng trình duyệt Playwright và giải phóng bộ nhớ.

# 2. Thiết lập giao diện (gr.Blocks)
# gr.Blocks: Là container chính tạo ra giao diện tùy chỉnh. Bạn dùng chủ đề màu emerald (xanh lục bảo) để tạo cảm giác chuyên nghiệp.

# sidekick = gr.State(...): Đây là cách Gradio quản lý "trạng thái" (state). Biến sidekick này được giữ trong bộ nhớ suốt phiên làm việc của người dùng. Đặc biệt, nó gắn kèm delete_callback=free_resources, đảm bảo rằng khi session kết thúc, trình duyệt sẽ được đóng tự động.

# Các thành phần giao diện:

# chatbot: Hiển thị lịch sử hội thoại.

# message & success_criteria: Hai ô nhập liệu cho yêu cầu của bạn và tiêu chuẩn đánh giá kết quả.

# go_button & reset_button: Các nút điều khiển tương tác.

# 3. Logic gắn kết (Event Handling)
# Đoạn này xác định hành động khi người dùng tương tác:

# message.submit / success_criteria.submit: Cho phép bạn nhấn phím Enter thay vì phải di chuyển chuột bấm nút.

# go_button.click: Khi nhấn nút "Go!", hàm process_message được gọi, kết quả sau đó cập nhật ngược lại vào chatbot và sidekick.

# Tổng kết mô hình hoạt động của toàn bộ hệ thống
# Khi bạn lắp ghép cả 3 phần (Tools, Sidekick, UI), bạn đã tạo ra một hệ thống Agent tự hành khép kín:

# Giao diện (Gradio) nhận yêu cầu từ bạn.

# Bộ não (LangGraph) nhận nhiệm vụ và thực thi bước worker (sử dụng các công cụ như playwright, wikipedia, python_repl).

# Giám khảo (Evaluator) tự động kiểm tra xem kết quả của worker đã đạt tiêu chí chưa.

# Vòng lặp: Nếu chưa đạt, nó bắt worker làm lại với phản hồi mới. Nếu đạt, nó dừng lại và trả kết quả về màn hình cho bạn.