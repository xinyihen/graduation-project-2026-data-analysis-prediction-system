#!/usr/bin/env python3
"""
为协同过滤生成用户-视频交互记录

每个用户从其他用户发布的视频中选取10个作为"互动过"的视频
基于同分类、同年龄段、同性别等相似度来匹配
"""

import os
import pandas as pd
import numpy as np
import random

random.seed(42)
np.random.seed(42)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(SCRIPT_DIR, "data", "source")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "data", "processed")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "user_interactions.csv")

# 读取源数据
csv_files = [f for f in os.listdir(SOURCE_DIR) if f.endswith(".csv")]
if not csv_files:
    raise FileNotFoundError("未找到源数据CSV文件")

df = pd.read_csv(os.path.join(SOURCE_DIR, csv_files[0]))
print(f"源数据: {len(df)} 条视频, {df['用户ID'].nunique()} 个用户")

# 按用户分组，每个用户发布的视频
user_videos = dict(tuple(df.groupby("用户ID")))
all_user_ids = list(user_videos.keys())

# 每个用户的信息（取该用户第一条记录的属性）
user_info = {}
for uid, group in df[df.duplicated(subset="用户ID", keep="first") == False].groupby("用户ID"):
    row = group.iloc[0]
    user_info[uid] = {
        "age": row.get("用户年龄", 25),
        "gender": row.get("用户性别", "未知"),
        "categories": set(),
        "tags": set(),
    }

# 补充：对于只在多行出现但不在第一条去重中的用户
for uid in all_user_ids:
    if uid not in user_info:
        grp = user_videos[uid]
        row = grp.iloc[0]
        user_info[uid] = {
            "age": row.get("用户年龄", 25),
            "gender": row.get("用户性别", "未知"),
            "categories": set(),
            "tags": set(),
        }

# 收集每个用户发布视频的分类和标签
for uid, group in user_videos.items():
    cats = group["视频分类"].dropna().unique()
    user_info[uid]["categories"] = set(cats)
    tags_str = group["话题标签"].dropna().str.cat(sep=" ")
    user_info[uid]["tags"] = set(tags_str.split())

# 年龄分层
def age_group(age):
    if age < 18: return "teen"
    elif age < 25: return "young"
    elif age < 35: return "mid"
    elif age < 50: return "middle"
    else: return "senior"

# 计算用户相似度分数
def user_similarity(uid_a, uid_b):
    info_a = user_info[uid_a]
    info_b = user_info[uid_b]
    score = 0.0

    # 同性别 +20
    if info_a["gender"] == info_b["gender"]:
        score += 20

    # 同年龄层 +20
    if age_group(info_a["age"]) == age_group(info_b["age"]):
        score += 20

    # 共同分类 +30
    common_cats = info_a["categories"] & info_b["categories"]
    score += min(30, len(common_cats) * 10)

    # 共同标签 +20
    common_tags = info_a["tags"] & info_b["tags"]
    score += min(20, len(common_tags) * 2)

    # 年龄相近 +10 (每差5岁减2分)
    age_diff = abs(info_a["age"] - info_b["age"])
    score += max(0, 10 - (age_diff // 5) * 2)

    return score

# 为每个用户推荐10个互动视频
interactions = []

for idx, uid in enumerate(all_user_ids):
    if (idx + 1) % 1000 == 0:
        print(f"处理中: {idx + 1}/{len(all_user_ids)}")

    # 排除自己发布的视频
    other_users = [u for u in all_user_ids if u != uid]

    # 计算与其他用户的相似度
    similarities = [(u, user_similarity(uid, u)) for u in other_users]
    similarities.sort(key=lambda x: x[1], reverse=True)

    # 取top相似用户的视频（保证至少有10个候选）
    candidate_videos = []
    seen_vids = set()
    for sim_user, sim_score in similarities:
        if sim_score < 10:  # 过低相似度跳过
            continue
        videos = user_videos[sim_user]
        for _, row in videos.iterrows():
            vid = row["视频ID"]
            if vid not in seen_vids:
                seen_vids.add(vid)
                # 同分类加成
                rating_bonus = 0
                if row["视频分类"] in user_info[uid]["categories"]:
                    rating_bonus = 0.2
                candidate_videos.append((vid, sim_score, rating_bonus))
        if len(candidate_videos) >= 30:  # 收集30个候选
            break

    # 如果候选不够，从所有其他用户补
    if len(candidate_videos) < 10:
        for sim_user, sim_score in similarities:
            if sim_score >= 10:
                continue
            videos = user_videos[sim_user]
            for _, row in videos.iterrows():
                vid = row["视频ID"]
                if vid not in seen_vids:
                    seen_vids.add(vid)
                    candidate_videos.append((vid, 5, 0))
            if len(candidate_videos) >= 10:
                break

    if not candidate_videos:
        continue

    # 从候选中选取10个（加权随机，相似度越高概率越大）
    weights = []
    for _, sim_score, bonus in candidate_videos:
        base = max(sim_score, 1)
        w = base * (1 + bonus * 2)
        weights.append(w)

    weights = np.array(weights, dtype=float)
    weights = weights / weights.sum()

    chosen_indices = np.random.choice(
        len(candidate_videos),
        size=min(10, len(candidate_videos)),
        replace=False,
        p=weights
    )

    for ci in chosen_indices:
        vid, sim_score, bonus = candidate_videos[ci]
        # 生成最终评分 0.1~1.0
        base_rating = min(1.0, sim_score / 100 + bonus)
        rating = round(min(1.0, max(0.1, base_rating + random.uniform(-0.1, 0.1))), 4)
        interactions.append({
            "用户ID": uid,
            "视频ID": vid,
            "互动评分": rating
        })

result_df = pd.DataFrame(interactions)
print(f"\n生成完成: {len(result_df)} 条交互记录")
print(f"涉及用户: {result_df['用户ID'].nunique()}")
print(f"涉及视频: {result_df['视频ID'].nunique()}")
print(f"评分范围: {result_df['互动评分'].min():.2f} ~ {result_df['互动评分'].max():.2f}")
print(f"评分均值: {result_df['互动评分'].mean():.4f}")

# 保存
os.makedirs(OUTPUT_DIR, exist_ok=True)
result_df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
print(f"已保存至: {OUTPUT_PATH}")

# 同时更新recommendation.csv供CF训练使用
rec_path = os.path.join(OUTPUT_DIR, "recommendation.csv")
rec_df = result_df.rename(columns={"互动评分": "implicit_rating"})
rec_df.to_csv(rec_path, index=False, encoding="utf-8-sig")
print(f"已同步更新: {rec_path}")
