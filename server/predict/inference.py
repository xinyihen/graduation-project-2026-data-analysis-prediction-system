"""
ML model inference logic for predict app.
Loads models lazily on first request, then caches in module globals.
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib
import torch
import torch.nn as nn
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# ── Path resolution ──────────────────────────────────────────────────────────
# We are at: server/predict/inference.py
# Project root is two levels up from server/
SERVER_DIR = Path(__file__).resolve().parent.parent  # .../server
PROJECT_DIR = SERVER_DIR.parent  # .../project
MODELS_DIR = PROJECT_DIR / "algorithm" / "train" / "models"
DATA_SOURCE_DIR = PROJECT_DIR / "algorithm" / "dataset" / "data" / "source"

# ── Lazy-loaded model cache ──────────────────────────────────────────────────
_model_cache = {}

# ── Feature constants ────────────────────────────────────────────────────────

CATEGORIES = [
    "美食", "旅行", "宠物", "音乐", "舞蹈", "搞笑", "知识科普",
    "美妆护肤", "穿搭", "游戏", "运动健身", "汽车", "母婴",
    "家居", "数码科技", "情感", "剧情", "影视剪辑", "三农", "生活记录",
]
PROVINCES = [
    "北京", "上海", "广东", "浙江", "江苏", "四川", "湖北", "湖南",
    "河南", "河北", "山东", "福建", "陕西", "辽宁", "重庆", "其他",
]
ACTIVE_TIMES = [
    "早间(6-9点)", "上午(9-12点)", "午间(12-14点)",
    "下午(14-18点)", "傍晚(18-20点)", "晚间(20-23点)", "深夜(23-2点)",
]

CLUSTER_DESCRIPTIONS = {
    0: ("社交活跃型", "关注他人较多，喜欢互动交流", "#3498db"),
    1: ("高产创作者", "发布视频数量多，创作活跃", "#2ecc71"),
    2: ("超级大V", "播放量和互动数据极高", "#e74c3c"),
    3: ("专注型用户", "关注数较少，专注自己内容", "#95a5a6"),
    4: ("资深用户", "年龄较大，平台老用户", "#f1c40f"),
}

POPULARITY_FEATURE_ORDER = [
    "gender", "auth_type", "device_type", "category", "province",
    "weekday", "active_time", "user_age", "user_level", "follower_count",
    "following_count", "days_registered", "video_duration", "publish_hour",
]

CLUSTER_FEATURE_ORDER = [
    "user_id", "user_age", "user_level", "follower_count", "following_count",
    "days_since_registration", "total_views", "total_likes", "total_comments",
    "total_shares", "total_favorites", "video_count", "avg_engagement",
]

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
AUTH_TYPES = ["无认证", "个人认证", "企业认证", "官方认证"]
DEVICE_TYPES = ["iPhone", "Android", "iPad", "其他"]

# ── LSTM Model class (must match training definition) ────────────────────────

class LSTMModel(nn.Module):
    def __init__(self, input_size=1, hidden_size=64, num_layers=2, dropout=0.2):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size, hidden_size, num_layers,
            batch_first=True, dropout=dropout if num_layers > 1 else 0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout / 2),
            nn.Linear(hidden_size // 2, 1),
        )

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        out = self.dropout(lstm_out[:, -1, :])
        out = self.fc(out)
        return out


# ── Load helpers ─────────────────────────────────────────────────────────────

def _load_joblib(name):
    """Lazy-load a joblib model by filename."""
    if name not in _model_cache:
        path = MODELS_DIR / name
        if not path.exists():
            raise FileNotFoundError(f"模型文件未找到: {path}")
        _model_cache[name] = joblib.load(str(path))
        logger.info(f"Loaded model: {name}")
    return _model_cache[name]


def _load_lstm():
    """Lazy-load the PyTorch LSTM model."""
    if "lstm" not in _model_cache:
        path = MODELS_DIR / "lstm.pth"
        if not path.exists():
            raise FileNotFoundError(f"LSTM 模型文件未找到: {path}")
        checkpoint = torch.load(str(path), map_location="cpu", weights_only=False)
        hidden_size = checkpoint.get("hidden_size", 64)
        num_layers = checkpoint.get("num_layers", 2)
        seq_len = checkpoint.get("sequence_length", 7)

        model = LSTMModel(1, hidden_size, num_layers, dropout=0.2)
        model.load_state_dict(checkpoint["model_state_dict"])
        model.eval()

        scaler = checkpoint.get("scaler")
        _model_cache["lstm"] = {"model": model, "scaler": scaler, "seq_len": seq_len}
        logger.info(f"Loaded LSTM model (seq_len={seq_len}, hidden={hidden_size})")
    return _model_cache["lstm"]


def _load_video_data():
    """Load source video CSV."""
    if "video_df" not in _model_cache:
        csv_files = sorted(DATA_SOURCE_DIR.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"CSV 数据未找到: {DATA_SOURCE_DIR}")
        _model_cache["video_df"] = pd.read_csv(str(csv_files[0]))
        logger.info(f"Loaded video data: {len(_model_cache['video_df'])} rows")
    return _model_cache["video_df"]


def _load_timeseries_data():
    """Load timeseries CSV for LSTM."""
    ts_path = DATA_SOURCE_DIR / "video_timeseries.csv"
    if not ts_path.exists():
        raise FileNotFoundError(f"时序数据未找到: {ts_path}")
    if "timeseries_df" not in _model_cache:
        _model_cache["timeseries_df"] = pd.read_csv(str(ts_path))
        logger.info(f"Loaded timeseries data: {len(_model_cache['timeseries_df'])} rows")
    return _model_cache["timeseries_df"]


# ── Popularity prediction ────────────────────────────────────────────────────

def predict_popularity(data: dict) -> dict:
    """Run RandomForest inference and return result dict."""
    model_data = _load_joblib("random_forest.joblib")
    model = model_data if not isinstance(model_data, dict) else model_data.get("model")

    gender_val = 0 if data["gender"] == "男" else 1
    auth_type_val = AUTH_TYPES.index(data["auth_type"])
    device_type_val = DEVICE_TYPES.index(data["device_type"])
    category_val = CATEGORIES.index(data["category"])
    province_val = PROVINCES.index(data["province"])
    weekday_val = WEEKDAYS.index(data["weekday"])
    active_time_val = ACTIVE_TIMES.index(data["active_time"])

    X = np.array([[
        gender_val, auth_type_val, device_type_val, category_val,
        province_val, weekday_val, active_time_val,
        data["user_age"], data["user_level"], data["follower_count"],
        data["following_count"], data["days_registered"],
        data["video_duration"], data["publish_hour"],
    ]])

    prediction = model.predict(X)[0]
    estimated_views = int(np.expm1(prediction))

    if prediction < 9.50:
        level = "普通"
        level_color = "#3498db"
    elif prediction < 9.55:
        level = "良好"
        level_color = "#2ecc71"
    elif prediction < 9.65:
        level = "热门"
        level_color = "#f1c40f"
    elif prediction < 9.75:
        level = "爆款"
        level_color = "#e67e22"
    else:
        level = "超级爆款"
        level_color = "#e74c3c"

    return {
        "estimated_views": estimated_views,
        "popularity_level": level,
        "level_color": level_color,
        "confidence": round(min(prediction / 10.0, 0.99), 4),
    }


# ── Cluster prediction ───────────────────────────────────────────────────────

def predict_cluster(data: dict) -> dict:
    """Run KMeans inference and return result dict."""
    model_data = _load_joblib("kmeans.joblib")
    model = model_data if not isinstance(model_data, dict) else model_data.get("model")
    scaler = model_data.get("scaler") if isinstance(model_data, dict) else None

    avg_engagement = (
        data["total_likes"] + data["total_comments"] * 2 + data["total_shares"] * 3
    ) / (data["video_count"] + 1)

    features = pd.DataFrame([[5000,
        data["user_age"], data["user_level"], data["follower_count"],
        data["following_count"], data["days_registered"],
        data["total_views"], data["total_likes"], data["total_comments"],
        data["total_shares"], data["total_favorites"],
        data["video_count"], avg_engagement,
    ]], columns=CLUSTER_FEATURE_ORDER)

    features_scaled = scaler.transform(features) if scaler else features.values
    cluster = int(model.predict(features_scaled)[0])

    name, desc, color = CLUSTER_DESCRIPTIONS.get(cluster, ("未知", "未知群体", "#95a5a6"))

    return {
        "cluster_id": cluster,
        "cluster_name": name,
        "cluster_desc": desc,
        "cluster_color": color,
        "avg_engagement": round(avg_engagement, 2),
    }


# ── LSTM prediction ──────────────────────────────────────────────────────────

def predict_lstm_single(video_id: str) -> dict:
    """Predict future 7 days for a single video."""
    lstm_data = _load_lstm()
    model = lstm_data["model"]
    scaler = lstm_data["scaler"]
    seq_len = lstm_data["seq_len"]

    ts_df = _load_timeseries_data()
    time_col = "日期" if "日期" in ts_df.columns else "date"
    view_col = "播放量" if "播放量" in ts_df.columns else "view_count"
    vid_col = "视频ID" if "视频ID" in ts_df.columns else "video_id"

    video_data = ts_df[ts_df[vid_col] == video_id].sort_values(time_col)
    if video_data.empty:
        raise ValueError(f"视频 {video_id} 未找到")

    history_views = video_data[view_col].values
    if len(history_views) < seq_len:
        raise ValueError(f"历史数据不足 {seq_len} 天")

    log_views = np.log1p(history_views).astype(np.float64)
    seq = log_views[-seq_len:].copy()
    future_preds = []

    for _ in range(7):
        seq_scaled = scaler.transform(seq.reshape(-1, 1)).reshape(1, seq_len, 1)
        seq_tensor = torch.FloatTensor(seq_scaled)
        with torch.no_grad():
            pred_scaled = model(seq_tensor).cpu().numpy()[0, 0]
        pred_log = scaler.inverse_transform([[pred_scaled]])[0, 0]
        pred = max(0, int(np.expm1(pred_log)))
        future_preds.append(pred)
        seq = np.append(seq[1:], pred_log)

    total_pred = sum(future_preds)
    avg_pred = total_pred // 7
    trend = (
        "上升" if future_preds[-1] > future_preds[0]
        else "下降" if future_preds[-1] < future_preds[0]
        else "稳定"
    )

    return {
        "video_id": video_id,
        "history_views": [int(v) for v in history_views[-30:]],  # last 30 days
        "future_predictions": future_preds,
        "total_pred": total_pred,
        "avg_pred": avg_pred,
        "trend": trend,
        "peak_value": max(future_preds),
        "peak_day": future_preds.index(max(future_preds)) + 1,
        "details": [
            {"day": i + 1, "predicted_views": v} for i, v in enumerate(future_preds)
        ],
    }


def predict_lstm_batch(sort_by: str = "total_desc", top_n: int = 20, video_id_start: str = "", video_id_end: str = "") -> dict:
    """Return batch prediction overview from pre-computed CSV + real DB stats."""
    # Compute real stats from the database
    try:
        import sqlite3
        db_path = SERVER_DIR / "db.sqlite3"
        conn = sqlite3.connect(str(db_path))
        cur = conn.cursor()

        # Filter by video ID range if provided
        where_clause = ""
        params = []
        if video_id_start:
            where_clause += " AND video_id >= ?"
            params.append(video_id_start)
        if video_id_end:
            where_clause += " AND video_id <= ?"
            params.append(video_id_end)

        cur.execute(f"SELECT COUNT(*) FROM dataset WHERE 1=1{where_clause}", params)
        db_total = cur.fetchone()[0]
        cur.execute(f"SELECT view_count FROM dataset WHERE 1=1{where_clause}", params)
        db_views = [r[0] for r in cur.fetchall()]
        db_avg = int(sum(db_views) / len(db_views)) if db_views else 0
        db_sorted = sorted(db_views)
        db_median = db_sorted[len(db_sorted) // 2] if db_sorted else 0
        conn.close()
    except Exception:
        db_total = 0
        db_avg = 0
        db_median = 0

    # Pre-computed CSV predictions (may have fewer rows)
    eval_dir = PROJECT_DIR / "algorithm" / "runs" / "eval"
    csv_path = eval_dir / "lstm_future_predictions.csv"

    items = []
    if csv_path.exists():
        df = pd.read_csv(str(csv_path))
        vid_col = "视频ID"
        hot_col_csv = [c for c in df.columns if "是否热门" in c or "is_hot" in c.lower() or "hot" in c.lower()][0] if any("是否热门" in c or "is_hot" in c.lower() or "hot" in c.lower() for c in df.columns) else None

        if video_id_start:
            df = df[df[vid_col] >= video_id_start]
        if video_id_end:
            df = df[df[vid_col] <= video_id_end]

        day_cols = [c for c in df.columns if c.startswith("pred_day")]
        df["total_pred"] = df[day_cols].sum(axis=1)

        if sort_by == "total_asc":
            df = df.sort_values("total_pred", ascending=True)
        else:
            df = df.sort_values("total_pred", ascending=False)

        display = df.head(top_n).copy()
        for _, row in display.iterrows():
            raw_hot = str(row.get(hot_col_csv, "")) if hot_col_csv else ""
            is_hot = "是" if raw_hot in ("1", "是", "true", "True") else "否"
            items.append({
                "video_id": str(row.get(vid_col, "")),
                "is_hot": is_hot,
                "total_pred": int(row["total_pred"]),
                "daily": [int(row[c]) for c in day_cols],
            })

    return {
        "total_videos": db_total,
        "avg_prediction": db_avg,
        "median_prediction": db_median,
        "items": items,
    }


# ── Recommendations ──────────────────────────────────────────────────────────

def _format_number(num):
    if pd.isna(num):
        return "0"
    num = int(num)
    if num >= 10000:
        return f"{num / 10000:.1f}万"
    return str(num)


def _get_video_meta(df):
    """Extract metadata (stats, categories, tags, hot videos, users) from video DataFrame."""
    cat_col = "视频分类" if "视频分类" in df.columns else "category"
    tags_col = "话题标签" if "话题标签" in df.columns else "tags"
    hot_col = "是否热门" if "是否热门" in df.columns else "is_hot"
    views_col = "播放量" if "播放量" in df.columns else "view_count"
    user_id_col = "用户ID" if "用户ID" in df.columns else "user_id"
    nickname_col = "用户昵称" if "用户昵称" in df.columns else "author"

    all_categories = sorted(df[cat_col].dropna().unique().tolist())
    all_tags_raw = df[tags_col].dropna().str.split().explode()
    all_tags = [t for t in all_tags_raw.value_counts().head(30).index.tolist() if str(t).startswith("#")]
    hot_count = int(len(df[df[hot_col] == "是"]))
    avg_views = _format_number(df[views_col].mean())
    total_videos = len(df)
    total_categories = len(all_categories)

    hot_df = df[df[hot_col] == "是"].nlargest(5, views_col)
    hot_videos = []
    for _, row in hot_df.iterrows():
        hot_videos.append({
            "title": row.get("视频标题", row.get("video_title", "")),
            "author": row.get("用户昵称", row.get("author", "")),
            "category": row.get("视频分类", row.get("category", "")),
            "tags": str(row.get("话题标签", row.get("tags", ""))),
            "views": _format_number(row.get("播放量", row.get("view_count", 0))),
            "likes": _format_number(row.get("点赞数", row.get("like_count", 0))),
            "comments": int(row.get("评论数", row.get("comment_count", 0))),
            "shares": int(row.get("分享数", row.get("share_count", 0))),
            "duration": int(row.get("视频时长(秒)", row.get("video_duration", 0))),
            "is_hot": "是",
            "video_id": str(row.get("视频ID", row.get("video_id", ""))),
        })

    users_df = df[[user_id_col, nickname_col]].drop_duplicates(subset=user_id_col).head(200)
    users = [{"id": str(r[user_id_col]), "name": str(r[nickname_col])} for _, r in users_df.iterrows()]

    return {
        "stats": {
            "total_videos": total_videos,
            "total_categories": total_categories,
            "hot_count": hot_count,
            "avg_views": avg_views,
        },
        "categories": all_categories,
        "tags": all_tags,
        "hot_videos": hot_videos,
        "users": users,
    }


def _calculate_match_score(row, preferences):
    score = 0
    max_score = 0

    cats = preferences.get("categories", [])
    if cats:
        max_score += 40
        category = row.get("视频分类", row.get("category", ""))
        if category in cats:
            score += 40

    tags = preferences.get("tags", [])
    if tags:
        max_score += 30
        video_tags = str(row.get("话题标签", row.get("tags", "")))
        matched = sum(1 for t in tags if t in video_tags)
        if matched > 0:
            score += min(30, matched * 10)

    dur_range = preferences.get("duration_range", [0, 300])
    if dur_range and dur_range != [0, 300]:
        max_score += 15
        duration = row.get("视频时长(秒)", row.get("video_duration", 0))
        if dur_range[0] <= duration <= dur_range[1]:
            score += 15

    if preferences.get("prefer_hot"):
        max_score += 15
        if str(row.get("是否热门", row.get("is_hot", "否"))) == "是":
            score += 15

    if max_score > 0:
        return int((score / max_score) * 100)
    return 50


def get_recommendations(prefs: dict) -> dict:
    """Return hybrid recommendations as a dict."""
    df = _load_video_data()
    top_n = prefs.get("top_n", 20)

    # Include metadata on first load (when called with minimal params)
    meta = _get_video_meta(df)
    is_first_load = top_n <= 1 and not prefs.get("categories") and not prefs.get("tags")
    if is_first_load:
        return {"total": 0, "items": [], **meta}

    # Filtering
    cats = prefs.get("categories", [])
    if cats:
        cat_col = "视频分类" if "视频分类" in df.columns else "category"
        df = df[df[cat_col].isin(cats)]

    dur_range = prefs.get("duration_range", [0, 300])
    dur_col = "视频时长(秒)" if "视频时长(秒)" in df.columns else "video_duration"
    df = df[(df[dur_col] >= dur_range[0]) & (df[dur_col] <= dur_range[1])]

    if prefs.get("only_hot"):
        hot_col = "是否热门" if "是否热门" in df.columns else "is_hot"
        df = df[df[hot_col] == "是"]

    # Scoring
    df["match_score"] = df.apply(lambda r: _calculate_match_score(r, prefs), axis=1)

    # Collaborative filtering if requested
    sort_by = prefs.get("sort_by", "match")
    use_cf = sort_by in ("cf", "hybrid") and prefs.get("user_id")

    if use_cf:
        cf_items = _cf_recommend(prefs["user_id"], df)
        if cf_items is not None and not cf_items.empty:
            vid_col = "视频ID" if "视频ID" in df.columns else "video_id"
            cf_items["match_score"] = cf_items[vid_col].map(
                df.set_index(vid_col)["match_score"] if vid_col in df.columns else {}
            )
            df = cf_items
            df["match_score"] = df["match_score"].fillna(0).astype(int)

    # Sort
    sort_col_map = {
        "match": "match_score",
        "views": "播放量" if "播放量" in df.columns else "view_count",
        "likes": "点赞数" if "点赞数" in df.columns else "like_count",
        "new": "发布时间" if "发布时间" in df.columns else "publish_time",
    }
    sort_col = sort_col_map.get(sort_by, "match_score")
    if sort_col in df.columns:
        df = df.sort_values(sort_col, ascending=(sort_by == "new"))

    df = df.head(top_n)

    # Build response
    items = []
    for _, row in df.iterrows():
        items.append({
            "title": row.get("视频标题", row.get("video_title", "")),
            "author": row.get("用户昵称", row.get("author", "")),
            "category": row.get("视频分类", row.get("category", "")),
            "tags": str(row.get("话题标签", row.get("tags", ""))),
            "views": _format_number(row.get("播放量", row.get("view_count", 0))),
            "likes": _format_number(row.get("点赞数", row.get("like_count", 0))),
            "comments": int(row.get("评论数", row.get("comment_count", 0))),
            "shares": int(row.get("分享数", row.get("share_count", 0))),
            "duration": int(row.get("视频时长(秒)", row.get("video_duration", 0))),
            "is_hot": str(row.get("是否热门", row.get("is_hot", "否"))),
            "match_score": int(row.get("match_score", 0)),
            "video_id": str(row.get("视频ID", row.get("video_id", ""))),
        })

    return {
        "total": len(items),
        "items": items,
    }


def _cf_recommend(user_id: str, df: pd.DataFrame):
    """Collaborative filtering recommendation for a user."""
    try:
        cf_data = _load_joblib("collaborative_filtering.joblib")
    except FileNotFoundError:
        return None

    cf_model = cf_data.get("model") if isinstance(cf_data, dict) else cf_data
    user_mapping = cf_model.user_mapping if hasattr(cf_model, "user_mapping") else {}
    user_idx = user_mapping.get(user_id, -1)
    if user_idx == -1:
        return None

    predictions = []
    user_row = cf_model.user_item_matrix[user_idx, :].toarray().flatten()
    rated_items = set(np.where(user_row != 0)[0])
    item_mapping = cf_model.item_mapping
    reverse_item_mapping = getattr(cf_model, "reverse_item_mapping", {})

    for item_id, item_idx in item_mapping.items():
        if item_idx not in rated_items:
            method = getattr(cf_model, "method", "user_based")
            if method == "user_based":
                pred = getattr(cf_model, "_predict_user_based", lambda u, i: 0)(user_idx, item_idx)
            else:
                pred = getattr(cf_model, "global_mean", 0)
            predictions.append((item_id, pred))

    predictions.sort(key=lambda x: x[1], reverse=True)
    top_ids = {item_id for item_id, _ in predictions[:60]}

    vid_col = "视频ID" if "视频ID" in df.columns else "video_id"
    result = df[df[vid_col].isin(top_ids)].copy()
    pred_dict = dict(predictions)
    result["cf_score"] = result[vid_col].map(pred_dict)

    sort_by = getattr(cf_model, "method", None)
    return result.sort_values("cf_score", ascending=False).head(20)
