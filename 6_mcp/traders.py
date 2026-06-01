from contextlib import AsyncExitStack
from accounts_client import read_accounts_resource, read_strategy_resource
from tracers import make_trace_id
from agents import Agent, Tool, Runner, OpenAIChatCompletionsModel, trace
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os
import json
from agents.mcp import MCPServerStdio
from templates import (
    researcher_instructions,
    trader_instructions,
    trade_message,
    rebalance_message,
    research_tool,
)
from mcp_params import trader_mcp_server_params, researcher_mcp_server_params

load_dotenv(override=True)

deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")
google_api_key = os.getenv("GOOGLE_API_KEY")
grok_api_key = os.getenv("GROK_API_KEY")
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
GROK_BASE_URL = "https://api.x.ai/v1"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

MAX_TURNS = 30

openrouter_client = AsyncOpenAI(base_url=OPENROUTER_BASE_URL, api_key=openrouter_api_key)
deepseek_client = AsyncOpenAI(base_url=DEEPSEEK_BASE_URL, api_key=deepseek_api_key)
grok_client = AsyncOpenAI(base_url=GROK_BASE_URL, api_key=grok_api_key)
gemini_client = AsyncOpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)


def get_model(model_name: str):
    if "/" in model_name:
        return OpenAIChatCompletionsModel(model=model_name, openai_client=openrouter_client)
    elif "deepseek" in model_name:
        return OpenAIChatCompletionsModel(model=model_name, openai_client=deepseek_client)
    elif "grok" in model_name:
        return OpenAIChatCompletionsModel(model=model_name, openai_client=grok_client)
    elif "gemini" in model_name:
        return OpenAIChatCompletionsModel(model=model_name, openai_client=gemini_client)
    else:
        return model_name


async def get_researcher(mcp_servers, model_name) -> Agent:
    researcher = Agent(
        name="Researcher",
        instructions=researcher_instructions(),
        model=get_model(model_name),
        mcp_servers=mcp_servers,
    )
    return researcher


async def get_researcher_tool(mcp_servers, model_name) -> Tool:
    researcher = await get_researcher(mcp_servers, model_name)
    return researcher.as_tool(tool_name="Researcher", tool_description=research_tool())


class Trader:
    def __init__(self, name: str, lastname="Trader", model_name="gpt-4o-mini"):
        self.name = name
        self.lastname = lastname
        self.agent = None
        self.model_name = model_name
        self.do_trade = True

    async def create_agent(self, trader_mcp_servers, researcher_mcp_servers) -> Agent:
        tool = await get_researcher_tool(researcher_mcp_servers, self.model_name)
        self.agent = Agent(
            name=self.name,
            instructions=trader_instructions(self.name),
            model=get_model(self.model_name),
            tools=[tool],
            mcp_servers=trader_mcp_servers,
        )
        return self.agent

    async def get_account_report(self) -> str:
        account = await read_accounts_resource(self.name)
        account_json = json.loads(account)
        account_json.pop("portfolio_value_time_series", None)
        return json.dumps(account_json)

    async def run_agent(self, trader_mcp_servers, researcher_mcp_servers):
        self.agent = await self.create_agent(trader_mcp_servers, researcher_mcp_servers)
        account = await self.get_account_report()
        strategy = await read_strategy_resource(self.name)
        message = (
            trade_message(self.name, strategy, account)
            if self.do_trade
            else rebalance_message(self.name, strategy, account)
        )
        await Runner.run(self.agent, message, max_turns=MAX_TURNS)

    async def run_with_mcp_servers(self):
        async with AsyncExitStack() as stack:
            trader_mcp_servers = [
                await stack.enter_async_context(
                    MCPServerStdio(params, client_session_timeout_seconds=120)
                )
                for params in trader_mcp_server_params
            ]
            async with AsyncExitStack() as stack:
                researcher_mcp_servers = [
                    await stack.enter_async_context(
                        MCPServerStdio(params, client_session_timeout_seconds=120)
                    )
                    for params in researcher_mcp_server_params(self.name)
                ]
                await self.run_agent(trader_mcp_servers, researcher_mcp_servers)

    async def run_with_trace(self):
        trace_name = f"{self.name}-trading" if self.do_trade else f"{self.name}-rebalancing"
        trace_id = make_trace_id(f"{self.name.lower()}")
        with trace(trace_name, trace_id=trace_id):
            await self.run_with_mcp_servers()

    async def run(self):
        try:
            await self.run_with_trace()
        except Exception as e:
            print(f"Error running trader {self.name}: {e}")
        self.do_trade = not self.do_trade


