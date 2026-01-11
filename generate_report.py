# -*- coding: utf-8 -*-
import akshare as ak
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import os

def fetch_stock_data(stock_code):
    print(f"Fetching data for {stock_code}...")
    data = {}
    
    # 1. Spot Data
    is_a_share = len(stock_code) == 6 and stock_code[0] in '6030'
    spot = None
    if is_a_share:
        try:
            spot_df = ak.stock_zh_a_spot_em()
            spot_df["代码"] = spot_df["代码"].astype(str)
            spot = spot_df[spot_df["代码"] == stock_code].iloc[0] if not spot_df.empty else None
        except Exception as e:
            print(f"Error getting spot data: {e}")
    else:
        try:
            spot_df = ak.stock_hk_spot_em()
            spot_df["代码"] = spot_df["代码"].astype(str)
            spot = spot_df[spot_df["代码"] == stock_code].iloc[0] if not spot_df.empty else None
        except Exception as e:
            print(f"Error getting HK spot data: {e}")
    data['spot'] = spot

    # 2. History Data
    hist = None
    if is_a_share:
        try:
            hist = ak.stock_zh_a_hist(symbol=stock_code, period="daily", adjust="qfq")
        except Exception as e:
            print(f"Error getting history data: {e}")
    else:
        try:
            hist = ak.stock_hk_hist(symbol=stock_code)
        except Exception as e:
            print(f"Error getting HK history data: {e}")
    
    if hist is not None and not hist.empty:
        hist["日期"] = pd.to_datetime(hist["日期"])
        one_year_ago = datetime.now() - timedelta(days=365)
        hist = hist[hist["日期"] >= one_year_ago].copy()
    data['hist'] = hist

    # 3. Fund Flow
    flow = None
    if is_a_share:
        try:
            flow = ak.stock_individual_fund_flow(stock=stock_code)
            flow = flow.tail(10)
        except Exception as e:
            print(f"Error getting fund flow data: {e}")
    data['flow'] = flow

    # 4. Financial Summary
    finance_summary = None
    try:
        finance = ak.stock_financial_abstract(symbol=stock_code)
        if not finance.empty:
            finance_summary = finance.iloc[:, :4]
    except Exception as e:
        print(f"Error getting financial data: {e}")
    data['finance_summary'] = finance_summary
    
    return data

def generate_html_report(code, data):
    spot = data['spot']
    hist = data['hist']
    flow = data['flow']
    finance_summary = data['finance_summary']
    
    if spot is None:
        print("No spot data found, cannot generate report.")
        return None

    name = spot.get("名称", "未知股票")
    price = spot.get("最新价", "—")
    pct_change_str = str(spot.get("涨跌幅", "—"))
    
    # Color logic
    header_color = "grey"
    try:
        val = float(pct_change_str.strip('%').replace('+', ''))
        if val > 0: header_color = "#d90000" # Red
        elif val < 0: header_color = "#008000" # Green
        
        # Add % if missing
        if "%" not in pct_change_str:
            pct_change_str += "%"
        # Add + if positive
        if val > 0 and not pct_change_str.startswith("+"):
            pct_change_str = "+" + pct_change_str
    except: pass

    # Charts
    chart_html = ""
    if hist is not None and not hist.empty:
        # Convert date to string for better compatibility in simple HTML if needed, 
        # but Plotly handles datetime objects well.
        fig_price = px.line(hist, x="日期", y="收盘", title="收盘价", hover_data=["开盘", "最高", "最低", "成交量"])
        fig_price.update_traces(line_color="#1f77b4")
        # Use CDN for offline viewing without huge file size, or include=True for full offline
        chart_html += fig_price.to_html(full_html=False, include_plotlyjs='cdn')
    
    flow_html = ""
    if flow is not None and not flow.empty:
        colors = ['red' if x > 0 else 'green' for x in flow["主力净流入-净额"]]
        fig_flow = px.bar(flow, x="日期", y="主力净流入-净额")
        fig_flow.update_traces(marker_color=colors)
        flow_html += fig_flow.to_html(full_html=False, include_plotlyjs='cdn')

    # Tables
    finance_html = ""
    if finance_summary is not None:
        finance_html = finance_summary.to_html(index=False, classes="table", border=0)

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>{name} ({code}) - 股票分析报告</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; color: #333; background-color: #fff; }}
            .header {{ border-bottom: 1px solid #eee; padding-bottom: 20px; margin-bottom: 20px; }}
            .stock-title {{ font-size: 28px; font-weight: bold; margin: 0; }}
            .price-block {{ display: flex; align-items: baseline; margin-top: 10px; }}
            .price {{ font-size: 36px; font-weight: bold; margin-right: 15px; color: {header_color}; }}
            .change {{ font-size: 24px; font-weight: bold; color: {header_color}; }}
            .update-time {{ color: #666; font-size: 14px; margin-top: 5px; }}
            
            .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin: 30px 0; }}
            .card {{ border: 1px solid #e0e0e0; padding: 15px; border-radius: 8px; text-align: center; background: #f9f9f9; }}
            .card-label {{ color: #666; font-size: 14px; margin-bottom: 5px; }}
            .card-value {{ font-size: 20px; font-weight: bold; }}
            
            .section {{ margin: 40px 0; }}
            .section-title {{ font-size: 20px; font-weight: bold; margin-bottom: 15px; border-left: 4px solid #ff4b4b; padding-left: 10px; }}
            
            table.table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            table.table th {{ background-color: #f0f2f6; padding: 10px; text-align: left; font-weight: 600; }}
            table.table td {{ border-bottom: 1px solid #eee; padding: 10px; }}
            
            .footer {{ margin-top: 50px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; color: #888; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div class="stock-title">{name} ({code})</div>
            <div class="price-block">
                <span class="price">{price}</span>
                <span class="change">{pct_change_str}</span>
            </div>
            <div class="update-time">更新时间: {spot.get('更新时间', datetime.now().strftime('%Y-%m-%d %H:%M'))}</div>
        </div>

        <div class="grid">
            <div class="card"><div class="card-label">总市值</div><div class="card-value">{spot.get("总市值", "—")}</div></div>
            <div class="card"><div class="card-label">市盈率(动)</div><div class="card-value">{spot.get("市盈率-动态", "—")}</div></div>
            <div class="card"><div class="card-label">市净率</div><div class="card-value">{spot.get("市净率", "—")}</div></div>
            <div class="card"><div class="card-label">换手率</div><div class="card-value">{spot.get("换手率", "—")}</div></div>
        </div>

        <div class="section">
            <div class="section-title">历史价格走势 (1年)</div>
            {chart_html}
        </div>

        <div class="section" style="display: flex; gap: 30px;">
            <div style="flex: 1;">
                <div class="section-title">主力资金流向 (10天)</div>
                {flow_html}
            </div>
            <div style="flex: 1;">
                <div class="section-title">财务摘要</div>
                {finance_html}
            </div>
        </div>

        <div class="footer">
            Generated by Stock Viewer • Data from AKShare • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </body>
    </html>
    """
    return html_content

if __name__ == "__main__":
    # Default demo code
    demo_code = "688347"
    print(f"Generating report for {demo_code}...")
    
    data = fetch_stock_data(demo_code)
    html_content = generate_html_report(demo_code, data)
    
    if html_content:
        filename = f"stock_report_{demo_code}.html"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Successfully generated: {os.path.abspath(filename)}")
    else:
        print("Failed to generate report.")
