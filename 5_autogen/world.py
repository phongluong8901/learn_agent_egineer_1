from autogen_ext.runtimes.grpc import GrpcWorkerAgentRuntimeHost
from agent import Agent
from creator import Creator
from autogen_ext.runtimes.grpc import GrpcWorkerAgentRuntime
from autogen_core import AgentId
import messages
import asyncio

HOW_MANY_AGENTS = 20

async def create_and_message(worker, creator_id, i: int):
    try:
        result = await worker.send_message(messages.Message(content=f"agent{i}.py"), creator_id)
        with open(f"idea{i}.md", "w") as f:
            f.write(result.content)
    except Exception as e:
        print(f"Failed to run worker {i} due to exception: {e}")

async def main():
    host = GrpcWorkerAgentRuntimeHost(address="localhost:50051")
    host.start() 
    worker = GrpcWorkerAgentRuntime(host_address="localhost:50051")
    await worker.start()
    result = await Creator.register(worker, "Creator", lambda: Creator("Creator"))
    creator_id = AgentId("Creator", "default")
    coroutines = [create_and_message(worker, creator_id, i) for i in range(1, HOW_MANY_AGENTS+1)]
    await asyncio.gather(*coroutines)
    try:
        await worker.stop()
        await host.stop()
    except Exception as e:
        print(e)




if __name__ == "__main__":
    asyncio.run(main())


# Đoạn code này là bộ điều khiển trung tâm (Orchestrator) của toàn bộ hệ thống. Nó chịu trách nhiệm khởi tạo môi trường thực thi, kích hoạt "Nhà máy tác tử" (Creator) và quản lý vòng đời của hàng loạt tác tử AI.

# Dưới đây là giải thích các thành phần kỹ thuật quan trọng nhất:

# 1. Kiến trúc Runtime (GrpcWorkerAgentRuntime)
# Dự án này sử dụng mô hình Distributed/Worker thông qua gRPC:

# GrpcWorkerAgentRuntimeHost: Đóng vai trò là "máy chủ" trung tâm, lắng nghe các yêu cầu và quản lý các kết nối.

# GrpcWorkerAgentRuntime: Đóng vai trò là "worker" (công nhân), thực thi code của các tác tử.

# Tại sao lại dùng gRPC?: Việc dùng gRPC cho phép hệ thống mở rộng theo hướng phân tán. Bạn có thể chạy các tác tử trên nhiều tiến trình hoặc thậm chí nhiều máy tính khác nhau mà vẫn giao tiếp được với nhau thông qua mạng.

# 2. Hàm create_and_message (Luồng làm việc song song)
# Đây là cách hệ thống tạo ra 20 tác tử cùng lúc:

# Hàm này nhận vào worker và creator_id.

# Nó gửi tin nhắn yêu cầu Creator tạo ra file agent{i}.py.

# Sau khi Creator phản hồi, nó lưu ý tưởng (idea{i}.md) xuống ổ đĩa.

# Cơ chế này sử dụng asyncio giúp việc gửi yêu cầu không bị nghẽn: thay vì tạo từng tác tử một, nó gửi đồng loạt 20 yêu cầu lên Creator.

# 3. Hàm main (Vòng đời hệ thống)
# Khởi động: Thiết lập host và worker tại địa chỉ localhost:50051.

# Đăng ký Creator: Đây là bước bắt buộc để hệ thống biết được tác tử Creator tồn tại và có thể xử lý các thông điệp messages.Message.

# asyncio.gather(*coroutines): Đây là kỹ thuật then chốt để thực hiện lập trình bất đồng bộ. Nó gom 20 tiến trình tạo tác tử vào một danh sách và thực thi chúng đồng thời.

# Tóm tắt luồng hoạt động tổng thể:
# Khởi chạy Host & Worker: Tạo ra môi trường giao tiếp.

# Kích hoạt Creator: "Đánh thức" tác tử quản lý hệ thống.

# Phát lệnh sản xuất: Gửi 20 yêu cầu tạo tác tử (từ agent1 đến agent20).

# Song song hóa: 20 tác tử được tạo, nạp module, và đăng ký vào hệ thống gần như cùng lúc nhờ asyncio.

# Thu thập kết quả: Lưu ý tưởng kinh doanh của từng tác tử vào file .md.

# Dọn dẹp: Dừng host và worker một cách an toàn để giải phóng bộ nhớ.

# Đây là một ví dụ tuyệt vời về hệ thống đa tác tử quy mô lớn (Large-scale Multi-Agent System). Nó tận dụng sự bất đồng bộ để tăng hiệu suất xử lý lên gấp nhiều lần so với việc thực hiện tuần tự.