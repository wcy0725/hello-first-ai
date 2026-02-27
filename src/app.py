"""
中国各省GDP数据可视化看板
支持点击地图省份查看GDP柱状图
"""

import streamlit as st
from streamlit_echarts import st_echarts
import json
import pandas as pd

# 页面配置
st.set_page_config(
    page_title="中国各省GDP数据看板",
    page_icon="📊",
    layout="wide"
)

# 加载GDP数据
@st.cache_data
def load_gdp_data():
    with open("data/gdp_data.json", "r", encoding="utf-8") as f:
        return json.load(f)

gdp_data = load_gdp_data()

# 标题
st.title("🌏 中国各省GDP数据可视化看板")
st.markdown("### 点击地图上的省份查看近10年GDP趋势")

# 获取2024年数据用于地图
gdp_2024 = {province: data["2024"] for province, data in gdp_data.items()}

# 创建会话状态存储选中的省份
if "selected_province" not in st.session_state:
    st.session_state.selected_province = "广东"

# === 第一行：地图 ===
st.markdown("#### 🗺️ 中国各省GDP分布图 (2024年)")

# 地图配置
map_options = {
    "title": {"text": "", "left": "center"},
    "tooltip": {
        "trigger": "item",
        "formatter": "{b}<br/>GDP: {c} 亿元"
    },
    "visualMap": {
        "min": min(gdp_2024.values()),
        "max": max(gdp_2024.values()),
        "left": "left",
        "top": "bottom",
        "text": ["高", "低"],
        "calculable": True,
        "inRange": {
            "color": ["#FFFFCC", "#FFCC99", "#FF6666", "#CC3333", "#990000"]
        }
    },
    "series": [{
        "name": "GDP (亿元)",
        "type": "map",
        "map": "china",
        "roam": True,
        "label": {"show": False},
        "emphasis": {
            "label": {"show": True, "color": "#fff"},
            "itemStyle": {"areaColor": "#FFA500"}
        },
        "data": [{"name": k, "value": v} for k, v in gdp_2024.items()]
    }]
}

# 点击事件处理
def on_click(params):
    if params.get("componentType") == "series" and params.get("name"):
        st.session_state.selected_province = params["name"]

# 渲染地图
events = {
    "click": on_click
}

st_echarts(
    options=map_options,
    events=events,
    height="600px",
    key="china_map"
)

# 显示当前选中的省份
st.info(f"📍 当前选中省份: **{st.session_state.selected_province}**")

# === 第二行：省份详情 ===
st.markdown("---")

# 创建两列布局
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("#### 📊 省份GDP详情")

    # 省份选择下拉框
    provinces = list(gdp_data.keys())
    selected_province = st.selectbox(
        "选择省份（或点击地图选择）",
        provinces,
        index=provinces.index(st.session_state.selected_province) if st.session_state.selected_province in provinces else 0
    )

    # 更新session state
    st.session_state.selected_province = selected_province

    if selected_province:
        province_data = gdp_data[selected_province]
        years_list = list(province_data.keys())
        values = list(province_data.values())

        # 计算增长率
        growth_rates = []
        for i in range(1, len(values)):
            growth = (values[i] - values[i-1]) / values[i-1] * 100
            growth_rates.append(round(growth, 2))

        # 显示关键指标
        metric_col1, metric_col2, metric_col3 = st.columns(3)
        with metric_col1:
            st.metric(
                label="2024年GDP",
                value=f"{values[-1]:,.0f} 亿元",
                delta=f"{growth_rates[-1]:.2f}% (同比)"
            )
        with metric_col2:
            st.metric(
                label="2015年GDP",
                value=f"{values[0]:,.0f} 亿元"
            )
        with metric_col3:
            total_growth = (values[-1] - values[0]) / values[0] * 100
            st.metric(
                label="10年累计增长",
                value=f"{total_growth:.1f}%"
            )

        # 创建柱状图配置
        bar_options = {
            "title": {"text": f"{selected_province} 近10年GDP趋势", "left": "center"},
            "tooltip": {
                "trigger": "axis",
                "formatter": "{b}年<br/>GDP: {c} 亿元"
            },
            "xAxis": {
                "type": "category",
                "data": years_list,
                "axisLabel": {"rotate": 45},
                "name": "年份"
            },
            "yAxis": {
                "type": "value",
                "name": "亿元"
            },
            "series": [{
                "name": "GDP",
                "type": "bar",
                "data": values,
                "itemStyle": {"color": "#5470C6"},
                "label": {"show": False}
            }],
            "grid": {
                "left": "10%",
                "right": "10%",
                "bottom": "15%",
                "top": "15%"
            }
        }

        st_echarts(options=bar_options, height="350px", key="province_bar")

with col2:
    st.markdown("#### 📈 GDP增长率对比")

    # 创建增长率对比柱状图
    growth_data = []
    for province, data in gdp_data.items():
        vals = list(data.values())
        growth = (vals[-1] - vals[0]) / vals[0] * 100
        growth_data.append((province, round(growth, 1)))

    # 排序取前15
    growth_data.sort(key=lambda x: x[1], reverse=True)
    top_15 = growth_data[:15]

    growth_bar_options = {
        "title": {"text": "10年GDP累计增长率 TOP 15", "left": "center"},
        "tooltip": {
            "trigger": "axis",
            "formatter": "{b}<br/>增长率: {c}%"
        },
        "grid": {
            "left": "25%",
            "right": "10%",
            "bottom": "15%",
            "top": "15%"
        },
        "xAxis": {
            "type": "value",
            "name": "增长率 (%)"
        },
        "yAxis": {
            "type": "category",
            "data": [x[0] for x in reversed(top_15)],
            "axisLabel": {"interval": 0}
        },
        "series": [{
            "name": "增长率",
            "type": "bar",
            "data": [x[1] for x in reversed(top_15)],
            "itemStyle": {"color": "#91CC75"},
            "label": {
                "show": True,
                "position": "right",
                "formatter": "{c}%"
            }
        }]
    }

    st_echarts(options=growth_bar_options, height="350px", key="growth_bar")

    # 排名信息
    st.markdown("##### 🏆 2024年GDP排名 TOP 5")
    sorted_2024 = sorted(gdp_2024.items(), key=lambda x: x[1], reverse=True)[:5]
    for i, (province, gdp) in enumerate(sorted_2024, 1):
        medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][i-1]
        st.markdown(f"{medal} **{province}**: {gdp:,.0f} 亿元")

# === 底部数据表格 ===
st.markdown("---")
st.markdown("#### 📋 各省GDP数据汇总")

# 创建数据框
df_data = []
for province, data in gdp_data.items():
    row = {"排名": 0, "省份": province}
    row.update(data)
    df_data.append(row)

df = pd.DataFrame(df_data)
df = df.sort_values(by="2024", ascending=False)
df["排名"] = range(1, len(df) + 1)
df = df[["排名", "省份"] + [str(year) for year in range(2015, 2025)]]

st.dataframe(
    df.style.format({str(year): "{:,.0f}" for year in range(2015, 2025)}),
    use_container_width=True,
    height=450,
    hide_index=True
)

# 页脚
st.markdown("---")
st.markdown("*数据来源：国家统计局 | 数据仅供参考*")