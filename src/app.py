"""
中国各省 GDP 数据可视化看板
使用 folium 和 streamlit-folium 实现地图与下拉框联动
"""

import streamlit as st
import folium
from streamlit_folium import st_folium
import json
import pandas as pd

# 页面配置
st.set_page_config(
    page_title="中国各省 GDP 数据看板",
    page_icon="📊",
    layout="wide"
)

# 省份名称映射：GeoJSON 全称 -> GDP 数据简称
PROVINCE_NAME_MAP = {
    "北京市": "北京",
    "天津市": "天津",
    "河北省": "河北",
    "山西省": "山西",
    "内蒙古自治区": "内蒙古",
    "辽宁省": "辽宁",
    "吉林省": "吉林",
    "黑龙江省": "黑龙江",
    "上海市": "上海",
    "江苏省": "江苏",
    "浙江省": "浙江",
    "安徽省": "安徽",
    "福建省": "福建",
    "江西省": "江西",
    "山东省": "山东",
    "河南省": "河南",
    "湖北省": "湖北",
    "湖南省": "湖南",
    "广东省": "广东",
    "广西壮族自治区": "广西",
    "海南省": "海南",
    "重庆市": "重庆",
    "四川省": "四川",
    "贵州省": "贵州",
    "云南省": "云南",
    "西藏自治区": "西藏",
    "陕西省": "陕西",
    "甘肃省": "甘肃",
    "青海省": "青海",
    "宁夏回族自治区": "宁夏",
    "新疆维吾尔自治区": "新疆",
    "台湾省": "台湾",
    "香港特别行政区": "香港",
    "澳门特别行政区": "澳门",
    # 南海诸岛 -> 海南
    "南海诸岛": "海南",
    "东沙群岛": "海南",
    "西沙群岛": "海南",
    "中沙群岛": "海南",
    "南沙群岛": "海南"
}

# 加载 GDP 数据
@st.cache_data
def load_gdp_data():
    with open("data/gdp_data.json", "r", encoding="utf-8") as f:
        return json.load(f)

# 加载中国地图 GeoJSON
@st.cache_data
def load_china_geo():
    with open("data/china_geo.json", "r", encoding="utf-8") as f:
        return json.load(f)

gdp_data = load_gdp_data()
china_geo = load_china_geo()

# 标题
st.title("🌏 中国各省 GDP 数据可视化看板")
st.markdown("### 点击地图上的省份查看近 10 年 GDP 趋势")

# 获取 2024 年数据用于地图
gdp_2024 = {province: data["2024"] for province, data in gdp_data.items()}

# 初始化 session state
if "selected_province" not in st.session_state:
    st.session_state.selected_province = "广东"
if "last_clicked" not in st.session_state:
    st.session_state.last_clicked = None
if "last_clicked_props" not in st.session_state:
    st.session_state.last_clicked_props = {}

# 年份选择
col_year1, col_year2 = st.columns([1, 3])
with col_year1:
    selected_year = st.selectbox(
        "选择年份查看地图分布",
        [str(y) for y in range(2024, 2014, -1)],
        index=0
    )

# 获取选中年份数据
gdp_selected_year = {province: data[selected_year] for province, data in gdp_data.items()}

# 计算颜色和数值范围
min_val = min(gdp_selected_year.values())
max_val = max(gdp_selected_year.values())

def get_color(value):
    """根据 GDP 值返回颜色"""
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

def get_short_name(geojson_name):
    """将 GeoJSON 名称转换为 GDP 数据简称"""
    # 先检查是否是南海诸岛等特殊区域
    if geojson_name in PROVINCE_NAME_MAP:
        return PROVINCE_NAME_MAP[geojson_name]
    return geojson_name

# 创建 Folium 地图
m = folium.Map(
    location=[35.8617, 104.1954],  # 中国中心
    zoom_start=4,
    min_zoom=3,
    max_zoom=10,
    prefer_canvas=True
)

# 准备 GeoJSON 数据，添加 GDP 信息
def style_function(feature):
    geojson_name = feature["properties"].get("name", "")
    short_name = get_short_name(geojson_name)
    value = gdp_selected_year.get(short_name, 0)
    return {
        "fillColor": get_color(value) if value > 0 else "#CCCCCC",
        "color": "#333",
        "weight": 0.8,
        "fillOpacity": 0.85
    }

def highlight_function(feature):
    return {
        "fillColor": "#FFA500",
        "fillOpacity": 1,
        "color": "#333",
        "weight": 1.5
    }

# 添加 GeoJSON 图层
geojson_layer = folium.GeoJson(
    china_geo,
    name="choropleth",
    style_function=style_function,
    highlight_function=highlight_function,
    tooltip=folium.GeoJsonTooltip(
        fields=["name"],
        aliases=["省份"],
        localize=True
    ),
    zoom_on_click=False
).add_to(m)

