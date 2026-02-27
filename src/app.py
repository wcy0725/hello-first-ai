"""
中国各省 GDP 数据可视化看板
使用 folium 和 streamlit-folium 实现地图与下拉框联动

架构说明（st.fragment 最佳实践）：
  - 地图 + 点击检测：放在 fragment 外部
      * 点击地图 → st_folium 触发完整 app rerun
      * 在 fragment 外部更新 session_state，确保 selectbox 状态同步
  - 年份选择框：放在 fragment 外部（切换年份需重绘地图颜色）
  - 省份下拉列表框 + 详情：包装在 @st.fragment 内
      * 切换省份只触发 fragment 局部刷新，地图不重绘
"""

import streamlit as st
import folium
from streamlit_folium import st_folium
import json
import pandas as pd

st.set_page_config(
    page_title="中国各省 GDP 数据看板",
    page_icon="📊",
    layout="wide",
)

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


@st.cache_data
def load_gdp_data():
    with open("data/gdp_data.json", "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_china_geo():
    with open("data/china_geo.json", "r", encoding="utf-8") as f:
        return json.load(f)


def get_short_name(geojson_name):
    return PROVINCE_NAME_MAP.get(geojson_name, geojson_name)


def get_color(value):
    if value >= 100000:
        return "#990000"
    elif value >= 50000:
        return "#CC3333"
    elif value >= 30000:
        return "#FF6666"
    elif value >= 10000:
        return "#FFCC99"
    else:
        return "#FFFFCC"


gdp_data = load_gdp_data()
china_geo = load_china_geo()
gdp_2024 = {p: data["2024"] for p, data in gdp_data.items()}
provinces = list(gdp_data.keys())

if "selected_province" not in st.session_state:
    st.session_state.selected_province = "广东"

# ── 标题 ──────────────────────────────────────────────────────────────────────
st.title("🌏 中国各省 GDP 数据可视化看板")
st.markdown(
    "点击地图上的省份，下方下拉列表框将**自动联动**更新"
    "（地图在 fragment 外，省份选择器与详情在 `@st.fragment` 内）"
)

# ── 年份选择（fragment 外，切换年份触发完整 rerun 重绘地图颜色）────────────────
col_year, _ = st.columns([1, 3])
with col_year:
    selected_year = st.selectbox(
        "选择年份查看地图分布",
        [str(y) for y in range(2024, 2014, -1)],
        index=0,
        key="year_selector",
    )

# ── 构建并渲染地图（fragment 外）──────────────────────────────────────────────
gdp_selected_year = {p: data[selected_year] for p, data in gdp_data.items()}


def style_function(feature):
    name = feature["properties"].get("name", "")
    value = gdp_selected_year.get(get_short_name(name), 0)
    return {
        "fillColor": get_color(value) if value > 0 else "#CCCCCC",
        "color": "#333",
        "weight": 0.8,
        "fillOpacity": 0.85,
    }


def highlight_function(feature):
    return {"fillColor": "#FFA500", "fillOpacity": 1, "color": "#333", "weight": 1.5}


m = folium.Map(
    location=[35.8617, 104.1954],
    zoom_start=4,
    min_zoom=3,
    max_zoom=10,
    prefer_canvas=True,
)
folium.GeoJson(
    china_geo,
    name="choropleth",
    style_function=style_function,
    highlight_function=highlight_function,
    tooltip=folium.GeoJsonTooltip(fields=["name"], aliases=["省份"], localize=True),
    zoom_on_click=False,
).add_to(m)

legend_html = """
<div style="position:fixed;bottom:30px;left:10px;width:150px;height:140px;
            background:white;border:2px solid grey;z-index:9999;
            font-size:12px;padding:10px;border-radius:5px;">
    <p style="margin:0 0 8px;font-weight:bold;">GDP (亿元)</p>
    <p style="margin:3px 0;"><span style="background:#990000;width:14px;height:14px;display:inline-block;"></span> &gt;10 万亿</p>
    <p style="margin:3px 0;"><span style="background:#CC3333;width:14px;height:14px;display:inline-block;"></span> 5–10 万亿</p>
    <p style="margin:3px 0;"><span style="background:#FF6666;width:14px;height:14px;display:inline-block;"></span> 3–5 万亿</p>
    <p style="margin:3px 0;"><span style="background:#FFCC99;width:14px;height:14px;display:inline-block;"></span> 1–3 万亿</p>
    <p style="margin:3px 0;"><span style="background:#FFFFCC;width:14px;height:14px;display:inline-block;"></span> &lt;1 万亿</p>
</div>"""
m.get_root().html.add_child(folium.Element(legend_html))

map_output = st_folium(
    m,
    width=1200,
    height=600,
    key="china_map",
    # 此版本 streamlit_folium 不支持 last_object_clicked_properties，
    # 使用 last_object_clicked_tooltip：前端 extractContent() 会将 tooltip HTML
    # 转为纯文本，其中包含省份全称（如"广东省"），从中匹配 PROVINCE_NAME_MAP
    returned_objects=["last_object_clicked_tooltip"],
)

# ── 地图点击检测（fragment 外）────────────────────────────────────────────────
tooltip_text = (map_output or {}).get("last_object_clicked_tooltip") or ""
if tooltip_text:
    for geojson_name, short_name in PROVINCE_NAME_MAP.items():
        if geojson_name in tooltip_text:
            if short_name in gdp_data and short_name != st.session_state.selected_province:
                st.session_state.selected_province = short_name
                st.session_state["province_selector"] = short_name
            break

st.markdown("---")

# ════════════════════════════════════════════════════════════════════════════
#  @st.fragment：省份下拉列表框 + 详情
#  - 切换省份只触发此 fragment 的局部刷新，地图和年份区域不重绘
#  - 地图点击时走完整 app rerun，session_state 已在上方更新，fragment 直接读新值
# ════════════════════════════════════════════════════════════════════════════
@st.fragment
def province_detail_fragment():
    col_select, _ = st.columns([1, 3])
    with col_select:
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

    # 下拉列表框手动切换时同步 session_state
    if selected_province != st.session_state.selected_province:
        st.session_state.selected_province = selected_province

    province = st.session_state.selected_province
    st.info(f"📍 当前选中：**{province}**")

    # ── 省份详情 ──
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"#### 📊 {province} GDP 详情")
        province_data = gdp_data[province]
        years_list = list(province_data.keys())
        values = list(province_data.values())

        growth_rates = [
            round((values[i] - values[i - 1]) / values[i - 1] * 100, 2)
            for i in range(1, len(values))
        ]

        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("2024 年 GDP", f"{values[-1]:,.0f} 亿元", f"{growth_rates[-1]:.2f}% (同比)")
        with m2:
            st.metric("2015 年 GDP", f"{values[0]:,.0f} 亿元")
        with m3:
            total_growth = (values[-1] - values[0]) / values[0] * 100
            st.metric("10 年累计增长", f"{total_growth:.1f}%")

        chart_df = pd.DataFrame({"年份": years_list, "GDP(亿元)": values})
        st.bar_chart(chart_df, x="年份", y="GDP(亿元)", use_container_width=True)

    with col2:
        st.markdown("#### 📈 GDP 增长率对比（TOP 15）")
        growth_data = sorted(
            [
                (
                    p,
                    round(
                        (list(d.values())[-1] - list(d.values())[0])
                        / list(d.values())[0]
                        * 100,
                        1,
                    ),
                )
                for p, d in gdp_data.items()
            ],
            key=lambda x: x[1],
            reverse=True,
        )[:15]

        growth_df = pd.DataFrame(
            {
                "省份": [x[0] for x in reversed(growth_data)],
                "增长率 (%)": [x[1] for x in reversed(growth_data)],
            }
        )
        st.bar_chart(growth_df, x="省份", y="增长率 (%)", use_container_width=True)

        st.markdown("##### 🏆 2024 年 GDP 排名 TOP 5")
        for i, (p, gdp) in enumerate(
            sorted(gdp_2024.items(), key=lambda x: x[1], reverse=True)[:5], 1
        ):
            medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][i - 1]
            st.markdown(f"{medal} **{p}**: {gdp:,.0f} 亿元")


province_detail_fragment()

# ── 底部数据表格（fragment 外，任何操作都不会触发它重渲染）────────────────────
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
