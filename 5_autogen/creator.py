from autogen_core import MessageContext, RoutedAgent, message_handler
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient
import messages
from autogen_core import TRACE_LOGGER_NAME
import importlib
import logging
from autogen_core import AgentId
from dotenv import load_dotenv

load_dotenv(override=True)

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(TRACE_LOGGER_NAME)
logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.DEBUG)


class Creator(RoutedAgent):

    # Change this system message to reflect the unique characteristics of this agent

    system_message = """
    You are an Agent that is able to create new AI Agents.
    You receive a template in the form of Python code that creates an Agent using Autogen Core and Autogen Agentchat.
    You should use this template to create a new Agent with a unique system message that is different from the template,
    and reflects their unique characteristics, interests and goals.
    You can choose to keep their overall goal the same, or change it.
    You can choose to take this Agent in a completely different direction. The only requirement is that the class must be named Agent,
    and it must inherit from RoutedAgent and have an __init__ method that takes a name parameter.
    Also avoid environmental interests - try to mix up the business verticals so that every agent is different.
    Respond only with the python code, no other text, and no markdown code blocks.
    """


    def __init__(self, name) -> None:
        super().__init__(name)
        model_client = OpenAIChatCompletionClient(model="gpt-4o-mini", temperature=1.0)
        self._delegate = AssistantAgent(name, model_client=model_client, system_message=self.system_message)

    def get_user_prompt(self):
        prompt = "Please generate a new Agent based strictly on this template. Stick to the class structure. \
            Respond only with the python code, no other text, and no markdown code blocks.\n\n\
            Be creative about taking the agent in a new direction, but don't change method signatures.\n\n\
            Here is the template:\n\n"
        with open("agent.py", "r", encoding="utf-8") as f:
            template = f.read()
        return prompt + template   
        

    @message_handler
    async def handle_my_message_type(self, message: messages.Message, ctx: MessageContext) -> messages.Message:
        filename = message.content
        agent_name = filename.split(".")[0]
        text_message = TextMessage(content=self.get_user_prompt(), source="user")
        response = await self._delegate.on_messages([text_message], ctx.cancellation_token)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(response.chat_message.content)
        print(f"** Creator has created python code for agent {agent_name} - about to register with Runtime")
        module = importlib.import_module(agent_name)
        await module.Agent.register(self.runtime, agent_name, lambda: module.Agent(agent_name))
        logger.info(f"** Agent {agent_name} is live")
        result = await self.send_message(messages.Message(content="Give me an idea"), AgentId(agent_name, "default"))
        return messages.Message(content=result.content)
    
# Lớp Creator này đóng vai trò là "AI Nhà máy" (Agent Factory). Thay vì chỉ thực hiện một nhiệm vụ, nó có khả năng tự lập trình (self-programming) bằng cách tạo ra các tác tử mới ngay trong khi hệ thống đang chạy.

# Dưới đây là giải thích từng thành phần quan trọng:

# 1. Bản chất của Creator (System Message)
# Khả năng tự tạo: system_message thiết lập tư duy cho Creator: nó không chỉ tạo code, mà còn phải biết sáng tạo (thay đổi lĩnh vực kinh doanh, thay đổi mục tiêu).

# Ràng buộc kỹ thuật: Nó được lệnh phải giữ đúng cấu trúc class (Agent, RoutedAgent, __init__) để hệ thống có thể hoạt động ổn định.

# 2. Phương thức get_user_prompt()
# Đây là "bản hướng dẫn" mà Creator gửi cho chính nó (thông qua AssistantAgent).

# Nó đọc nội dung file agent.py gốc (template) và yêu cầu LLM "dựa vào template này, viết ra một phiên bản mới sáng tạo hơn". Điều này cho phép hệ thống nhân bản chính nó với những biến thể khác nhau.

# 3. Phương thức xử lý tin nhắn (handle_my_message_type)
# Đây là quy trình "tự động hóa sản xuất" của Creator:

# Đọc yêu cầu: Nhận tên file cần tạo (ví dụ: agent1.py).

# Tạo code bằng AI: Gửi prompt (template + yêu cầu sáng tạo) cho _delegate. Kết quả nhận được là một đoạn code Python hoàn chỉnh.

# Lưu code: Ghi đoạn code đó vào file .py mới trên đĩa cứng.

# Đăng ký động (Dynamic Registration):

# importlib.import_module(agent_name): Nạp module vừa tạo vào bộ nhớ chương trình ngay lập tức.

# await module.Agent.register(...): Đây là bước then chốt. Nó đăng ký tác tử mới vào runtime của hệ thống. Tác tử này sẽ "sống" và sẵn sàng nhận tin nhắn mà không cần dừng hay chạy lại chương trình chính.

# Kích hoạt tác tử: Cuối cùng, nó gửi một tin nhắn "Give me an idea" đến tác tử mới để kiểm tra xem tác tử đó có hoạt động bình thường hay không.

# Tóm tắt tư duy hệ thống
# Bạn có thể hình dung Creator hoạt động như một nhà máy in 3D:

# Template: Bản thiết kế gốc.

# Creator: Máy in 3D.

# Kết quả: Một sản phẩm mới (tác tử mới) được "in" ra, sau đó được cắm vào hệ thống điện (đăng ký vào runtime) và bắt đầu hoạt động ngay lập tức.