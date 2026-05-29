#pip install resend
import os
import resend
from typing import Dict
from agents import Agent, function_tool

@function_tool
def send_email(subject: str, html_body: str) -> Dict[str, str]:
    """Send an email with the given subject and HTML body using Resend"""
    
    # Cấu hình API key từ biến môi trường
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    params = {
        "from": "onboarding@resend.dev", # Hoặc email đã xác thực của bạn
        "to": "your-email@example.com",
        "subject": subject,
        "html": html_body,
    }
    
    # Gửi email
    response = resend.Emails.send(params)
    print("Email sent, ID:", response['id'])
    
    return {"status": "success"}

# Email agent của bạn giữ nguyên, không cần sửa
email_agent = Agent(
    name="Email agent",
    instructions=INSTRUCTIONS, # INSTRUCTIONS cũ của bạn
    tools=[send_email],
    model="gpt-4o-mini",
)