import gradio as gr
from util import css, js, Color
import pandas as pd
from trading_floor import names, lastnames, short_model_names
import plotly.express as px
from accounts import Account
from database import read_log

mapper = {
    "trace": Color.WHITE,
    "agent": Color.CYAN,
    "function": Color.GREEN,
    "generation": Color.YELLOW,
    "response": Color.MAGENTA,
    "account": Color.RED,
}


class Trader:
    def __init__(self, name: str, lastname: str, model_name: str):
        self.name = name
        self.lastname = lastname
        self.model_name = model_name
        self.account = Account.get(name)

    def reload(self):
        self.account = Account.get(self.name)

    def get_title(self) -> str:
        return f"<div style='text-align: center;font-size:34px;'>{self.name}<span style='color:#ccc;font-size:24px;'> ({self.model_name}) - {self.lastname}</span></div>"

    def get_strategy(self) -> str:
        return self.account.get_strategy()

    def get_portfolio_value_df(self) -> pd.DataFrame:
        df = pd.DataFrame(self.account.portfolio_value_time_series, columns=["datetime", "value"])
        df["datetime"] = pd.to_datetime(df["datetime"])
        return df

    def get_portfolio_value_chart(self):
        df = self.get_portfolio_value_df()
        fig = px.line(df, x="datetime", y="value")
        margin = dict(l=40, r=20, t=20, b=40)
        fig.update_layout(
            height=300,
            margin=margin,
            xaxis_title=None,
            yaxis_title=None,
            paper_bgcolor="#bbb",
            plot_bgcolor="#dde",
        )
        fig.update_xaxes(tickformat="%m/%d", tickangle=45, tickfont=dict(size=8))
        fig.update_yaxes(tickfont=dict(size=8), tickformat=",.0f")
        return fig

    def get_holdings_df(self) -> pd.DataFrame:
        """Convert holdings to DataFrame for display"""
        holdings = self.account.get_holdings()
        if not holdings:
            return pd.DataFrame(columns=["Symbol", "Quantity"])

        df = pd.DataFrame(
            [{"Symbol": symbol, "Quantity": quantity} for symbol, quantity in holdings.items()]
        )
        return df

    def get_transactions_df(self) -> pd.DataFrame:
        """Convert transactions to DataFrame for display"""
        transactions = self.account.list_transactions()
        if not transactions:
            return pd.DataFrame(columns=["Timestamp", "Symbol", "Quantity", "Price", "Rationale"])

        return pd.DataFrame(transactions)

    def get_portfolio_value(self) -> str:
        """Calculate total portfolio value based on current prices"""
        portfolio_value = self.account.calculate_portfolio_value() or 0.0
        pnl = self.account.calculate_profit_loss(portfolio_value) or 0.0
        color = "green" if pnl >= 0 else "red"
        emoji = "⬆" if pnl >= 0 else "⬇"
        return f"<div style='text-align: center;background-color:{color};'><span style='font-size:32px'>${portfolio_value:,.0f}</span><span style='font-size:24px'>&nbsp;&nbsp;&nbsp;{emoji}&nbsp;${pnl:,.0f}</span></div>"

    def get_logs(self, previous=None) -> str:
        logs = read_log(self.name, last_n=13)
        response = ""
        for log in logs:
            timestamp, type, message = log
            color = mapper.get(type, Color.WHITE).value
            response += f"<span style='color:{color}'>{timestamp} : [{type}] {message}</span><br/>"
        response = f"<div style='height:250px; overflow-y:auto;'>{response}</div>"
        if response != previous:
            return response
        return gr.update()


class TraderView:
    def __init__(self, trader: Trader):
        self.trader = trader
        self.portfolio_value = None
        self.chart = None
        self.holdings_table = None
        self.transactions_table = None

    def make_ui(self):
        with gr.Column():
            gr.HTML(self.trader.get_title())
            with gr.Row():
                self.portfolio_value = gr.HTML(self.trader.get_portfolio_value)
            with gr.Row():
                self.chart = gr.Plot(
                    self.trader.get_portfolio_value_chart, container=True, show_label=False
                )
            with gr.Row(variant="panel"):
                self.log = gr.HTML(self.trader.get_logs)
            with gr.Row():
                self.holdings_table = gr.Dataframe(
                    value=self.trader.get_holdings_df,
                    label="Holdings",
                    headers=["Symbol", "Quantity"],
                    row_count=(5, "dynamic"),
                    col_count=2,
                    max_height=300,
                    elem_classes=["dataframe-fix-small"],
                )
            with gr.Row():
                self.transactions_table = gr.Dataframe(
                    value=self.trader.get_transactions_df,
                    label="Recent Transactions",
                    headers=["Timestamp", "Symbol", "Quantity", "Price", "Rationale"],
                    row_count=(5, "dynamic"),
                    col_count=5,
                    max_height=300,
                    elem_classes=["dataframe-fix"],
                )

        timer = gr.Timer(value=120)
        timer.tick(
            fn=self.refresh,
            inputs=[],
            outputs=[
                self.portfolio_value,
                self.chart,
                self.holdings_table,
                self.transactions_table,
            ],
            show_progress="hidden",
            queue=False,
        )
        log_timer = gr.Timer(value=0.5)
        log_timer.tick(
            fn=self.trader.get_logs,
            inputs=[self.log],
            outputs=[self.log],
            show_progress="hidden",
            queue=False,
        )

    def refresh(self):
        self.trader.reload()
        return (
            self.trader.get_portfolio_value(),
            self.trader.get_portfolio_value_chart(),
            self.trader.get_holdings_df(),
            self.trader.get_transactions_df(),
        )


