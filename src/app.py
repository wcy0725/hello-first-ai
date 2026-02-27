"""
中国各省GDP数据可视化看板
支持点击地图省份查看GDP柱状图
"""

import streamlit as st
import json
import pandas as pd

# 页面配置
st.set_page_config(
    page_title="中国各省GDP数据看板",
    page_icon="📊",
    layout="wide"
)

# 省份名称映射：GeoJSON全称 -> GDP数据简称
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
    "澳门特别行政区": "澳门"
}

# 反向映射：GDP数据简称 -> GeoJSON全称
SHORT_TO_FULL_MAP = {v: k for k, v in PROVINCE_NAME_MAP.items()}

# 加载GDP数据
@st.cache_data
def load_gdp_data():
    with open("data/gdp_data.json", "r", encoding="utf-8") as f:
        return json.load(f)

# 加载中国地图GeoJSON
@st.cache_data
def load_china_geo():
    with open("data/china_geo.json", "r", encoding="utf-8") as f:
        return f.read()

gdp_data = load_gdp_data()
china_geo = load_china_geo()

# 标题
st.title("🌏 中国各省GDP数据可视化看板")
st.markdown("### 点击地图上的省份查看近10年GDP趋势")

# 获取2024年数据用于地图
gdp_2024 = {province: data["2024"] for province, data in gdp_data.items()}

# 创建会话状态存储选中的省份
if "selected_province" not in st.session_state:
    st.session_state.selected_province = "广东"

# 年份选择
selected_year = st.selectbox(
    "选择年份查看地图分布",
    [str(y) for y in range(2024, 2014, -1)],
    index=0
)

# 获取选中年份数据，转换为GeoJSON全称格式
gdp_selected_year = {province: data[selected_year] for province, data in gdp_data.items()}

# 将数据转换为GeoJSON省份名称格式
map_data = []
for short_name, value in gdp_selected_year.items():
    full_name = SHORT_TO_FULL_MAP.get(short_name, short_name)
    map_data.append({"name": full_name, "value": value})

# 获取最小最大值
min_val = min(gdp_selected_year.values())
max_val = max(gdp_selected_year.values())

# === 地图HTML ===
map_html = f'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; }}
        #map-container {{ width: 100%; height: 600px; }}
    </style>
</head>
<body>
    <div id="map-container"></div>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <script>
        var chartDom = document.getElementById('map-container');
        var myChart = echarts.init(chartDom);

        var chinaJson = {china_geo};

        echarts.registerMap('china', chinaJson);

        // 省份名称映射：全称 -> 简称
        var nameMap = {json.dumps(PROVINCE_NAME_MAP)};

        var data = {json.dumps(map_data)};

        var option = {{
            tooltip: {{
                trigger: 'item',
                formatter: function(params) {{
                    if (params.value) {{
                        return params.name + '<br/>GDP: ' + params.value.toLocaleString() + ' 亿元<br/><br/>点击选择该省份';
                    }}
                    return params.name;
                }}
            }},
            visualMap: {{
                min: {min_val},
                max: {max_val},
                left: 'left',
                top: 'bottom',
                text: ['高', '低'],
                calculable: true,
                inRange: {{
                    color: ['#FFFFCC', '#FFCC99', '#FF6666', '#CC3333', '#990000']
                }}
            }},
            series: [{{
                name: 'GDP',
                type: 'map',
                map: 'china',
                roam: true,
                label: {{
                    show: false
                }},
                emphasis: {{
                    label: {{
                        show: true,
                        color: '#333'
                    }},
                    itemStyle: {{
                        areaColor: '#FFA500'
                    }}
                }},
                data: data
            }}]
        }};

        myChart.setOption(option);

        // 点击事件
        myChart.on('click', function(params) {{
            if (params.name) {{
                // 将全称转换为简称
                var shortName = nameMap[params.name] || params.name;
                // 存储到sessionStorage
                sessionStorage.setItem('selected_province', shortName);
                // 显示提示
                alert('已选择: ' + shortName + '\\n请使用下方下拉框查看详情');
            }}
        }});

        window.addEventListener('resize', function() {{
            myChart.resize();
        }});
    </script>
</body>
</html>
'''

st.components.v1.html(map_html, height=650)

# 省份选择器
st.markdown("---")
provinces = list(gdp_data.keys())
col1, col2 = st.columns([1, 3])
with col1:
    selected_province = st.selectbox(
        "选择省份（或点击地图）",
        provinces,
        index=provinces.index(st.session_state.selected_province) if st.session_state.selected_province in provinces else 0
    )
    st.session_state.selected_province = selected_province

# === 省份详情 ===
st.markdown("---")

# 创建两列布局
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown(f"#### 📊 {selected_province} GDP详情")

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

    # 柱状图HTML
    bar_html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; }}
            #bar-container {{ width: 100%; height: 350px; }}
        </style>
    </head>
    <body>
        <div id="bar-container"></div>
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <script>
            var chartDom = document.getElementById('bar-container');
            var myChart = echarts.init(chartDom);

            var option = {{
                title: {{
                    text: '{selected_province} 近10年GDP趋势',
                    left: 'center'
                }},
                tooltip: {{
                    trigger: 'axis',
                    formatter: function(params) {{
                        return params[0].name + '年<br/>GDP: ' + params[0].value.toLocaleString() + ' 亿元';
                    }}
                }},
                xAxis: {{
                    type: 'category',
                    data: {json.dumps(years_list)},
                    axisLabel: {{ rotate: 45 }},
                    name: '年份'
                }},
                yAxis: {{
                    type: 'value',
                    name: '亿元'
                }},
                series: [{{
                    name: 'GDP',
                    type: 'bar',
                    data: {json.dumps(values)},
                    itemStyle: {{ color: '#5470C6' }},
                    label: {{ show: false }}
                }}],
                grid: {{
                    left: '10%',
                    right: '10%',
                    bottom: '15%',
                    top: '15%'
                }}
            }};

            myChart.setOption(option);

            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    '''

    st.components.v1.html(bar_html, height=400)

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

    growth_bar_html = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; }}
            #growth-container {{ width: 100%; height: 350px; }}
        </style>
    </head>
    <body>
        <div id="growth-container"></div>
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <script>
            var chartDom = document.getElementById('growth-container');
            var myChart = echarts.init(chartDom);

            var provinces = {json.dumps([x[0] for x in reversed(top_15)])};
            var growthValues = {json.dumps([x[1] for x in reversed(top_15)])};

            var option = {{
                title: {{
                    text: '10年GDP累计增长率 TOP 15',
                    left: 'center'
                }},
                tooltip: {{
                    trigger: 'axis',
                    formatter: function(params) {{
                        return params[0].name + '<br/>增长率: ' + params[0].value + '%';
                    }}
                }},
                grid: {{
                    left: '25%',
                    right: '10%',
                    bottom: '15%',
                    top: '15%'
                }},
                xAxis: {{
                    type: 'value',
                    name: '增长率 (%)'
                }},
                yAxis: {{
                    type: 'category',
                    data: provinces,
                    axisLabel: {{ interval: 0 }}
                }},
                series: [{{
                    name: '增长率',
                    type: 'bar',
                    data: growthValues,
                    itemStyle: {{ color: '#91CC75' }},
                    label: {{
                        show: true,
                        position: 'right',
                        formatter: '{{c}}%'
                    }}
                }}]
            }};

            myChart.setOption(option);

            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    '''

    st.components.v1.html(growth_bar_html, height=400)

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