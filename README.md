# 中国各省 GDP 数据可视化看板

基于 Streamlit 和 ECharts 的中国各省 GDP 数据交互式可视化应用。

## 功能特性

- 中国地图可视化展示各省 GDP 分布
- 点击地图省份自动联动更新详情
- 年份切换查看历史数据
- 省份 GDP 详情与增长率分析
- TOP 15 增长率对比图表

## 环境要求

- Python >= 3.10
- [uv](https://docs.astral.sh/uv/) 包管理器

## 快速开始

### 1. 克隆项目

```bash
git clone <项目地址>
cd hello-first-ai
```

### 2. 安装依赖

```bash
uv sync
```

### 3. 运行应用

```bash
uv run streamlit run src/app.py
```

应用启动后，浏览器访问 http://localhost:8501 即可查看。

## 项目结构

```
hello-first-ai/
├── pyproject.toml    # 项目配置与依赖
├── src/
│   └── app.py        # Streamlit 应用主文件
└── data/
    ├── gdp_data.json   # 各省 GDP 数据
    └── china_geo.json  # 中国地图 GeoJSON
```

## 数据来源

数据来源于国家统计局，仅供参考。