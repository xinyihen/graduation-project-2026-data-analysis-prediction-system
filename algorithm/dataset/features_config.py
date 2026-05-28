#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音数据特征配置文件
自动生成，用于UI展示和模型预测
"""

# 数据集信息
DATASET_INFO = {
    "theme": "douyin",
    "theme_display_name": "抖音数据分析",
    "label_column": "label",
}

# 用户聚类特征
USER_CLUSTERING_FEATURES = [
    "user_age", "user_level", "follower_count", "following_count",
    "days_since_registration", "total_views", "total_likes", 
    "total_comments", "total_shares", "total_favorites", "video_count"
]

# 视频聚类特征
VIDEO_CLUSTERING_FEATURES = [
    "video_duration", "view_count", "like_count", "comment_count",
    "share_count", "favorite_count", "completion_rate", "engagement_rate"
]

# 推荐系统配置
RECOMMENDATION_CONFIG = {
    "user_col": "user_id",
    "item_col": "video_id", 
    "rating_col": "implicit_rating",
    "n_factors": 50,
    "top_n": 10
}

# 预测特征
PREDICTION_FEATURES = [
    "gender", "auth_type", "device_type", "category", "province",
    "weekday", "active_time", "user_age", "user_level", 
    "follower_count", "following_count", "days_registered",
    "video_duration", "publish_hour"
]

# 视频分类映射
VIDEO_CATEGORIES = [
    "美食", "旅行", "宠物", "音乐", "舞蹈", "搞笑", "知识科普",
    "美妆护肤", "穿搭", "游戏", "运动健身", "汽车", "母婴",
    "家居", "数码科技", "情感", "剧情", "影视剪辑", "三农", "生活记录"
]

# 用户活跃时段
ACTIVE_TIME_SLOTS = [
    "早间(6-9点)", "上午(9-12点)", "午间(12-14点)", 
    "下午(14-18点)", "傍晚(18-20点)", "晚间(20-23点)", "深夜(23-2点)"
]