# Đây là file trader.py, đây là file điều phối trung tâm (Orchestrator) của toàn bộ hệ thống. Nếu các file trước định nghĩa công cụ, dữ liệu và nhân cách, thì file này là "bộ não" thực sự – nó kết nối mọi thứ lại với nhau để tạo ra một Agent hoàn chỉnh.

# 1. Ý nghĩa tổng thể
# Đoạn code này đóng vai trò là một Trình quản lý vòng đời (Lifecycle Manager) cho một nhà giao dịch AI. Nó:

# Kết nối các mô hình: Định cấu hình kết nối tới OpenAI, DeepSeek, Grok, hoặc Gemini thông qua OpenRouter.

# Tích hợp MCP: Khởi động tất cả các MCP Server (Accounts, Market, Researcher, Memory) cùng một lúc.

# Thực thi quy trình: Chạy quy trình giao dịch hoặc tái cân bằng danh mục (run_agent) và ghi lại toàn bộ hành trình bằng cơ chế trace.

# 2. Giải thích chi tiết các phần
# A. Cấu hình mô hình ngôn ngữ (LLM)
# Python


# def get_model(model_name: str):
#     # ... logic chọn client (OpenRouter, DeepSeek, etc) ...
# Ý nghĩa: Cho phép bạn linh hoạt thay đổi "bộ não" của Agent mà không làm thay đổi logic nghiệp vụ. Bạn có thể dùng gpt-4o để giao dịch hoặc dùng deepseek để thử nghiệm các chiến lược mới.

# B. Khởi tạo Agent và Công cụ
# Python


# async def create_agent(self, trader_mcp_servers, researcher_mcp_servers) -> Agent:
#     tool = await get_researcher_tool(...)
#     self.agent = Agent(..., tools=[tool], mcp_servers=trader_mcp_servers)
# Ý nghĩa: Cấp cho Agent các "kỹ năng".

# Giải thích: Bạn thấy sự kết hợp thông minh ở đây: researcher_mcp_servers được chuyển đổi thành một Tool và nhúng vào bên trong Agent Trader. Điều này có nghĩa là khi Trader cần thông tin, nó có thể trực tiếp gọi đến Researcher như gọi một hàm Python bình thường.

# C. Thiết lập môi trường MCP (run_with_mcp_servers)
# Python


# async with AsyncExitStack() as stack:
#     trader_mcp_servers = [...]
# Ý nghĩa: Đảm bảo tất cả các server được khởi động và tắt đi một cách an toàn khi chương trình dừng. AsyncExitStack là cách làm chuẩn trong Python để quản lý hàng loạt tài nguyên bất đồng bộ, tránh lỗi treo server hoặc rò rỉ bộ nhớ.

# D. Cơ chế ghi vết (run_with_trace)
# Python


# with trace(trace_name, trace_id=trace_id):
#     await self.run_with_mcp_servers()
# Ý nghĩa: Bao bọc toàn bộ quá trình chạy của Agent trong một "lớp quan sát". Nhờ đó, file tracers.py (mà bạn đã hỏi trước đó) có thể theo dõi từng bước di chuyển của Agent và ghi log vào cơ sở dữ liệu.

# 3. Tóm tắt luồng hoạt động khi bạn gọi run():
# Thiết lập: Gọi get_model để xác định mô hình LLM.

# Khởi động: Khởi chạy danh sách các server thông qua AsyncExitStack.

# Chuẩn bị: Lấy báo cáo tài khoản hiện tại (get_account_report) và chiến lược của Agent.

# Soạn thảo: Ghép các dữ liệu này vào template trade_message hoặc rebalance_message.

# Thực thi: Gọi Runner.run để AI bắt đầu quá trình tư duy và thực hiện giao dịch.

# Kết thúc: Ghi log vào file .db thông qua trace.