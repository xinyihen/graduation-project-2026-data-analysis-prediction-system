# 2026届大数据专业毕业设计

> 作者：辛科 | 邮箱：2647367759@qq.com

## 📋 项目简介

本项目是一个完整的大数据分析与预测系统，涵盖数据采集、数据处理、模型训练、API 服务及前端可视化展示的全链路解决方案。项目采用机器学习算法（LSTM、随机森林等）进行数据建模与预测，并提供了直观的 Web 交互界面。

## 🏗️ 项目结构

```
├── algorithm/                  # 算法模块（机器学习模型）
│   ├── dataset/                # 数据集
│   ├── train/                  # 模型训练
│   ├── visual/                 # 数据可视化（Streamlit）
│   ├── main/                   # 主程序入口
│   └── config/                 # 配置文件
│
├── server/                     # 后端服务（Django）
│   ├── server/                 # Django 项目配置
│   ├── dataset/                # 数据集管理 API
│   ├── predict/                # 预测服务 API
│   ├── users/                  # 用户管理
│   └── manage.py               # Django 管理入口
│
├── web/                        # 前端界面（Vue 3）
│   ├── src/                    # 源码
│   │   ├── views/              # 页面组件
│   │   ├── components/         # 公共组件
│   │   ├── router/             # 路由配置
│   │   ├── stores/             # 状态管理（Pinia）
│   │   └── utils/              # 工具函数
│   └── package.json            # 依赖配置
│
├── tools/                      # 工具脚本
├── check_db.py                 # 数据库检查
├── plot_feature_importance.py  # 特征重要性可视化
├── plot_rf_diagram.py          # 随机森林示意图
└── start_algo.js               # 算法启动脚本
```

## 🚀 快速开始

### 算法模块

```bash
cd algorithm
# 安装依赖
pip install -r requirements.txt  # 或使用 uv: uv sync
# 启动 Streamlit 界面
streamlit run main/app.py
```

### 后端服务

```bash
cd server
# 安装依赖
pip install -r requirements.txt
# 数据库迁移
python manage.py migrate
# 启动服务
python manage.py runserver
```

### 前端界面

```bash
cd web
npm install
npm run dev
```

## 🔧 技术栈

| 模块 | 技术 |
|------|------|
| **前端** | Vue 3 + Vite + Pinia + Vue Router + ECharts |
| **后端** | Django + Django REST Framework |
| **算法** | LSTM、随机森林、Streamlit |
| **可视化** | ECharts、ECharts-GL、Streamlit |
| **数据库** | SQLite（开发）/ MySQL（生产） |

## 📊 核心功能

- 📈 **数据采集与处理** — 多源数据接入、清洗、特征工程
- 🤖 **机器学习建模** — LSTM 时序预测、随机森林分类/回归
- 🎨 **数据可视化** — ECharts 交互式图表、词云、3D 可视化
- 🔌 **RESTful API** — Django 后端提供标准化数据接口
- 🌐 **前端展示** — 响应式 Web 界面，支持数据看板

## 📄 许可证

本项目仅供学习交流使用。