# Main UI construction
def create_ui():
    """Create the main Gradio UI for the trading simulation"""

    traders = [
        Trader(trader_name, lastname, model_name)
        for trader_name, lastname, model_name in zip(names, lastnames, short_model_names)
    ]
    trader_views = [TraderView(trader) for trader in traders]

    with gr.Blocks(
        title="Traders", css=css, js=js, theme=gr.themes.Default(primary_hue="sky"), fill_width=True
    ) as ui:
        with gr.Row():
            for trader_view in trader_views:
                trader_view.make_ui()

    return ui


if __name__ == "__main__":
    ui = create_ui()
    ui.launch(inbrowser=True)

# Đây là file app.py (hoặc ui.py), đóng vai trò là lớp giao diện người dùng (Presentation Layer). Nó sử dụng thư viện Gradio để biến toàn bộ dữ liệu thô từ cơ sở dữ liệu và các Agent thành một Dashboard tài chính trực quan, cập nhật thời gian thực.

# 1. Ý nghĩa tổng thể
# Đoạn code này hiện thực hóa toàn bộ hệ thống bằng một giao diện web. Nó cho phép bạn:

# Theo dõi trực quan: Xem danh mục đầu tư, biểu đồ lợi nhuận, và lịch sử giao dịch của tất cả các "trader" cùng lúc.

# Quan sát hành vi: Xem các log hành động của Agent chạy theo thời gian thực (nhờ gr.Timer).

# Trải nghiệm: Tự động làm mới dữ liệu mà không cần tải lại trang web.

# 2. Giải thích chi tiết các thành phần chính
# A. Lớp Trader (Giao diện Data Provider)
# Đây không phải là Trader trong trader.py (logic chạy Agent), mà là Trader phiên bản dành cho giao diện.

# get_portfolio_value_chart: Sử dụng Plotly để vẽ biểu đồ đường (line chart) biểu diễn sự biến động giá trị tài sản qua thời gian.

# get_holdings_df / get_transactions_df: Chuyển đổi dữ liệu từ danh sách Python sang pandas.DataFrame, giúp Gradio hiển thị bảng dữ liệu cực kỳ đẹp mắt và dễ quản lý.

# get_logs: Hàm này rất hay ở chỗ nó dùng mapper (đã định nghĩa trong code) để tô màu cho log (ví dụ: Log về "tài khoản" màu đỏ, "agent" màu xanh) giúp bạn dễ dàng quét bằng mắt các hành động của AI.

# B. Lớp TraderView (Giao diện hiển thị)
# Đây là cách tổ chức giao diện theo cụm.

# Cấu trúc: Mỗi TraderView định nghĩa một cột (gr.Column) chứa tiêu đề, biểu đồ, bảng holdings, bảng giao dịch và log.

# gr.Timer: Đây là "nhịp đập" của giao diện.

# timer (120s): Cứ 2 phút sẽ reload lại dữ liệu biểu đồ và bảng giá.

# log_timer (0.5s): Cứ nửa giây sẽ cập nhật log mới từ cơ sở dữ liệu. Điều này tạo cảm giác hệ thống đang "sống" và làm việc rất tích cực.

# C. Hàm khởi tạo create_ui
# gr.Blocks: Đây là thành phần gốc của Gradio. Nó cho phép bạn sắp xếp các hàng (Row) và cột (Column) một cách linh hoạt.

# fill_width=True: Đảm bảo dashboard chiếm toàn bộ chiều ngang màn hình, tối ưu không gian hiển thị cho 4 Trader cùng một lúc.

# css và js: Nhúng các cấu hình từ util.py (đã giải thích ở phần trước) để ép buộc Dark Mode và các hiệu ứng màu sắc.

# 3. Tại sao cấu trúc này lại hiệu quả?
# Cô lập hóa: Bạn thấy mỗi Trader có một TraderView riêng. Điều này có nghĩa là bạn có thể thêm bao nhiêu Trader tùy ý vào danh sách names trong file trading_floor.py, và giao diện sẽ tự động co giãn (for trader_view in trader_views: ...) để hiển thị hết.

# Tính đồng bộ: Nhờ sử dụng Database làm nguồn dữ liệu duy nhất, UI không bao giờ xung đột với các Agent đang chạy ngầm. UI chỉ đơn giản là "đọc" những gì Database đang ghi lại.

# Lưu ý khi sử dụng:
# Khi bạn chạy python app.py, nó sẽ mở một trình duyệt. Hãy chú ý:

# Biểu đồ: Nếu Account.portfolio_value_time_series đang trống, biểu đồ sẽ chưa xuất hiện dữ liệu ngay (cần chờ Agent thực hiện ít nhất một giao dịch).

# Log: Nếu log chạy quá nhanh, bạn có thể tăng thời gian log_timer để tiết kiệm tài nguyên CPU.