# 添加图例
legend_html = '''
<div style="position: fixed; bottom: 30px; left: 10px; width: 150px; height: 140px;
            background-color: white; border:2px solid grey; z-index:9999;
            font-size:12px; padding: 10px; border-radius: 5px;">
    <p style="margin: 0 0 10px 0; font-weight: bold;">GDP (亿元)</p>
    <p style="margin: 3px 0;"><span style="background:#990000; width:15px; height:15px; display:inline-block;"></span> >10 万亿</p>
    <p style="margin: 3px 0;"><span style="background:#CC3333; width:15px; height:15px; display:inline-block;"></span> 5-10 万亿</p>
    <p style="margin: 3px 0;"><span style="background:#FF6666; width:15px; height:15px; display:inline-block;"></span> 3-5 万亿</p>
    <p style="margin: 3px 0;"><span style="background:#FFCC99; width:15px; height:15px; display:inline-block;"></span> 1-3 万亿</p>
    <p style="margin: 3px 0;"><span style="background:#FFFFCC; width:15px; height:15px; display:inline-block;"></span> <1 万亿</p>
</div>
'''
m.get_root().html.add_child(folium.Element(legend_html))

# 使用 st_folium 显示地图并捕获点击事件
map_output = st_folium(
    m,
    width=1200,
    height=600,
    key="china_map",
    returned_objects=["last_object_clicked", "last_object_clicked_properties"]
)

# 处理点击事件
if map_output and map_output.get("last_object_clicked"):
    clicked_props = map_output.get("last_object_clicked_properties", {})
    if clicked_props and "name" in clicked_props:
        clicked_name = clicked_props["name"]
        # 转换为简称
        short_name = get_short_name(clicked_name)
        if short_name in gdp_data:
            st.session_state.selected_province = short_name
            st.session_state.last_clicked = short_name
            st.session_state.last_clicked_props = clicked_props
            # 重新运行以更新页面
            st.rerun()

# 显示最后点击的省份提示
if st.session_state.last_clicked:
    st.info(f"📍 当前选中：**{st.session_state.last_clicked}**")

# 省份选择器
st.markdown("---")
provinces = list(gdp_data.keys())
col_select1, col_select2 = st.columns([1, 3])
with col_select1:
    selected_province = st.selectbox(
        "选择省份（或点击地图）",
        provinces,
        index=provinces.index(st.session_state.selected_province) if st.session_state.selected_province in provinces else 0,
        key="province_selector"
    )
    st.session_state.selected_province = selected_province

# === 省份详情 ===
st.markdown("---")

# 创建两列布局
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown(f"#### 📊 {selected_province} GDP 详情")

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
            label="2024 年 GDP",
            value=f"{values[-1]:,.0f} 亿元",
            delta=f"{growth_rates[-1]:.2f}% (同比)"
        )
    with metric_col2:
        st.metric(
            label="2015 年 GDP",
            value=f"{values[0]:,.0f} 亿元"
        )
    with metric_col3:
        total_growth = (values[-1] - values[0]) / values[0] * 100
        st.metric(
            label="10 年累计增长",
            value=f"{total_growth:.1f}%"
        )

    # 柱状图
    chart_data = pd.DataFrame({
        "年份": years_list,
        "GDP(亿元)": values
    })
    st.bar_chart(chart_data, x="年份", y="GDP(亿元)", use_container_width=True)

with col2:
    st.markdown("#### 📈 GDP 增长率对比")

    # 创建增长率对比柱状图
    growth_data = []
    for province, data in gdp_data.items():
        vals = list(data.values())
        growth = (vals[-1] - vals[0]) / vals[0] * 100
        growth_data.append((province, round(growth, 1)))

    # 排序取前 15
    growth_data.sort(key=lambda x: x[1], reverse=True)
    top_15 = growth_data[:15]

    growth_df = pd.DataFrame({
        "省份": [x[0] for x in reversed(top_15)],
        "增长率 (%)": [x[1] for x in reversed(top_15)]
    })
    st.bar_chart(growth_df, x="省份", y="增长率 (%)", use_container_width=True)

    # 排名信息
    st.markdown("##### 🏆 2024 年 GDP 排名 TOP 5")
    sorted_2024 = sorted(gdp_2024.items(), key=lambda x: x[1], reverse=True)[:5]
    for i, (province, gdp) in enumerate(sorted_2024, 1):
        medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][i-1]
        st.markdown(f"{medal} **{province}**: {gdp:,.0f} 亿元")

# === 底部数据表格 ===
st.markdown("---")
st.markdown("#### 📋 各省 GDP 数据汇总")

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