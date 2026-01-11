# -*- coding: utf-8 -*-
# 文件名: stock_viewer_demo.py
# 运行方式: streamlit run stock_viewer_demo.py

import streamlit as st
import akshare as ak
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="股票小助手 - Yahoo Finance 风格", layout="wide")

# ---------------------------
# 页面标题与说明
# ---------------------------
st.title("📊 股票小助手 - 像 Yahoo Finance 一样简单")
st.markdown("输入股票代码（A股6位数字 / 港股5位数字），看看它现在什么情况～")
st.caption("数据来源：AKShare（实时数据可能有15分钟延迟） | 仅供学习交流，不构成投资建议")

# ---------------------------
# 初始化 Session State
# ---------------------------
if 'search_clicked' not in st.session_state:
    st.session_state.search_clicked = False
if 'current_code' not in st.session_state:
    st.session_state.current_code = ""

# ---------------------------
# 输入区域
# ---------------------------
col_input, col_btn = st.columns([4, 1])
with col_input:
    # 如果 session 中有 code，使用它作为默认值，但允许用户修改
    input_code = st.text_input("股票代码", value=st.session_state.current_code, placeholder="例如：688347 或 00700", max_chars=6)

with col_btn:
    # 按钮回调
    def on_click_query():
        st.session_state.search_clicked = True
        st.session_state.current_code = input_code

    query_btn = st.button("查询", type="primary", use_container_width=True, on_click=on_click_query)

