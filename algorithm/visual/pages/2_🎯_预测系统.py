#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音数据分析 - 预测界面 (Streamlit)
功能：视频热度预测、用户分群预测、趋势预测
"""

import os
import sys
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import joblib
import torch

# 获取项目根目录
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(script_dir)
sys.path.insert(0, root_dir)

# 导入历史记录API
from tools.history_api import save_prediction_history

# 页面配置
st.set_page_config(
    page_title="抖音预测系统",
    page_icon="🎯",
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
    .prediction-result {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        font-size: 1.5rem;
    }
    .stButton>button {
        background-color: #FF0050;
        color: white;
        border-radius: 10px;
        padding: 0.5rem 2rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_models():
    """加载训练好的模型"""
    models_dir = os.path.join(root_dir, "train", "models")
    models = {}
    
    model_files = {
        "kmeans": "kmeans.joblib",
        "random_forest": "random_forest.joblib",
    }
    
    for key, filename in model_files.items():
        filepath = os.path.join(models_dir, filename)
        if os.path.exists(filepath):
            try:
                if filename.endswith(".pth"):
                    # PyTorch模型
                    models[key] = {"path": filepath, "type": "pytorch"}
                else:
                    models[key] = joblib.load(filepath)
            except Exception as e:
                st.warning(f"加载模型 {key} 失败: {e}")
    
    return models


def predict_video_popularity(models):
    """视频热度预测"""
    st.header("🎬 视频热度预测")
    st.markdown("输入视频和用户特征，预测视频的热度等级")
    
    if "random_forest" not in models:
        st.error("随机森林模型未找到，请先训练模型")
        return
    
    model_data = models["random_forest"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📹 视频特征")
        video_duration = st.slider("视频时长 (秒)", 5, 300, 60)
        publish_hour = st.slider("发布时间 (小时)", 0, 23, 12)
        category = st.selectbox("视频分类", [
            "美食", "旅行", "宠物", "音乐", "舞蹈", "搞笑", "知识科普",
            "美妆护肤", "穿搭", "游戏", "运动健身", "汽车", "母婴",
            "家居", "数码科技", "情感", "剧情", "影视剪辑", "三农", "生活记录"
        ])
        weekday = st.selectbox("发布星期", ["周一", "周二", "周三", "周四", "周五", "周六", "周日"])
    
    with col2:
        st.subheader("👤 用户特征")
        user_age = st.slider("用户年龄", 16, 60, 25)
        user_level = st.slider("用户等级", 1, 50, 10)
        follower_count = st.number_input("粉丝数", 0, 10000000, 1000)
        following_count = st.number_input("关注数", 0, 10000, 500)
        days_registered = st.slider("注册天数", 1, 3000, 365)
    
    col3, col4 = st.columns(2)
    
    with col3:
        gender = st.radio("性别", ["男", "女"])
        auth_type = st.selectbox("认证类型", ["无认证", "个人认证", "企业认证", "官方认证"])
    
    with col4:
        device_type = st.selectbox("设备类型", ["iPhone", "Android", "iPad", "其他"])
        province = st.selectbox("省份", [
            "北京", "上海", "广东", "浙江", "江苏", "四川", "湖北", "湖南",
            "河南", "河北", "山东", "福建", "陕西", "辽宁", "重庆", "其他"
        ])
        active_time = st.selectbox("活跃时段", [
            "早间(6-9点)", "上午(9-12点)", "午间(12-14点)", 
            "下午(14-18点)", "傍晚(18-20点)", "晚间(20-23点)", "深夜(23-2点)"
        ])
    
    if st.button("🎯 预测热度", use_container_width=True):
        # 准备特征 - 按照训练时的顺序
        # processed_feature_order: ['gender', 'auth_type', 'device_type', 'category', 'province', 
        #                           'weekday', 'active_time', 'user_age', 'user_level', 'follower_count', 
        #                           'following_count', 'days_registered', 'video_duration', 'publish_hour']
        
        gender_val = 0 if gender == "男" else 1
        auth_type_val = ["无认证", "个人认证", "企业认证", "官方认证"].index(auth_type)
        device_type_val = ["iPhone", "Android", "iPad", "其他"].index(device_type)
        category_val = ["美食", "旅行", "宠物", "音乐", "舞蹈", "搞笑", "知识科普",
                       "美妆护肤", "穿搭", "游戏", "运动健身", "汽车", "母婴",
                       "家居", "数码科技", "情感", "剧情", "影视剪辑", "三农", "生活记录"].index(category)
        province_val = ["北京", "上海", "广东", "浙江", "江苏", "四川", "湖北", "湖南",
                       "河南", "河北", "山东", "福建", "陕西", "辽宁", "重庆", "其他"].index(province)
        weekday_val = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"].index(weekday)
        active_time_val = ["早间(6-9点)", "上午(9-12点)", "午间(12-14点)", 
                          "下午(14-18点)", "傍晚(18-20点)", "晚间(20-23点)", "深夜(23-2点)"].index(active_time)
        
        # 按照 processed_feature_order 顺序构建特征向量
        X = np.array([[
            gender_val,           # gender
            auth_type_val,        # auth_type
            device_type_val,      # device_type
            category_val,         # category
            province_val,         # province
            weekday_val,          # weekday
            active_time_val,      # active_time
            user_age,             # user_age
            user_level,           # user_level
            follower_count,       # follower_count
            following_count,      # following_count
            days_registered,      # days_registered
            video_duration,       # video_duration
            publish_hour,         # publish_hour
        ]])
        
        # 获取模型
        if isinstance(model_data, dict):
            model = model_data.get("model")
        else:
            model = model_data
        
        try:
            prediction = model.predict(X)[0]
            
            # 转换回播放量（对数逆变换）
            estimated_views = int(np.expm1(prediction))
            
            # 热度等级（根据模型预测范围调整）
            # 模型预测分数范围约 9.4-9.8，对应播放量 12000-18000
            if prediction < 9.50:
                level = "🔵 普通"
                color = "#3498db"
            elif prediction < 9.55:
                level = "🟢 良好"
                color = "#2ecc71"
            elif prediction < 9.65:
                level = "🟡 热门"
                color = "#f1c40f"
            elif prediction < 9.75:
                level = "🟠 爆款"
                color = "#e67e22"
            else:
                level = "🔴 超级爆款"
                color = "#e74c3c"
            
            # 显示结果
            st.markdown("---")
            st.subheader("📊 预测结果")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("预测播放量", f"{estimated_views:,}")
            
            with col2:
                st.metric("热度等级", level)
            
            # 可视化
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=estimated_views,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "预测播放量"},
                number={'suffix': ""},
                gauge={
                    'axis': {'range': [0, 50000]},
                    'bar': {'color': color},
                    'steps': [
                        {'range': [0, 13000], 'color': "#ecf0f1"},
                        {'range': [13000, 14500], 'color': "#bdc3c7"},
                        {'range': [14500, 50000], 'color': "#95a5a6"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': estimated_views
                    }
                }
            ))
            st.plotly_chart(fig, use_container_width=True)
            
            # 优化建议
            st.subheader("💡 优化建议")
            suggestions = []
            
            if publish_hour < 18 or publish_hour > 22:
                suggestions.append("📌 建议在18:00-22:00发布，这是用户活跃高峰期")
            
            if video_duration < 15:
                suggestions.append("📌 视频时长较短，可以适当增加内容深度")
            elif video_duration > 120:
                suggestions.append("📌 视频时长较长，建议控制在60秒左右")
            
            if follower_count < 1000:
                suggestions.append("📌 粉丝基础较少，建议多互动增加粉丝")
            
            if suggestions:
                for s in suggestions:
                    st.write(s)
            else:
                st.success("✅ 当前配置已经很不错了！")
            
            # 保存预测结果到数据库
            input_data = f"视频热度预测 | 分类:{category} | 时长:{video_duration}秒 | 发布时间:{publish_hour}点 | {weekday} | 粉丝数:{follower_count} | 用户年龄:{user_age} | 省份:{province}"
            result_data = f"预测播放量:{estimated_views:,} | 热度等级:{level}"
            
            if save_prediction_history(input_data=input_data, result=result_data, comment="视频热度预测"):
                st.success("✅ 预测结果已保存到历史记录")
            else:
                st.warning("⚠️ 保存历史记录失败，请检查服务器连接")
                
        except Exception as e:
            st.error(f"预测失败: {e}")


def predict_user_cluster(models):
    """用户分群预测"""
    st.header("👥 用户分群预测")
    st.markdown("输入用户特征，预测用户所属群体")
    
    if "kmeans" not in models:
        st.error("K-Means模型未找到，请先训练模型")
        return
    
    model_data = models["kmeans"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        user_age = st.slider("用户年龄", 16, 60, 29)
        user_level = st.slider("用户等级", 1, 50, 20)
        follower_count = st.number_input("粉丝数", 0, 1000000, 8000, key="cluster_follower")
        following_count = st.number_input("关注数", 0, 5000, 1000, key="cluster_following")
        days_registered = st.slider("注册天数", 1, 3000, 900, key="cluster_days")
    
    with col2:
        total_views = st.number_input("总播放量", 0, 500000000, 3000000)
        total_likes = st.number_input("总点赞数", 0, 10000000, 100000)
        total_comments = st.number_input("总评论数", 0, 100000, 3000)
        total_shares = st.number_input("总分享数", 0, 50000, 1700)
        total_favorites = st.number_input("总收藏数", 0, 100000, 5000)
        video_count = st.number_input("发布视频数", 0, 20, 4)
    
    if st.button("🎯 预测用户群体", use_container_width=True):
        # 计算互动率
        avg_engagement = (total_likes + total_comments * 2 + total_shares * 3) / (video_count + 1)
        
        try:
            if isinstance(model_data, dict):
                model = model_data.get("model")
                scaler = model_data.get("scaler")
                feature_names = model_data.get("feature_names")
            else:
                model = model_data
                scaler = None
                feature_names = None
            
            # 准备特征 - 按照模型训练时的顺序
            # ['user_id', 'user_age', 'user_level', 'follower_count', 'following_count', 
            #  'days_since_registration', 'total_views', 'total_likes', 'total_comments', 
            #  'total_shares', 'total_favorites', 'video_count', 'avg_engagement']
            
            # user_id 使用一个中间值（标准化后接近0）
            user_id = 5000  # 使用中间值
            
            # 使用DataFrame避免警告
            features = pd.DataFrame([[
                user_id,           # user_id
                user_age,          # user_age
                user_level,        # user_level
                follower_count,    # follower_count
                following_count,   # following_count
                days_registered,   # days_since_registration
                total_views,       # total_views
                total_likes,       # total_likes
                total_comments,    # total_comments
                total_shares,      # total_shares
                total_favorites,   # total_favorites
                video_count,       # video_count
                avg_engagement     # avg_engagement
            ]], columns=feature_names if feature_names else [
                'user_id', 'user_age', 'user_level', 'follower_count', 'following_count',
                'days_since_registration', 'total_views', 'total_likes', 'total_comments',
                'total_shares', 'total_favorites', 'video_count', 'avg_engagement'
            ])
            
            # 必须使用scaler进行标准化，否则预测结果不准确
            if scaler:
                features_scaled = scaler.transform(features)
            else:
                st.error("模型缺少标准化器，无法进行准确预测")
                return
            
            cluster = model.predict(features_scaled)[0]
            
            # 群体描述 - 根据实际聚类中心特征定义
            # 聚类0: following_count高 (0.942) - 社交活跃型
            # 聚类1: video_count高 (1.298) - 高产创作者
            # 聚类2: total_views/likes等极高 (8+) - 超级大V
            # 聚类3: following_count低 (-0.927) - 低社交用户
            # 聚类4: user_age高 (1.807) - 资深用户
            cluster_descriptions = {
                0: ("🔗 社交活跃型", "关注他人较多，喜欢互动交流", "#3498db"),
                1: ("📈 高产创作者", "发布视频数量多，创作活跃", "#2ecc71"),
                2: ("🔥 超级大V", "播放量和互动数据极高", "#e74c3c"),
                3: ("🌱 专注型用户", "关注数较少，专注自己内容", "#95a5a6"),
                4: ("👑 资深用户", "年龄较大，平台老用户", "#f1c40f"),
            }
            
            name, desc, color = cluster_descriptions.get(cluster, ("未知", "未知群体", "#95a5a6"))
            
            st.markdown("---")
            st.subheader("📊 预测结果")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, {color} 0%, #2c3e50 100%); 
                            padding: 2rem; border-radius: 15px; color: white; text-align: center;">
                    <h2>{name}</h2>
                    <p>{desc}</p>
                    <h3>群体 {cluster}</h3>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                # 用户特征雷达图
                categories = ['粉丝数', '关注数', '播放量', '点赞数', '互动率']
                values = [
                    min(follower_count / 100000, 1),
                    min(following_count / 5000, 1),
                    min(total_views / 1000000, 1),
                    min(total_likes / 100000, 1),
                    min(avg_engagement / 10000, 1)
                ]
                
                fig = go.Figure(go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself',
                    fillcolor=color,
                    opacity=0.6
                ))
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                    title="用户特征分布"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # 保存预测结果到数据库
            input_data = f"用户分群预测 | 年龄:{user_age} | 等级:{user_level} | 粉丝:{follower_count} | 关注:{following_count} | 播放量:{total_views} | 视频数:{video_count}"
            result_data = f"用户群体:{name} | 群体{cluster} | {desc}"
            
            if save_prediction_history(input_data=input_data, result=result_data, comment="用户分群预测"):
                st.success("✅ 预测结果已保存到历史记录")
            else:
                st.warning("⚠️ 保存历史记录失败，请检查服务器连接")
                
        except Exception as e:
            st.error(f"预测失败: {e}")


def main():
    """主函数"""
    # 侧边栏
    st.sidebar.title("🎯 抖音预测系统")
    st.sidebar.markdown("---")
    
    # 加载模型
    with st.spinner("加载模型中..."):
        models = load_models()
    
    # 导航
    page = st.sidebar.radio(
        "选择预测功能",
        ["🎬 视频热度预测", "👥 用户分群预测"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"已加载 {len(models)} 个模型")
    
    # 显示标题
    st.markdown('<h1 class="main-header">🎯 抖音预测系统</h1>', unsafe_allow_html=True)
    
    # 页面路由
    if page == "🎬 视频热度预测":
        predict_video_popularity(models)
    elif page == "👥 用户分群预测":
        predict_user_cluster(models)


if __name__ == "__main__":
    main()
