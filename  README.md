# 📊 电商销售数据看板 (实验2)

本项目是基于 **Streamlit + Pandas + Plotly** 设计并实现的数据看板。数据为模拟电商销售数据，实现了数据预处理、多维可视化、联动筛选及异常预警等功能。

## 🚀 运行方式
1. 安装依赖：`pip install -r requirements.txt`
2. 生成数据：`python data_generator.py`
3. 启动看板：`streamlit run app.py`

## 📸 效果展示
![看板全貌](images/screenshot1.png)
![筛选联动](images/screenshot2.png)
![预警功能](images/screenshot3.png)

## 📁 项目结构
- `data_generator.py`：模拟数据生成及清洗预处理
- `app.py`：看板主程序（UI搭建与图表渲染）
- `data/`：存放生成的销售数据 CSV
- `images/`：看板效果截图
- `实验报告.md`：详细的实验报告文档