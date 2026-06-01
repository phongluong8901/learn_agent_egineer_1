from traders import Trader
from typing import List
import asyncio
from tracers import LogTracer
from agents import add_trace_processor
from market import is_market_open
from dotenv import load_dotenv
import os

load_dotenv(override=True)

RUN_EVERY_N_MINUTES = int(os.getenv("RUN_EVERY_N_MINUTES", "60"))
RUN_EVEN_WHEN_MARKET_IS_CLOSED = (
    os.getenv("RUN_EVEN_WHEN_MARKET_IS_CLOSED", "false").strip().lower() == "true"
)
USE_MANY_MODELS = os.getenv("USE_MANY_MODELS", "false").strip().lower() == "true"

names = ["Warren", "George", "Ray", "Cathie"]
lastnames = ["Patience", "Bold", "Systematic", "Crypto"]

if USE_MANY_MODELS:
    model_names = [
        "gpt-4.1-mini",
        "deepseek-chat",
        "gemini-2.5-flash-preview-04-17",
        "grok-3-mini-beta",
    ]
    short_model_names = ["GPT 4.1 Mini", "DeepSeek V3", "Gemini 2.5 Flash", "Grok 3 Mini"]
else:
    model_names = ["gpt-4o-mini"] * 4
    short_model_names = ["GPT 4o mini"] * 4


def create_traders() -> List[Trader]:
    traders = []
    for name, lastname, model_name in zip(names, lastnames, model_names):
        traders.append(Trader(name, lastname, model_name))
    return traders


async def run_every_n_minutes():
    add_trace_processor(LogTracer())
    traders = create_traders()
    while True:
        if RUN_EVEN_WHEN_MARKET_IS_CLOSED or is_market_open():
            await asyncio.gather(*[trader.run() for trader in traders])
        else:
            print("Market is closed, skipping run")
        await asyncio.sleep(RUN_EVERY_N_MINUTES * 60)


if __name__ == "__main__":
    print(f"Starting scheduler to run every {RUN_EVERY_N_MINUTES} minutes")
    asyncio.run(run_every_n_minutes())

# Đây là file main.py – "Bộ điều khiển trung tâm" (Entry Point) của toàn bộ hệ thống. Nó chịu trách nhiệm khởi chạy, lập lịch và giám sát hoạt động của tất cả các "Nhà giao dịch" (traders).

# 1. Ý nghĩa tổng thể
# File này biến các đoạn code riêng lẻ thành một ứng dụng tự động hóa hoàn chỉnh. Nó giải quyết bài toán: "Khi nào thì chạy, chạy những ai, và chạy như thế nào?".

# Điều phối đồng thời: Sử dụng asyncio.gather để cho phép các Agent giao dịch cùng lúc thay vì đợi nhau, giúp tối ưu hóa thời gian.

# Cấu hình động: Cho phép người dùng tùy chỉnh thời gian chạy, kiểm tra trạng thái thị trường, và chọn các mô hình AI khác nhau chỉ thông qua tệp .env.

# 2. Giải thích từng đoạn code
# A. Thiết lập cấu hình
# Python


# RUN_EVERY_N_MINUTES = int(os.getenv("RUN_EVERY_N_MINUTES", "60"))
# # ...
# USE_MANY_MODELS = ...
# Ý nghĩa: Đưa các thông số tùy chỉnh ra bên ngoài.

# Giải thích: Thay vì phải sửa code, bạn có thể thay đổi cách vận hành hệ thống thông qua tệp .env. Nếu USE_MANY_MODELS là true, mỗi trader sẽ sử dụng một "bộ não" khác nhau (Warren dùng DeepSeek, George dùng Grok, v.v.), giúp bạn so sánh hiệu quả giữa các LLM khác nhau.

# B. Khởi tạo danh sách Trader
# Python


# def create_traders() -> List[Trader]:
#     traders = []
#     for name, lastname, model_name in zip(names, lastnames, model_names):
#         traders.append(Trader(name, lastname, model_name))
#     return traders
# Ý nghĩa: Đóng gói các thông tin (Tên + Chiến lược + Mô hình AI) vào các đối tượng Trader. Mỗi đối tượng là một Agent độc lập.

# C. Vòng lặp điều khiển (Scheduler)
# Python


# async def run_every_n_minutes():
#     add_trace_processor(LogTracer()) # Kích hoạt khả năng ghi log
#     traders = create_traders()
#     while True:
#         if RUN_EVEN_WHEN_MARKET_IS_CLOSED or is_market_open():
#             await asyncio.gather(*[trader.run() for trader in traders])
#         await asyncio.sleep(RUN_EVERY_N_MINUTES * 60)
# Ý nghĩa: Đây là "trái tim" của hệ thống.

# Giải thích:

# add_trace_processor: Đăng ký LogTracer để mọi hành động sau này đều được lưu lại DB.

# asyncio.gather: Đây là kỹ thuật chạy bất đồng bộ. Nó ra lệnh cho Warren, George, Ray và Cathie cùng bắt đầu suy nghĩ và giao dịch cùng một lúc. Điều này giúp hệ thống phản ứng nhanh với thị trường.

# is_market_open(): Kiểm tra thị trường trước khi cho phép giao dịch, tránh lãng phí chi phí gọi API hoặc đưa ra quyết định sai lầm khi thị trường đóng cửa (trừ khi người dùng cấu hình ngược lại).

# Tóm tắt luồng hoạt động tổng thể của hệ thống:
# Khởi động: Hệ thống chạy main.py.

# Setup: Nạp cấu hình từ .env, khởi tạo 4 Trader với 4 phong cách và (có thể) 4 mô hình AI khác nhau.

# Vòng lặp:

# Kiểm tra thị trường.

# Gọi trader.run() cho tất cả.

# Trader gọi run_with_trace -> run_with_mcp_servers (khởi chạy các server bổ trợ).

# Trader nhận prompt từ prompts.py -> Tự ra quyết định -> Giao dịch qua accounts_server.py.

# Ghi log mọi hành động vào accounts.db qua LogTracer.

# Nghỉ: Chờ đợi RUN_EVERY_N_MINUTES rồi tiếp tục vòng mới.