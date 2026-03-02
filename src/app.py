"""
中国各省 GDP 数据可视化看板
"""

import streamlit as st
from streamlit_echarts import st_echarts, Map
import json
import pandas as pd

st.set_page_config(
    page_title="中国各省 GDP 数据看板",
    page_icon="📊",
    layout="wide",
)

# GeoJSON 全称 → GDP 数据简称
PROVINCE_NAME_MAP = {
    "北京市": "北京", "天津市": "天津", "河北省": "河北", "山西省": "山西",
    "内蒙古自治区": "内蒙古", "辽宁省": "辽宁", "吉林省": "吉林", "黑龙江省": "黑龙江",
    "上海市": "上海", "江苏省": "江苏", "浙江省": "浙江", "安徽省": "安徽",
    "福建省": "福建", "江西省": "江西", "山东省": "山东", "河南省": "河南",
    "湖北省": "湖北", "湖南省": "湖南", "广东省": "广东", "广西壮族自治区": "广西",
    "海南省": "海南", "重庆市": "重庆", "四川省": "四川", "贵州省": "贵州",
    "云南省": "云南", "西藏自治区": "西藏", "陕西省": "陕西", "甘肃省": "甘肃",
    "青海省": "青海", "宁夏回族自治区": "宁夏", "新疆维吾尔自治区": "新疆",
    "台湾省": "台湾", "香港特别行政区": "香港", "澳门特别行政区": "澳门",
    "南海诸岛": "海南", "东沙群岛": "海南", "西沙群岛": "海南",
    "中沙群岛": "海南", "南沙群岛": "海南",
}

# 南海诸岛等无独立 GDP 数据的区域，排除在系列数据之外
_ISLAND_FEATURES = {"南海诸岛", "东沙群岛", "西沙群岛", "中沙群岛", "南沙群岛"}


