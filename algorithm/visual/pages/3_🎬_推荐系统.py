#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音数据分析 - 视频推荐系统 (Streamlit)
功能：根据用户偏好推荐视频
"""

import os
import sys
import streamlit as st
import pandas as pd
import numpy as np
import glob
import joblib

# 获取项目根目录
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(script_dir)
sys.path.insert(0, root_dir)

# 页面配置
st.set_page_config(
    page_title="视频推荐系统",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: bold;
        color: #FF0050;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .stMultiSelect > div {
        background-color: #fafafa;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_video_data():
    """加载视频数据"""
    source_dir = os.path.join(root_dir, "dataset", "data", "source")
    csv_files = glob.glob(os.path.join(source_dir, "*.csv"))
    
    if csv_files:
        df = pd.read_csv(csv_files[0])
        return df
    return None


def format_number(num):
    """格式化数字显示"""
    if pd.isna(num):
        return "0"
    num = int(num)
    if num >= 10000:
        return f"{num/10000:.1f}万"
    return str(num)


def display_video_card(row, rank=None, match_score=None):
    """显示视频卡片"""
    # 获取字段（兼容中英文列名）
    title = row.get("视频标题", row.get("video_title", "未知视频"))
    category = row.get("视频分类", row.get("category", "未知分类"))
    tags = row.get("话题标签", row.get("tags", ""))
    views = row.get("播放量", row.get("view_count", 0))
    likes = row.get("点赞数", row.get("like_count", 0))
    comments = row.get("评论数", row.get("comment_count", 0))
    shares = row.get("分享数", row.get("share_count", 0))
    author = row.get("用户昵称", row.get("author", "未知作者"))
    duration = row.get("视频时长(秒)", row.get("video_duration", 0))
    is_hot = row.get("是否热门", row.get("is_hot", "否"))
    music = row.get("背景音乐", row.get("music", ""))
    publish_time = row.get("发布时间", row.get("publish_time", ""))
    
    hot_badge = " 🔥" if is_hot == "是" else ""
    
    with st.container():
        col_main, col_score = st.columns([5, 1])
        
        with col_main:
            # 标题行
            title_prefix = f"**#{rank}** " if rank else ""
            st.markdown(f"{title_prefix}**{title}**{hot_badge}")
            
            # 分类和作者信息
            st.caption(f"🏷️ {category}  ·  👤 {author}  ·  ⏱️ {duration}秒  ·  🎵 {music}")
            
            # 统计数据
            st.caption(f"▶️ {format_number(views)}播放  ·  ❤️ {format_number(likes)}赞  ·  💬 {comments}评论  ·  🔄 {shares}分享")
            
            # 标签
            if tags:
                st.caption(f"🔖 {tags[:80]}{'...' if len(str(tags)) > 80 else ''}")
        
        with col_score:
            if match_score is not None:
                st.metric("匹配度", f"{match_score}%")
        
        st.divider()


def calculate_match_score(row, preferences):
    """计算视频与用户偏好的匹配分数"""
    score = 0
    max_score = 0
    
    # 分类匹配 (权重: 40)
    if preferences.get("categories"):
        max_score += 40
        category = row.get("视频分类", row.get("category", ""))
        if category in preferences["categories"]:
            score += 40
    
    # 标签匹配 (权重: 30)
    if preferences.get("tags"):
        max_score += 30
        video_tags = str(row.get("话题标签", row.get("tags", "")))
        matched_tags = sum(1 for tag in preferences["tags"] if tag in video_tags)
        if matched_tags > 0:
            score += min(30, matched_tags * 10)
    
    # 时长偏好 (权重: 15)
    if preferences.get("duration_range"):
        max_score += 15
        duration = row.get("视频时长(秒)", row.get("video_duration", 0))
        min_dur, max_dur = preferences["duration_range"]
        if min_dur <= duration <= max_dur:
            score += 15
    
    # 热门偏好 (权重: 15)
    if preferences.get("prefer_hot"):
        max_score += 15
        is_hot = row.get("是否热门", row.get("is_hot", "否"))
        if is_hot == "是":
            score += 15
    
    # 计算百分比
    if max_score > 0:
        return int((score / max_score) * 100)
    return 50  # 默认匹配度


def get_recommendations(df, preferences, top_n=20):
    """根据偏好获取推荐视频"""
    # 复制数据
    result_df = df.copy()
    
    # 计算匹配分数
    result_df["match_score"] = result_df.apply(
        lambda row: calculate_match_score(row, preferences), axis=1
    )
    
    # 基础过滤
    if preferences.get("categories"):
        category_col = "视频分类" if "视频分类" in result_df.columns else "category"
        result_df = result_df[result_df[category_col].isin(preferences["categories"])]
    
    # 时长过滤
    if preferences.get("duration_range"):
        duration_col = "视频时长(秒)" if "视频时长(秒)" in result_df.columns else "video_duration"
        min_dur, max_dur = preferences["duration_range"]
        result_df = result_df[
            (result_df[duration_col] >= min_dur) & 
            (result_df[duration_col] <= max_dur)
        ]
    
    # 热门过滤
    if preferences.get("only_hot"):
        hot_col = "是否热门" if "是否热门" in result_df.columns else "is_hot"
        result_df = result_df[result_df[hot_col] == "是"]
    
    # 排序方式
    sort_by = preferences.get("sort_by", "match")
    
    if sort_by == "match":
        result_df = result_df.sort_values("match_score", ascending=False)
    elif sort_by == "views":
        views_col = "播放量" if "播放量" in result_df.columns else "view_count"
        result_df = result_df.sort_values(views_col, ascending=False)
    elif sort_by == "likes":
        likes_col = "点赞数" if "点赞数" in result_df.columns else "like_count"
        result_df = result_df.sort_values(likes_col, ascending=False)
    elif sort_by == "new":
        time_col = "发布时间" if "发布时间" in result_df.columns else "publish_time"
        result_df = result_df.sort_values(time_col, ascending=False)
    elif sort_by == "engagement":
        eng_col = "互动率" if "互动率" in result_df.columns else "engagement_rate"
        result_df = result_df.sort_values(eng_col, ascending=False)
    
    return result_df.head(top_n)


# ============================================================
# 协同过滤模型集成
# ============================================================

@st.cache_resource
def load_cf_model():
    """加载协同过滤模型"""
    model_path = os.path.join(root_dir, "train", "models", "collaborative_filtering.joblib")
    if not os.path.exists(model_path):
        return None
    try:
        saved = joblib.load(model_path)
        return saved
    except Exception:
        return None


def get_cf_recommendations(cf_data, user_id, df, top_n=20):
    """为指定用户生成协同过滤推荐视频

    返回: (cf_item_ids, predicted_ratings_dict)
    """
    cf_model = cf_data['model']
    method = cf_data['method']

    user_idx = cf_model.user_mapping.get(user_id, -1)
    if user_idx == -1:
        return None, None

    # 为用户预测所有未评分视频的评分
    predictions = []
    # 获取用户已评分的物品
    user_row = cf_model.user_item_matrix[user_idx, :].toarray().flatten()
    rated_items = set(np.where(user_row != 0)[0])
    reverse_item_mapping = cf_model.reverse_item_mapping

    for item_id, item_idx in cf_model.item_mapping.items():
        if item_idx not in rated_items:
            if method == 'user_based':
                pred = cf_model._predict_user_based(user_idx, item_idx)
            else:
                pred = cf_model.global_mean
            predictions.append((item_id, pred))

    predictions.sort(key=lambda x: x[1], reverse=True)
    top_preds = dict(predictions[:top_n * 3])  # 多取一些供后续筛选

    # 将预测结果映射到源数据中的视频
    video_id_col = "视频ID" if "视频ID" in df.columns else "video_id"
    cf_videos = df[df[video_id_col].isin(top_preds.keys())].copy()
    if cf_videos.empty:
        return None, None

    cf_videos['cf_score'] = cf_videos[video_id_col].map(top_preds)
    cf_videos = cf_videos.sort_values('cf_score', ascending=False)

    return cf_videos.head(top_n), top_preds


def get_hybrid_recommendations(df, preferences, cf_videos, top_n=20):
    """综合推荐：CF评分(0.6) + 规则匹配(0.4)"""
    if cf_videos is None or cf_videos.empty:
        return get_recommendations(df, preferences, top_n)

    video_id_col = "视频ID" if "视频ID" in df.columns else "video_id"

    # 计算规则匹配分
    result = cf_videos.copy()
    result["match_score"] = result.apply(
        lambda row: calculate_match_score(row, preferences), axis=1
    )

    # 归一化CF分
    cf_min = result['cf_score'].min()
    cf_max = result['cf_score'].max()
    if cf_max > cf_min:
        result['cf_norm'] = (result['cf_score'] - cf_min) / (cf_max - cf_min)
    else:
        result['cf_norm'] = 0.5

    # 归一化规则分
    ms_min = result['match_score'].min()
    ms_max = result['match_score'].max()
    if ms_max > ms_min:
        result['ms_norm'] = (result['match_score'] - ms_min) / (ms_max - ms_min)
    else:
        result['ms_norm'] = 0.5

    # hybrid = 0.6 * CF + 0.4 * 规则
    result['hybrid_score'] = 0.6 * result['cf_norm'] + 0.4 * result['ms_norm']
    result = result.sort_values('hybrid_score', ascending=False)

    return result.head(top_n)


def main():
    """主函数"""
    st.markdown('<h1 class="main-header">🎯 视频推荐系统</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">告诉我您的偏好，为您推荐最合适的视频</p>', unsafe_allow_html=True)
    
    # 加载数据
    with st.spinner("加载视频数据..."):
        df = load_video_data()
    
    if df is None:
        st.error("❌ 视频数据未找到")
        return
    
    # 获取可用的分类和标签
    category_col = "视频分类" if "视频分类" in df.columns else "category"
    tags_col = "话题标签" if "话题标签" in df.columns else "tags"
    
    all_categories = df[category_col].unique().tolist()
    
    # 提取所有标签
    all_tags_raw = df[tags_col].dropna().str.split().explode()
    # 过滤有效标签
    all_tags = [t for t in all_tags_raw.value_counts().head(30).index.tolist() if t.startswith("#")]
    
    # 数据概览
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🎬 视频总数", f"{len(df):,}")
    with col2:
        st.metric("🏷️ 分类数量", len(all_categories))
    with col3:
        hot_col = "是否热门" if "是否热门" in df.columns else "is_hot"
        hot_count = len(df[df[hot_col] == "是"])
        st.metric("🔥 热门视频", f"{hot_count:,}")
    with col4:
        views_col = "播放量" if "播放量" in df.columns else "view_count"
        avg_views = df[views_col].mean()
        st.metric("📊 平均播放", format_number(avg_views))
    
    st.markdown("---")
    
    # ====================================================
    # 推荐模式切换
    # ====================================================
    rec_mode = st.radio(
        "推荐模式",
        options=["anonymous", "personalized"],
        format_func=lambda x: "匿名推荐（规则匹配）" if x == "anonymous" else "个性化推荐（协同过滤）",
        index=0,
        horizontal=True
    )

    selected_user_id = None
    is_personalized = rec_mode == "personalized"

    # 个性化模式下：加载CF模型 + 用户选择
    cf_data = None
    cf_available = False
    cold_start_msg = None

    if is_personalized:
        with st.spinner("加载协同过滤模型..."):
            cf_data = load_cf_model()

        if cf_data is None:
            st.warning("⚠️ 协同过滤模型未找到，将使用规则匹配")
            cf_available = False
        else:
            cf_available = True
            # 从源数据提取用户列表
            user_id_col = "用户ID" if "用户ID" in df.columns else "user_id"
            nickname_col = "用户昵称" if "用户昵称" in df.columns else "author"
            all_users = df[[user_id_col, nickname_col]].drop_duplicates(subset=user_id_col)

            # 搜索框
            search_q = st.text_input("🔍 搜索用户昵称", placeholder="输入关键词过滤用户...")
            if search_q:
                filtered = all_users[all_users[nickname_col].str.contains(search_q, na=False)]
            else:
                filtered = all_users

            if filtered.empty:
                st.info("未找到匹配的用户，请换关键词搜索")
            else:
                user_options = filtered.head(200).apply(
                    lambda r: f"{r[nickname_col]} ({r[user_id_col]})", axis=1
                ).tolist()
                selected_display = st.selectbox("👤 选择用户", options=user_options, index=0)
                if selected_display:
                    selected_user_id = selected_display.split("(")[-1].rstrip(")")

        st.markdown("---")

    # 左侧偏好设置，右侧推荐结果
    col_left, col_right = st.columns([1, 2])

    with col_left:
        st.subheader("🎨 设置您的偏好")

        # 选择喜欢的分类
        selected_categories = st.multiselect(
            "选择喜欢的视频分类",
            options=all_categories,
            default=[],
            help="可多选，不选则推荐所有分类"
        )

        # 选择感兴趣的标签
        selected_tags = st.multiselect(
            "选择感兴趣的话题标签",
            options=all_tags,
            default=[],
            help="可多选"
        )

        # 视频时长偏好
        st.markdown("##### ⏱️ 视频时长偏好")
        duration_range = st.slider(
            "选择时长范围（秒）",
            min_value=0,
            max_value=300,
            value=(0, 300),
            step=10
        )

        # 其他偏好
        st.markdown("##### 🔧 其他偏好")
        prefer_hot = st.checkbox("优先推荐热门视频", value=False)
        only_hot = st.checkbox("只看热门视频", value=False)

        # 排序方式
        sort_options = {
            "match": "📊 匹配度优先",
            "views": "👁️ 播放量优先",
            "likes": "❤️ 点赞数优先",
            "new": "🆕 最新发布",
            "engagement": "💬 互动率优先"
        }
        # 个性化模式下增加CF排序选项
        if is_personalized and cf_available:
            sort_options["cf"] = "🤖 猜你喜欢（协同过滤）"
            sort_options["hybrid"] = "🎯 综合推荐（规则+CF）"

        sort_by = st.radio(
            "排序方式",
            options=list(sort_options.keys()),
            format_func=lambda x: sort_options[x],
            index=0
        )

        # 推荐数量
        num_recommendations = st.slider("推荐数量", 5, 50, 15)

        # 开始推荐按钮
        recommend_btn = st.button("🚀 开始推荐", type="primary", use_container_width=True)
    
    with col_right:
        st.subheader("🎬 为您推荐")
        
        # 构建偏好
        preferences = {
            "categories": selected_categories if selected_categories else None,
            "tags": selected_tags if selected_tags else None,
            "duration_range": duration_range,
            "prefer_hot": prefer_hot,
            "only_hot": only_hot,
            "sort_by": sort_by
        }
        
        # 自动推荐或按钮触发
        if recommend_btn or (not selected_categories and not selected_tags):
            # 个性化模式下判断是否走CF
            use_cf = is_personalized and cf_available and selected_user_id and sort_by in ("cf", "hybrid")
            if use_cf:
                cf_videos, cf_preds = get_cf_recommendations(cf_data, selected_user_id, df, num_recommendations)
                if cf_videos is None or cf_videos.empty:
                    st.info("😅 该用户暂无协同过滤推荐数据，切换为热门推荐")
                    recommendations = get_recommendations(df, preferences, num_recommendations)
                elif sort_by == "cf":
                    recommendations = cf_videos
                else:
                    recommendations = get_hybrid_recommendations(df, preferences, cf_videos, num_recommendations)
            else:
                recommendations = get_recommendations(df, preferences, num_recommendations)

            if len(recommendations) == 0:
                st.warning("😅 没有找到符合条件的视频，请调整筛选条件")
            else:
                # 显示筛选信息
                filter_info = []
                if selected_categories:
                    filter_info.append(f"分类: {', '.join(selected_categories)}")
                if selected_tags:
                    filter_info.append(f"标签: {', '.join(selected_tags[:3])}{'...' if len(selected_tags) > 3 else ''}")
                if only_hot:
                    filter_info.append("仅热门")
                if is_personalized and selected_user_id:
                    filter_info.append(f"个性化: {selected_user_id}")
                if sort_by == "cf":
                    filter_info.append("协同过滤")
                elif sort_by == "hybrid":
                    filter_info.append("综合推荐")

                if filter_info:
                    st.success(f"✨ 已找到 {len(recommendations)} 个匹配视频 | {' | '.join(filter_info)}")
                else:
                    st.success(f"✨ 为您推荐 {len(recommendations)} 个热门视频")

                # 显示推荐结果
                show_match = bool(selected_categories or selected_tags)
                for i, (_, row) in enumerate(recommendations.iterrows(), 1):
                    match_score = row.get("match_score", None)
                    display_video_card(row, rank=i, match_score=match_score if show_match else None)
        else:
            st.info("👈 请在左侧设置您的偏好，然后点击「开始推荐」")
            
            # 默认显示一些热门视频
            st.markdown("#### 🔥 当前热门视频")
            hot_col = "是否热门" if "是否热门" in df.columns else "is_hot"
            views_col = "播放量" if "播放量" in df.columns else "view_count"
            
            hot_videos = df[df[hot_col] == "是"].nlargest(5, views_col)
            
            for i, (_, row) in enumerate(hot_videos.iterrows(), 1):
                display_video_card(row, rank=i)
    


if __name__ == "__main__":
    main()
