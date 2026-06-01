import smtplib
import os
from email.message import EmailMessage
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type
from dotenv import load_dotenv

load_dotenv() # Đảm bảo load biến từ .env

class PushNotification(BaseModel):
    message: str = Field(..., description="Nội dung cần gửi thông báo")

class PushNotificationTool(BaseTool):
    name: str = "Send Email Notification"
    description: str = "Gửi thông báo kết quả phân tích qua email."
    args_schema: Type[BaseModel] = PushNotification

    def _run(self, message: str) -> str:
        sender = os.getenv("EMAIL_SENDER")
        password = os.getenv("EMAIL_PASSWORD")
        receiver = os.getenv("EMAIL_RECEIVER")

        msg = EmailMessage()
        msg.set_content(message)
        msg['Subject'] = "Stock Picker AI Notification"
        msg['From'] = sender
        msg['To'] = receiver

        try:
            # Sử dụng cổng 465 cho bảo mật SSL
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(sender, password)
                smtp.send_message(msg)
            return "Email sent successfully!"
        except Exception as e:
            return f"Error: {str(e)}"