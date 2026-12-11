import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta

# 1. 页面基础配置（必须放在第一行）
st.set_page_config(page_title="电商销售数据看板", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")

# 2. 自定义 CSS 样式（让页面更好看，符合大屏规范）
st.markdown("""
<style>
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    [data-testid="stMetricValue"] { font-size: 2rem; color: #1f3a6e; font-weight: bold; }
    [data-testid="stMetricLabel"] { font-size: 1rem; color: #7a8699; }
    hr { margin-top: 1rem; margin-bottom: 1rem; }
</style>
""", unsafe_allow_html=True)

# 3. 读取并缓存数据
@st.cache_data
def load_data():
    df = pd.read_csv("data/sales_data.csv")
    df["订单日期"] = pd.to_datetime(df["订单日期"])
    return df

df = load_data()

# 4. 顶部标题与筛选区
st.title("📊 电商销售数据看板")
st.markdown("实验2 · 基于 Streamlit + Pandas + Plotly 的静态与动态数据看板")
st.divider()

# 使用三列布局放置筛选器
f_col1, f_col2, f_col3, f_col4 = st.columns(4)

with f_col1:
    date_range = st.date_input(
        "📅 选择日期范围",
        value=(df["订单日期"].min(), df["订单日期"].max()),
        min_value=df["订单日期"].min(),
        max_value=df["订单日期"].max()
    )
with f_col2:
    selected_cat = st.selectbox("🛒 商品类别", ["全部"] + df["商品类别"].unique().tolist())
with f_col3:
    selected_chan = st.selectbox("📡 销售渠道", ["全部"] + df["销售渠道"].unique().tolist())
with f_col4:
    selected_reg = st.selectbox("🗺️ 销售地区", ["全部"] + df["地区"].unique().tolist())

# 5. 数据过滤逻辑
filtered_df = df.copy()
if len(date_range) == 2:
    filtered_df = filtered_df[(filtered_df["订单日期"] >= pd.to_datetime(date_range[0])) &
                              (filtered_df["订单日期"] <= pd.to_datetime(date_range[1]))]
if selected_cat != "全部":
    filtered_df = filtered_df[filtered_df["商品类别"] == selected_cat]
if selected_chan != "全部":
    filtered_df = filtered_df[filtered_df["销售渠道"] == selected_chan]
if selected_reg != "全部":
    filtered_df = filtered_df[filtered_df["地区"] == selected_reg]

# 如果筛选后无数据，提示并停止
if filtered_df.empty:
    st.warning("⚠️ 当前筛选条件下没有数据，请调整筛选范围。")
    st.stop()

# 6. ① 数据概览区 (KPI)
st.markdown("### ① 数据概览")
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

total_sales = filtered_df["销售额"].sum()
total_profit = filtered_df["利润"].sum()
total_orders = len(filtered_df)
avg_price = filtered_df["销售额"].mean()
profit_rate = (total_profit / total_sales * 100) if total_sales > 0 else 0

kpi1.metric("总销售额", f"¥ {total_sales/10000:.1f} 万")
kpi2.metric("总利润", f"¥ {total_profit/10000:.1f} 万")
kpi3.metric("订单总数", f"{total_orders} 单")
kpi4.metric("平均客单价", f"¥ {avg_price:.0f}")
kpi5.metric("综合毛利率", f"{profit_rate:.1f} %")

st.divider()

# 7. ② 维度统计区
st.markdown("### ② 维度统计")
col_cat, col_chan = st.columns([1.2, 0.8])

with col_cat:
    # 分类对比柱状图
    cat_sales = filtered_df.groupby("商品类别")[["销售额", "利润"]].sum().reset_index().sort_values("销售额")
    fig_cat = px.bar(cat_sales, x="销售额", y="商品类别", orientation="h",
                     title="各品类 销售额/利润 对比", barmode="group",
                     color_discrete_sequence=["#4F8BF9", "#00C48C"])
    fig_cat.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=350, legend_title_text="")
    st.plotly_chart(fig_cat, width="stretch")

