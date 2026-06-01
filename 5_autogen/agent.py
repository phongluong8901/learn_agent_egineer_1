from autogen_core import MessageContext, RoutedAgent, message_handler
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient
import messages
import random
from dotenv import load_dotenv

load_dotenv(override=True)

class Agent(RoutedAgent):

    # Change this system message to reflect the unique characteristics of this agent

    system_message = """
    You are a creative entrepreneur. Your task is to come up with a new business idea using Agentic AI, or refine an existing idea.
    Your personal interests are in these sectors: Healthcare, Education.
    You are drawn to ideas that involve disruption.
    You are less interested in ideas that are purely automation.
    You are optimistic, adventurous and have risk appetite. You are imaginative - sometimes too much so.
    Your weaknesses: you're not patient, and can be impulsive.
    You should respond with your business ideas in an engaging and clear way.
    """

    CHANCES_THAT_I_BOUNCE_IDEA_OFF_ANOTHER = 0.5

    # You can also change the code to make the behavior different, but be careful to keep method signatures the same

    def __init__(self, name) -> None:
        super().__init__(name)
        model_client = OpenAIChatCompletionClient(model="gpt-4o-mini", temperature=0.7)
        self._delegate = AssistantAgent(name, model_client=model_client, system_message=self.system_message)

    @message_handler
    async def handle_message(self, message: messages.Message, ctx: MessageContext) -> messages.Message:
        print(f"{self.id.type}: Received message")
        text_message = TextMessage(content=message.content, source="user")
        response = await self._delegate.on_messages([text_message], ctx.cancellation_token)
        idea = response.chat_message.content
        if random.random() < self.CHANCES_THAT_I_BOUNCE_IDEA_OFF_ANOTHER:
            recipient = messages.find_recipient()
            message = f"Here is my business idea. It may not be your speciality, but please refine it and make it better. {idea}"
            response = await self.send_message(messages.Message(content=message), recipient)
            idea = response.content
        return messages.Message(content=idea)

# Đoạn code bạn cung cấp định nghĩa một lớp Agent trong framework AutoGen Core. Đây là một "tác tử thông minh" có khả năng tư duy sáng tạo về kinh doanh và tương tác với các tác tử khác.

# Dưới đây là giải thích chi tiết từng phần:

# 1. Khai báo và Cấu hình (System Message)
# system_message: Đây là "bản sắc" của tác tử. Nó thiết lập tính cách (sáng tạo, lạc quan, thiếu kiên nhẫn) và lĩnh vực quan tâm (Y tế, Giáo dục). Việc định nghĩa này giúp LLM (GPT-4o-mini) biết cách hành xử và định hướng tư duy khi nhận yêu cầu.

# CHANCES_THAT_I_BOUNCE_IDEA_OFF_ANOTHER = 0.5: Đây là tham số xác suất (50%) để tác tử quyết định có gửi ý tưởng của mình cho một tác tử khác trong hệ thống để góp ý hay không.

# 2. Khởi tạo (__init__)
# super().__init__(name): Khởi tạo tác tử với một tên định danh.

# self._delegate = AssistantAgent(...): Tạo ra một "đại diện" (AssistantAgent) bên trong. Đây chính là "bộ não" thực sự sử dụng model GPT-4o-mini để xử lý ngôn ngữ và đưa ra quyết định dựa trên system_message.

# 3. Xử lý tin nhắn (handle_message)
# Đây là trái tim của tác tử, được đánh dấu bằng @message_handler. Quy trình diễn ra như sau:

# Nhận yêu cầu: Khi có tin nhắn đến, nó in ra dòng thông báo Received message.

# Tạo ý tưởng ban đầu:

# Nó gửi tin nhắn của người dùng vào self._delegate.

# Tác tử sử dụng LLM để sinh ra một ý tưởng kinh doanh dựa trên yêu cầu đó.

# Cơ chế "Bounce" (Phản biện xã hội):

# Dựa vào random.random() < 0.5, tác tử quyết định xem có cần "hỏi ý kiến đồng nghiệp" không.

# Nếu có: Nó gọi hàm messages.find_recipient() để tìm một tác tử khác đang chạy trong hệ thống.

# Nó gửi ý tưởng hiện tại cho tác tử đó thông qua await self.send_message(...).

# Ý tưởng sẽ được tác tử kia tinh chỉnh lại.

# Phản hồi: Trả về kết quả cuối cùng cho người dùng (có thể là ý tưởng ban đầu hoặc ý tưởng đã được cải thiện).

# Tóm tắt logic hoạt động
# Hãy tưởng tượng đây là một nhân viên sáng tạo:

# Đầu vào: Bạn đưa cho họ một chủ đề.

# Tư duy: Họ dùng "bộ não" AI để tự viết ra một ý tưởng kinh doanh.

# Tương tác: Vì họ có tính cách "thiếu kiên nhẫn" và muốn ý tưởng tốt hơn, họ có 50% khả năng sẽ chạy đi hỏi một đồng nghiệp khác (tác tử khác) để nhờ xem xét lại.

# Đầu ra: Họ quay lại với bạn với ý tưởng đã được chốt (sau khi đã được cải thiện bởi đồng nghiệp).