# 使用 session state 判断是否显示数据
if st.session_state.search_clicked and st.session_state.current_code:
    code = st.session_state.current_code
    
    # 缓存数据获取函数，避免重复加载
    @st.cache_data(ttl=300) # 缓存5分钟
    def fetch_stock_data(stock_code):
        data = {}
        # --------------- 1. 判断市场 & 获取实时行情 ---------------
        is_a_share = len(stock_code) == 6 and stock_code[0] in '6030'
        data['is_a_share'] = is_a_share
        
        spot = None
        if is_a_share:
            try:
                spot_df = ak.stock_zh_a_spot_em()
                # Ensure code is string for comparison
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

        # --------------- 2. 获取历史价格（最近1年） ---------------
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

        # --------------- 3. 资金流向（最近10天） ---------------
        flow = None
        if is_a_share:
            try:
                flow = ak.stock_individual_fund_flow(stock=stock_code)
                flow = flow.tail(10)
            except Exception as e:
                print(f"Error getting fund flow data: {e}")
        data['flow'] = flow

        # --------------- 4. 简单财务摘要（最近几个报告期） ---------------
        finance_summary = None
        try:
            finance = ak.stock_financial_abstract(symbol=stock_code)
            if not finance.empty:
                finance_summary = finance.iloc[:, :4]  # Take first few columns
        except Exception as e:
            print(f"Error getting financial data: {e}")
        data['finance_summary'] = finance_summary
        
        return data

    with st.spinner("正在获取最新数据..."):
        stock_data = fetch_stock_data(code)
        spot = stock_data['spot']
        hist = stock_data['hist']
        flow = stock_data['flow']
        finance_summary = stock_data['finance_summary']

    # ---------------------------
    # 显示结果
    # ---------------------------
    if spot is None:
        st.error("抱歉，没找到这只股票～请检查代码是否正确")
    else:
        name = spot.get("名称", "未知股票")
        price = spot.get("最新价", "—")
        pct_change = spot.get("涨跌幅", "—")
        
        # 格式化涨跌幅
        pct_change_str = str(pct_change)
        if "%" not in pct_change_str and pct_change_str != "—":
            try:
                # 尝试转为浮点数看是否需要添加%
                float(pct_change_str)
                pct_change_str += "%"
            except:
                pass
        
        # 颜色逻辑：A股习惯，红涨绿跌
        color = "grey"
        try:
            val_str = pct_change_str.strip('%').replace('+', '')
            val = float(val_str)
            if val > 0:
                color = "red"  # 上涨为红
                if not pct_change_str.startswith("+"):
                    pct_change_str = "+" + pct_change_str
            elif val < 0:
                color = "green" # 下跌为绿
        except:
            pass
        
        st.markdown(f"<h1 style='color:{color};'>{price}　{pct_change_str}</h1>", unsafe_allow_html=True)
        st.caption(f"最新更新：{spot.get('更新时间', '未知')}")

        # 估值卡片
        st.subheader("关键指标一览")
        metrics_cols = st.columns(4)
        with metrics_cols[0]:
            st.metric("总市值", spot.get("总市值", "—"), border=True)
        with metrics_cols[1]:
            st.metric("市盈率(动)", spot.get("市盈率-动态", "—"), border=True)
        with metrics_cols[2]:
            st.metric("市净率", spot.get("市净率", "—"), border=True)
        with metrics_cols[3]:
            st.metric("换手率", spot.get("换手率", "—"), border=True)

        # 历史价格图
        if hist is not None and not hist.empty:
            st.subheader("历史价格走势（前复权） - 最近1年")
            fig_price = px.line(hist, x="日期", y="收盘", title="收盘价",
                               hover_data=["开盘", "最高", "最低", "成交量"])
            fig_price.update_traces(line_color="#1f77b4")
            st.plotly_chart(fig_price, use_container_width=True)
        else:
            st.info("暂无历史价格数据")

        # 资金流向 & 财务摘要（并排）
        col_left, col_right = st.columns(2)
        
        with col_left:
            if flow is not None and not flow.empty:
                st.subheader("最近10天主力资金流向")
                # A股习惯：红涨（流入）绿跌（流出），这里根据数值正负设定颜色
                # 净流入 > 0 显示红色， < 0 显示绿色
                colors = ['red' if x > 0 else 'green' for x in flow["主力净流入-净额"]]
                fig_flow = px.bar(flow, x="日期", y="主力净流入-净额")
                fig_flow.update_traces(marker_color=colors)
                st.plotly_chart(fig_flow, use_container_width=True)
            else:
                st.info("暂无资金流向数据")

        with col_right:
            if finance_summary is not None and not finance_summary.empty:
                st.subheader("财务摘要（最近报告期）")
                st.dataframe(finance_summary, use_container_width=True, hide_index=True)
            else:
                st.info("暂无财务数据")

        # 一句话总结（极简规则版）
        st.subheader("一句话总结")
        try:
            val_change = float(pct_change_str.strip('%').replace('+', ''))
            direction = "上涨" if val_change > 0 else "下跌"
            pct_abs = abs(val_change)
        except:
            direction = "波动"
            pct_abs = "—"

        flow_text = "资金还在流入" if flow is not None and flow["主力净流入-净额"].mean() > 0 else "资金在流出"
        st.info(f"今天{direction}了 {pct_abs}%，目前价格{price}元附近。最近{flow_text}，估值偏高，继续观察为宜。")

        # 下载按钮
        st.subheader("数据下载")
        download_data = {
            "实时快照": pd.DataFrame([spot]),
            "历史价格": hist,
            "资金流向": flow,
            "财务摘要": finance_summary
        }
        download_data = {k: v for k, v in download_data.items() if v is not None and not v.empty}

        if download_data:
            # Create a BytesIO buffer for the Excel file
            import io
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                # 写入每个数据到不同的sheet，避免合并造成的列不对齐和缺失值
                for name, df in download_data.items():
                    # 格式化日期列
                    if "日期" in df.columns:
                        try:
                            df["日期"] = pd.to_datetime(df["日期"]).dt.strftime('%Y-%m-%d')
                        except:
                            pass
                    
                    # 截断 sheet 名称以符合 Excel 限制 (31字符)
                    sheet_name = name[:31]
                    df.to_excel(writer, index=False, sheet_name=sheet_name)
                    
                    # 尝试自动调整列宽 (简单估算)
                    worksheet = writer.sheets[sheet_name]
                    for idx, col in enumerate(df.columns):
                        max_len = max(
                            df[col].astype(str).map(len).max(),
                            len(str(col))
                        ) + 2
                        worksheet.column_dimensions[chr(65 + idx)].width = min(max_len, 50) # 限制最大宽度

            col_dl_1, col_dl_2 = st.columns(2)
            with col_dl_1:
                st.download_button(
                    label="📥 下载全部数据（Excel）",
                    data=buffer.getvalue(),
                    file_name=f"{code}_股票数据_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            
            with col_dl_2:
                # Generate HTML Report
                def generate_html_report(code, spot, hist, flow, finance_summary):
                    name = spot.get("名称", "未知股票")
                    price = spot.get("最新价", "—")
                    pct_change_str = str(spot.get("涨跌幅", "—"))
                    
                    # Color logic for header
                    header_color = "grey"
                    try:
                        val = float(pct_change_str.strip('%').replace('+', ''))
                        if val > 0: header_color = "#d90000" # Red
                        elif val < 0: header_color = "#008000" # Green
                    except: pass

                    # Charts to HTML
                    chart_html = ""
                    if hist is not None and not hist.empty:
                        fig_price = px.line(hist, x="日期", y="收盘", title="收盘价", hover_data=["开盘", "最高", "最低", "成交量"])
                        fig_price.update_traces(line_color="#1f77b4")
                        chart_html += fig_price.to_html(full_html=False, include_plotlyjs='cdn')
                    
                    flow_html = ""
                    if flow is not None and not flow.empty:
                        colors = ['red' if x > 0 else 'green' for x in flow["主力净流入-净额"]]
                        fig_flow = px.bar(flow, x="日期", y="主力净流入-净额")
                        fig_flow.update_traces(marker_color=colors)
                        flow_html += fig_flow.to_html(full_html=False, include_plotlyjs='cdn')

                    # Tables to HTML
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

                html_report = generate_html_report(code, spot, hist, flow, finance_summary)
                st.download_button(
                    label="🌏 下载离线HTML报告",
                    data=html_report,
                    file_name=f"{code}_分析报告_{datetime.now().strftime('%Y%m%d')}.html",
                    mime="text/html",
                    use_container_width=True
                )

else:
    st.info("请输入股票代码并点击查询按钮开始查看～")