@st.cache_data
def load_gdp_data():
    with open("data/gdp_data.json", "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_china_geo():
    with open("data/china_geo.json", "r", encoding="utf-8") as f:
        return json.load(f)


def get_short_name(full_name: str) -> str:
    return PROVINCE_NAME_MAP.get(full_name, full_name)


gdp_data = load_gdp_data()
china_geo = load_china_geo()
gdp_2024 = {p: data["2024"] for p, data in gdp_data.items()}
provinces = list(gdp_data.keys())

if "selected_province" not in st.session_state:
    st.session_state.selected_province = "广东"

# ── 标题 ──────────────────────────────────────────────────────────────────────
st.title("🌏 中国各省 GDP 数据可视化看板")

# ── 年份选择 ──────────────────────────────────────────────────────────────────
selected_year = st.selectbox(
    "选择年份查看地图分布",
    [str(y) for y in range(2024, 2014, -1)],
    index=0,
    key="year_selector",
)

gdp_selected_year = {p: data[selected_year] for p, data in gdp_data.items()}

# ── 系列数据 ──────────────────────────────────────────────────────────────────
series_data = []
for full_name, short_name in PROVINCE_NAME_MAP.items():
    if full_name not in _ISLAND_FEATURES and short_name in gdp_selected_year:
        item = {"name": full_name, "value": gdp_selected_year.get(short_name, 0)}
        if short_name == "广东":
            item["selected"] = True
        series_data.append(item)

echarts_options = {
    "tooltip": {"trigger": "item", "formatter": "{b}<br/>GDP：{c} 亿元"},
    "visualMap": {
        "min": min(gdp_selected_year.values()),
        "max": max(gdp_selected_year.values()),
        "text": ["高", "低"],
        "realtime": False,
        "calculable": True,
        "inRange": {"color": ["#FFFFCC", "#FFCC99", "#FF6666", "#CC3333", "#990000"]},
        "orient": "vertical",
        "left": "right",
        "bottom": "center",
    },
    "series": [{
        "name": f"{selected_year} 年 GDP",
        "type": "map",
        "map": "china_custom",
        "roam": True,
        "label": {"show": False},
        "emphasis": {
            "label": {"show": True, "fontSize": 12},
            "itemStyle": {"areaColor": "#FFA500"},
        },
        "select": {"itemStyle": {"areaColor": "#FF8C00"}},
        "data": series_data,
    }],
}

# ════════════════════════════════════════════════════════════════════════════
#  左右布局：地图 | 省份详情
# ════════════════════════════════════════════════════════════════════════════
col_map, col_detail = st.columns(2)

with col_map:
    clicked = st_echarts(
        options=echarts_options,
        events={"click": "function(params) { return params.name; }"},
        map=Map("china_custom", china_geo),
        height="600px",
        key="china_map",
    )

    # ── 地图点击检测 ─────────────────────────────────────────────────────────
    if isinstance(clicked, dict) and clicked.get("chart_event"):
        short_name = get_short_name(clicked["chart_event"])
        if short_name in gdp_data and short_name != st.session_state.selected_province:
            st.session_state.selected_province = short_name
            st.session_state["province_selector"] = short_name

with col_detail:
    # ════════════════════════════════════════════════════════════════════════
    #  @st.fragment：省份详情（局部刷新）
    # ════════════════════════════════════════════════════════════════════════
    @st.fragment
    def province_detail_fragment():
        current_idx = (
            provinces.index(st.session_state.selected_province)
            if st.session_state.selected_province in provinces
            else 0
        )
        selected_province = st.selectbox(
            "选择省份（或点击地图联动）",
            provinces,
            index=current_idx,
            key="province_selector",
        )

        if selected_province != st.session_state.selected_province:
            st.session_state.selected_province = selected_province

        province = st.session_state.selected_province


        st.markdown(f"#### 📊 {province} GDP 详情")
        province_data = gdp_data[province]
        years_list = list(province_data.keys())
        values = list(province_data.values())

        growth_rates = [
            round((values[i] - values[i - 1]) / values[i - 1] * 100, 2)
            for i in range(1, len(values))
        ]

        # 自定义指标卡片样式
        metric_style = """
        <style>
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 12px;
            padding: 16px 20px;
            color: white;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .metric-label {
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 4px;
        }
        .metric-value {
            font-size: 24px;
            font-weight: bold;
        }
        .metric-unit {
            font-size: 14px;
            color: rgba(255,255,255,0.7);
            margin-left: 4px;
        }
        .metric-delta {
            font-size: 13px;
            margin-top: 4px;
            opacity: 0.85;
        }
        </style>
        """
        st.markdown(metric_style, unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">2024 年 GDP</div>
                <div><span class="metric-value">{values[-1]:,.0f}</span><span class="metric-unit">亿元</span></div>
                <!--div class="metric-delta">📈 {growth_rates[-1]:.2f}% (同比)</div-->
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
                <div class="metric-label">2015 年 GDP</div>
                <div><span class="metric-value">{values[0]:,.0f}</span><span class="metric-unit">亿元</span></div>
            </div>
            """, unsafe_allow_html=True)
        with m3:
            total_growth = (values[-1] - values[0]) / values[0] * 100
            st.markdown(f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                <div class="metric-label">10 年累计增长</div>
                <div><span class="metric-value">{total_growth:.1f}</span><span class="metric-unit">%</span></div>
            </div>
            """, unsafe_allow_html=True)

        chart_df = pd.DataFrame({"年份": years_list, "GDP(亿元)": values})
        st.bar_chart(chart_df, x="年份", y="GDP(亿元)", use_container_width=True)

        st.markdown("#### 📈 GDP 增长率对比（TOP 15）")
        growth_data = sorted(
            [
                (p, round((list(d.values())[-1] - list(d.values())[0]) / list(d.values())[0] * 100, 1))
                for p, d in gdp_data.items()
            ],
            key=lambda x: x[1],
            reverse=True,
        )[:15]
        growth_df = pd.DataFrame({
            "省份": [x[0] for x in reversed(growth_data)],
            "增长率 (%)": [x[1] for x in reversed(growth_data)],
        })
        st.bar_chart(growth_df, x="省份", y="增长率 (%)", use_container_width=True)

    province_detail_fragment()

# ── 底部数据表格 ──────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("#### 📋 各省 GDP 数据汇总")

df_rows = [{"排名": 0, "省份": p, **data} for p, data in gdp_data.items()]
df = pd.DataFrame(df_rows)
df = df.sort_values(by="2024", ascending=False)
df["排名"] = range(1, len(df) + 1)
df = df[["排名", "省份"] + [str(y) for y in range(2015, 2025)]]

st.dataframe(
    df.style.format({str(y): "{:,.0f}" for y in range(2015, 2025)}),
    use_container_width=True,
    height=450,
    hide_index=True,
)

st.markdown("---")
st.markdown("*数据来源：国家统计局 | 数据仅供参考*")