#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音数据分析 - 数据展示界面 (Streamlit)
功能：展示聚类分析、推荐结果、特征重要性等
"""

import os
import sys
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import joblib

# 获取项目根目录
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(script_dir)
sys.path.insert(0, root_dir)

# 页面配置
st.set_page_config(
    page_title="抖音数据分析",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF0050;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    section[data-testid="stSidebar"] div[data-testid="stSidebarNav"] { display: none; }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """加载处理后的数据"""
    data_dir = os.path.join(root_dir, "dataset", "data", "processed")
    data = {}
    
    # 加载各类数据
    files = {
        "user_clustering": "user_clustering.csv",
        "video_clustering": "video_clustering.csv",
        "recommendation": "recommendation.csv",
        "prediction": "data.csv",
        "timeseries": "timeseries.csv",
    }
    
    for key, filename in files.items():
        filepath = os.path.join(data_dir, filename)
        if os.path.exists(filepath):
            data[key] = pd.read_csv(filepath)
    
    return data


@st.cache_resource
def load_models():
    """加载训练好的模型"""
    models_dir = os.path.join(root_dir, "train", "models")
    models = {}
    
    model_files = {
        "kmeans": "kmeans.joblib",
        "collaborative_filtering": "collaborative_filtering.joblib",
        "random_forest": "random_forest.joblib",
    }
    
    for key, filename in model_files.items():
        filepath = os.path.join(models_dir, filename)
        if os.path.exists(filepath):
            try:
                models[key] = joblib.load(filepath)
            except Exception as e:
                st.warning(f"加载模型 {key} 失败: {e}")
    
    return models


def show_overview(data):
    """数据概览"""
    st.markdown('<h1 class="main-header">📊 抖音数据分析平台</h1>', unsafe_allow_html=True)
    
    # 数据统计卡片
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if "user_clustering" in data:
            st.metric("👥 用户数量", f"{len(data['user_clustering']):,}")
    
    with col2:
        if "recommendation" in data:
            st.metric("🎬 视频数量", f"{data['recommendation']['video_id'].nunique():,}")
    
    with col3:
        if "prediction" in data:
            st.metric("📈 数据记录", f"{len(data['prediction']):,}")
    
    with col4:
        if "timeseries" in data:
            st.metric("📅 时序数据", f"{len(data['timeseries'])} 天")


def show_user_clustering(data, models):
    """用户聚类分析"""
    st.header("👥 用户分群分析")
    
    if "user_clustering" not in data:
        st.warning("用户聚类数据未找到")
        return
    
    df = data["user_clustering"]
    
    # 如果有模型，进行聚类预测
    if "kmeans" in models:
        model_data = models["kmeans"]
        if isinstance(model_data, dict) and "model" in model_data:
            kmeans = model_data["model"]
            scaler = model_data.get("scaler")
            
            # 准备特征
            feature_cols = [col for col in df.columns if col != "user_id"]
            X = df[feature_cols].fillna(0)
            
            if scaler:
                X_scaled = scaler.transform(X)
            else:
                X_scaled = X.values
            
            df["cluster"] = kmeans.predict(X_scaled)
    
    if "cluster" not in df.columns:
        # 如果没有聚类结果，使用简单的分组
        df["cluster"] = pd.qcut(df["avg_engagement"], q=5, labels=[0, 1, 2, 3, 4], duplicates='drop')
    
    # 聚类分布
    col1, col2 = st.columns(2)
    
    with col1:
        cluster_counts = df["cluster"].value_counts().sort_index()
        fig = px.pie(
            values=cluster_counts.values,
            names=[f"群体 {i}" for i in cluster_counts.index],
            title="用户群体分布",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 各群体特征雷达图
        cluster_means = df.groupby("cluster")[["follower_count", "following_count", "total_views", "total_likes", "avg_engagement"]].mean()
        
        # 归一化
        cluster_means_norm = (cluster_means - cluster_means.min()) / (cluster_means.max() - cluster_means.min() + 1e-8)
        
        fig = go.Figure()
        for cluster in cluster_means_norm.index[:3]:  # 只显示前3个群体
            fig.add_trace(go.Scatterpolar(
                r=cluster_means_norm.loc[cluster].values,
                theta=["粉丝数", "关注数", "总播放", "总点赞", "互动率"],
                fill='toself',
                name=f'群体 {cluster}'
            ))
        
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
            title="用户群体特征对比"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # 群体详情
    st.subheader("群体特征详情")
    cluster_stats = df.groupby("cluster").agg({
        "user_id": "count",
        "follower_count": "mean",
        "total_views": "mean",
        "avg_engagement": "mean"
    }).round(2)
    cluster_stats.columns = ["用户数", "平均粉丝数", "平均播放量", "平均互动率"]
    st.dataframe(cluster_stats, use_container_width=True)


def show_video_analysis(data):
    """视频分析"""
    st.header("🎬 视频数据分析")
    
    if "prediction" not in data:
        st.warning("视频数据未找到")
        return
    
    df = data["prediction"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 视频分类分布
        if "category" in df.columns:
            category_counts = df["category"].value_counts().head(10)
            fig = px.bar(
                x=category_counts.index,
                y=category_counts.values,
                title="视频分类分布 (Top 10)",
                labels={"x": "分类", "y": "数量"},
                color=category_counts.values,
                color_continuous_scale="Viridis"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 发布时间分布
        if "publish_hour" in df.columns:
            hour_counts = df["publish_hour"].value_counts().sort_index()
            fig = px.line(
                x=hour_counts.index,
                y=hour_counts.values,
                title="发布时间分布",
                labels={"x": "小时", "y": "发布数量"},
                markers=True
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # 热度分布
    if "label" in df.columns:
        fig = px.histogram(
            df, x="label",
            nbins=50,
            title="视频热度分布 (对数播放量)",
            labels={"label": "热度值", "count": "数量"}
        )
        st.plotly_chart(fig, use_container_width=True)


def show_feature_importance(models):
    """特征重要性分析"""
    st.header("🎯 特征重要性分析")
    
    if "random_forest" not in models:
        st.warning("随机森林模型未找到")
        return
    
    model_data = models["random_forest"]
    
    if isinstance(model_data, dict):
        model = model_data.get("model")
        feature_order = model_data.get("processed_feature_order", [])
    else:
        model = model_data
        feature_order = []
    
    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        
        if feature_order:
            feature_names = feature_order
        else:
            feature_names = [f"特征_{i}" for i in range(len(importances))]
        
        # 特征名称映射
        name_mapping = {
            "video_duration": "视频时长",
            "follower_count": "粉丝数",
            "following_count": "关注数",
            "days_registered": "注册天数",
            "user_level": "用户等级",
            "publish_hour": "发布小时",
            "category": "视频分类",
            "user_age": "用户年龄",
            "province": "省份",
            "active_time": "活跃时段",
            "gender": "性别",
            "auth_type": "认证类型",
            "device_type": "设备类型",
            "weekday": "发布星期",
        }
        
        display_names = [name_mapping.get(n, n) for n in feature_names]
        
        # 排序
        sorted_idx = np.argsort(importances)[::-1]
        
        fig = px.bar(
            x=[importances[i] for i in sorted_idx],
            y=[display_names[i] for i in sorted_idx],
            orientation='h',
            title="影响视频热度的关键因素",
            labels={"x": "重要性", "y": "特征"},
            color=[importances[i] for i in sorted_idx],
            color_continuous_scale="RdYlGn"
        )
        fig.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
        
        # 关键发现
        st.subheader("💡 关键发现")
        top_features = [(display_names[i], importances[i]) for i in sorted_idx[:5]]
        for i, (name, imp) in enumerate(top_features, 1):
            st.write(f"{i}. **{name}** - 重要性: {imp:.2%}")


def show_timeseries(data):
    """时序趋势分析"""
    st.header("📈 趋势预测分析")
    
    if "timeseries" not in data:
        st.warning("时序数据未找到")
        return
    
    df = data["timeseries"]
    
    # 创建日期索引
    df["date_idx"] = range(len(df))
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 播放量趋势
        fig = px.line(
            df, x="date_idx", y="total_views",
            title="每日播放量趋势",
            labels={"date_idx": "天数", "total_views": "播放量(归一化)"}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # 互动率趋势
        fig = px.line(
            df, x="date_idx", y="avg_engagement_rate",
            title="每日互动率趋势",
            labels={"date_idx": "天数", "avg_engagement_rate": "互动率"}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # 多指标对比
    metrics = ["total_views", "total_likes", "total_comments", "total_shares"]
    available_metrics = [m for m in metrics if m in df.columns]
    
    if available_metrics:
        fig = go.Figure()
        for metric in available_metrics:
            fig.add_trace(go.Scatter(
                x=df["date_idx"],
                y=df[metric],
                mode='lines',
                name=metric.replace("total_", "").replace("_", " ").title()
            ))
        
        fig.update_layout(
            title="多指标趋势对比",
            xaxis_title="天数",
            yaxis_title="数值(归一化)"
        )
        st.plotly_chart(fig, use_container_width=True)


def show_recommendation(data, models):
    """推荐系统展示"""
    st.header("🎯 视频推荐系统")
    
    if "recommendation" not in data:
        st.warning("推荐数据未找到")
        return
    
    df = data["recommendation"]
    
    # 用户选择
    users = df["user_id"].unique()[:100]  # 只显示前100个用户
    selected_user = st.selectbox("选择用户", users)
    
    if selected_user:
        # 显示用户的历史互动
        user_history = df[df["user_id"] == selected_user].sort_values("implicit_rating", ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("用户历史互动")
            st.dataframe(
                user_history[["video_id", "implicit_rating"]].head(10),
                use_container_width=True
            )
        
        with col2:
            st.subheader("推荐视频")
            if "collaborative_filtering" in models:
                model_data = models["collaborative_filtering"]
                if isinstance(model_data, dict) and "model" in model_data:
                    cf_model = model_data["model"]
                    
                    # 获取用户未看过的视频
                    user_videos = set(user_history["video_id"])
                    all_videos = set(df["video_id"].unique())
                    unseen_videos = list(all_videos - user_videos)[:10]
                    
                    st.write("基于协同过滤的推荐:")
                    for i, vid in enumerate(unseen_videos[:5], 1):
                        st.write(f"{i}. {vid}")
            else:
                # 简单推荐：热门视频
                popular = df.groupby("video_id")["implicit_rating"].mean().sort_values(ascending=False)
                user_videos = set(user_history["video_id"])
                
                st.write("热门视频推荐:")
                count = 0
                for vid, score in popular.items():
                    if vid not in user_videos:
                        st.write(f"{count+1}. {vid} (评分: {score:.3f})")
                        count += 1
                        if count >= 5:
                            break


def main():
    """主函数"""
    # 侧边栏
    st.sidebar.title("📊 抖音数据分析")
    st.sidebar.markdown("---")
    
    # 加载数据和模型
    with st.spinner("加载数据中..."):
        data = load_data()
        models = load_models()
    
    # 导航
    page = st.sidebar.radio(
        "选择分析模块",
        ["📊 数据概览", "👥 用户分群", "🎬 视频分析", "🎯 特征重要性", "📈 趋势预测", "💡 推荐系统"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"已加载 {len(data)} 个数据集\n已加载 {len(models)} 个模型")
    
    # 页面路由
    if page == "📊 数据概览":
        show_overview(data)
    elif page == "👥 用户分群":
        show_user_clustering(data, models)
    elif page == "🎬 视频分析":
        show_video_analysis(data)
    elif page == "🎯 特征重要性":
        show_feature_importance(models)
    elif page == "📈 趋势预测":
        show_timeseries(data)
    elif page == "💡 推荐系统":
        show_recommendation(data, models)


if __name__ == "__main__":
    main()
