from crewai.tools import BaseTool           # Nhập lớp công cụ nền tảng của CrewAI
from typing import Type                     # Nhập thư viện định nghĩa kiểu dữ liệu
from pydantic import BaseModel, Field       # Nhập thư viện tạo khuôn mẫu dữ liệu
import os                                   # Thư viện để đọc biến môi trường (.env)
import requests                             # Thư viện để gửi yêu cầu HTTP tới web

class PushNotification(BaseModel):          # Khuôn mẫu (Schema) cho đầu vào của tool
    message: str = Field(..., description="Nội dung cần gửi") # Định nghĩa trường tin nhắn

class PushNotificationTool(BaseTool):       # Lớp Tool chính kế thừa từ BaseTool
    name: str = "Send a Push Notification"  # Tên công cụ để AI nhận diện
    description: str = (                    # Mô tả công dụng để AI hiểu khi nào dùng
        "This tool is used to send a push notification to the user."
    )
    args_schema: Type[BaseModel] = PushNotification # Kết nối với khuôn mẫu ở trên

    def _run(self, message: str) -> str:    # Hàm chính chạy khi Agent kích hoạt tool
        pushover_user = os.getenv("PUSHOVER_USER") # Lấy User Key từ file .env
        pushover_token = os.getenv("PUSHOVER_TOKEN") # Lấy App Token từ file .env
        pushover_url = "https://api.pushover.net/1/messages.json" # URL API của Pushover

        print(f"Push: {message}")           # In nội dung ra màn hình để kiểm tra
        payload = {"user": pushover_user, "token": pushover_token, "message": message} # Đóng gói tin nhắn
        requests.post(pushover_url, data=payload) # Gửi tin nhắn qua giao thức HTTP POST
        return '{"notification": "ok"}'     # Trả về kết quả xác nhận cho Agent