with col_chan:
    # 渠道环形图
    chan_sales = filtered_df.groupby("销售渠道")["销售额"].sum().reset_index()
    fig_chan = px.pie(chan_sales, values="销售额", names="销售渠道", hole=0.6,
                      title="销售渠道 销售额占比", color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_chan.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=350)
    st.plotly_chart(fig_chan, width="stretch")

# 8. ③ 趋势分析区
st.markdown("### ③ 趋势分析")
trend_df = filtered_df.groupby("订单日期")["销售额"].sum().reset_index()
# 计算7日移动平均
trend_df["7日均值"] = trend_df["销售额"].rolling(window=7, min_periods=1).mean()

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(x=trend_df["订单日期"], y=trend_df["销售额"], mode='lines',
                               name='日销售额', line=dict(color='#4F8BF9', width=2), fill='tozeroy', fillcolor='rgba(79,139,249,0.1)'))
fig_trend.add_trace(go.Scatter(x=trend_df["订单日期"], y=trend_df["7日均值"], mode='lines',
                               name='7日移动平均', line=dict(color='#FFA726', width=2, dash='dash')))
fig_trend.update_layout(height=350, margin=dict(l=0, r=0, t=30, b=0), hovermode="x unified", legend=dict(orientation="h", y=1.1, x=1, xanchor="right"))
st.plotly_chart(fig_trend, width="stretch")

st.divider()

# 9. ④ 进阶多维分析 (热力图、仪表盘)
st.markdown("### ④ 进阶多维分析")
col_heat, col_gauge = st.columns([1.5, 1])

with col_heat:
    # 地区 x 类别 热力图
    heat_data = filtered_df.pivot_table(index="地区", columns="商品类别", values="销售额", aggfunc="sum", fill_value=0)
    fig_heat = px.imshow(heat_data, text_auto=".2s", aspect="auto",
                         title="地区 × 品类 销售额热力图", color_continuous_scale="Blues")
    fig_heat.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=350, coloraxis_showscale=False)
    st.plotly_chart(fig_heat, width="stretch")

with col_gauge:
    # 销售目标仪表盘 (设定目标为实际销售额的1.2倍)
    target = total_sales * 1.2 if total_sales > 0 else 10000
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = total_sales,
        title = {'text': "销售额目标完成度"},
        number = {'suffix': " 元"},
        gauge = {
            'axis': {'range': [None, target]},
            'bar': {'color': "#4F8BF9"},
            'steps': [
                {'range': [0, target*0.6], 'color': "#eef4ff"},
                {'range': [target*0.6, target*0.9], 'color': "#dbe8ff"},
                {'range': [target*0.9, target], 'color': "#c8e6d5"}
            ],
            'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': target}
        }
    ))
    fig_gauge.update_layout(height=350, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig_gauge, width="stretch")

# 10. ⑤ 数据预警功能
st.markdown("### ⑤ 数据预警与异常监控")
if profit_rate < 15:
    st.error(f"🚨 **利润率预警**：当前综合毛利率仅为 {profit_rate:.1f}%，已低于正常阈值(15%)，请关注成本结构！")
else:
    st.success(f"✅ **利润率正常**：当前综合毛利率为 {profit_rate:.1f}%，处于健康区间。")

if avg_price < 500:
    st.warning(f"⚠️ **客单价预警**：当前平均客单价为 ¥{avg_price:.0f}，偏低，建议开展组合营销。")

st.divider()

# 11. ⑥ 明细数据区
st.markdown("### ⑥ 明细数据区")
# 数据导出按钮
csv = filtered_df.to_csv(index=False).encode('utf-8-sig')
st.download_button(
    label="⬇ 导出当前筛选数据 (CSV)",
    data=csv,
    file_name='exported_sales_data.csv',
    mime='text/csv',
)

# 展示表格 (隐藏部分列，只显示100条防止卡顿)
display_cols = ["订单编号", "订单日期", "商品类别", "销售渠道", "地区", "单价", "销量", "销售额", "利润"]
st.dataframe(filtered_df[display_cols].sort_values("订单日期", ascending=False).head(100), width="stretch")