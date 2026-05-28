#!/usr/bin/env python3
"""
为每条视频生成14天的播放量时序数据 - v2 真实模式版

每条视频从以下四种模式中随机抽取一种:
1. 热门爆发: 先暴涨后衰减 (早期爆发)
2. 平稳增长: 线性上升 (积累口碑)
3. 平稳衰减: 线性下降 (热度消退)
4. 波动型: 正弦波动 + 趋势 (日常流量波动)

真实播放量分布: 热门 >50万, 普通几百~几万
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(SCRIPT_DIR, "data", "source")

csv_files = [f for f in os.listdir(SOURCE_DIR) if f.endswith("_with_interactions.csv")]
if not csv_files:
    csv_files = [f for f in os.listdir(SOURCE_DIR) if f.endswith(".csv")]

df = pd.read_csv(os.path.join(SOURCE_DIR, csv_files[0]))
print(f"源数据: {len(df)} 条视频")

# 用列序号访问避免编码问题
col_names = list(df.columns)
vid_col = col_names[0]      # 视频ID
views_col = col_names[22]   # 播放量
hot_col = col_names[29]     # 是否热门
time_col = col_names[18]    # 发布时间

DAYS = 14


def generate_mode_hot_boom(total_views):
    """热门爆发: 第3-5天达到峰值，然后缓慢衰减"""
    base = np.zeros(DAYS)
    peak_day = np.random.randint(2, 6)
    for i in range(peak_day + 1):
        base[i] = np.exp(i * 0.6) - 1
    for i in range(peak_day + 1, DAYS):
        base[i] = base[peak_day] * np.exp(-(i - peak_day) * 0.25)
    noise = np.random.uniform(0.92, 1.08, DAYS)
    base = base * noise
    base = np.clip(base, 0.01, None)
    base = base / base.sum()
    views = (total_views * base).astype(int)
    views[-1] = max(0, views[-1] + (total_views - views.sum()))
    return views


def generate_mode_growth(total_views):
    """平稳增长: 线性上升"""
    base = np.linspace(0.3, 1.0, DAYS)
    noise = np.random.uniform(0.90, 1.10, DAYS)
    base = base * noise
    base = np.clip(base, 0.05, None)
    base = base / base.sum()
    views = (total_views * base).astype(int)
    views[-1] = max(0, views[-1] + (total_views - views.sum()))
    return views


def generate_mode_decay(total_views):
    """平稳衰减: 线性下降"""
    base = np.linspace(1.0, 0.3, DAYS)
    noise = np.random.uniform(0.90, 1.10, DAYS)
    base = base * noise
    base = np.clip(base, 0.05, None)
    base = base / base.sum()
    views = (total_views * base).astype(int)
    views[-1] = max(0, views[-1] + (total_views - views.sum()))
    return views


def generate_mode_wave(total_views):
    """波动型: 7天周期 + 随机漂移"""
    t = np.arange(DAYS)
    trend = np.random.choice([-1, 0, 1]) * 0.15
    wave = 0.5 + 0.3 * np.sin(t * 2 * np.pi / np.random.randint(5, 8))
    drift = trend * (t / DAYS)
    base = wave + drift + np.random.uniform(-0.1, 0.1, DAYS)
    base = np.clip(base, 0.02, None)
    base = base / base.sum()
    views = (total_views * base).astype(int)
    views[-1] = max(0, views[-1] + (total_views - views.sum()))
    return views


records = []
total = len(df)

# 模式分配权重
mode_weights = {
    "hot_boom": 0.05,
    "growth": 0.25,
    "decay": 0.35,
    "wave": 0.35,
}

mode_funcs = {
    "hot_boom": generate_mode_hot_boom,
    "growth": generate_mode_growth,
    "decay": generate_mode_decay,
    "wave": generate_mode_wave,
}

assigned_modes = np.random.choice(
    list(mode_weights.keys()),
    size=total,
    p=list(mode_weights.values())
)

for idx in range(total):
    if (idx + 1) % 2000 == 0:
        print(f"处理中: {idx + 1}/{total}")

    row = df.iloc[idx]
    vid = row.iloc[0]
    total_views = row.iloc[22]
    is_hot_str = str(row.iloc[29])
    is_hot = is_hot_str == "是" or is_hot_str == "True"
    publish_time_str = row.iloc[18]
    try:
        publish_time = pd.to_datetime(publish_time_str)
    except:
        publish_time = datetime.now()

    mode = assigned_modes[idx]

    if is_hot or total_views > 500000:
        mode = "hot_boom"

    daily_views = mode_funcs[mode](total_views)

    for d in range(DAYS):
        day_date = publish_time - timedelta(days=DAYS - 1 - d)
        records.append({
            "视频ID": vid,
            "日期": day_date.strftime("%Y-%m-%d"),
            "播放量": int(daily_views[d]),
            "是否热门": 1 if is_hot else 0,
            "趋势类型": mode,
        })

result_df = pd.DataFrame(records)
print(f"\n生成完成: {len(result_df)} 条记录 ({total} 视频 × {DAYS} 天)")
print(f"日期范围: {result_df['日期'].min()} ~ {result_df['日期'].max()}")

mode_counts = result_df.groupby('视频ID')['趋势类型'].first().value_counts()
print(f"\n趋势类型分布:")
for mode, cnt in mode_counts.items():
    print(f"  {mode}: {cnt} ({cnt/total*100:.1f}%)")

# 验证各模式数据
for m in ["hot_boom", "growth", "decay", "wave"]:
    sample_vids = result_df[result_df['趋势类型'] == m].groupby('视频ID').first().head(1).index
    if len(sample_vids) > 0:
        v = result_df[result_df['视频ID'] == sample_vids[0]]['播放量'].values
        print(f"\n{m} 样例: {v}")

# 保存
output_path = os.path.join(SOURCE_DIR, "video_timeseries.csv")
result_df.to_csv(output_path, index=False, encoding="utf-8-sig")
print(f"\n已保存至: {output_path}")
