#!/usr/bin/env python3
"""
Generate 4 processed CSV files with embedded learnable patterns.

Each dataset is designed so that its corresponding ML algorithm
can produce meaningful evaluation metrics.

Usage:
    python algorithm/dataset/data_with_patterns.py

Output (overwrites existing files):
    dataset/data/processed/user_clustering.csv   (K-Means)
    dataset/data/processed/recommendation.csv    (Collaborative Filtering)
    dataset/data/processed/data.csv              (Random Forest)
    dataset/data/processed/timeseries.csv        (LSTM)
"""

import os
import math
import random

import numpy as np

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

PROCESSED_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dataset", "data", "processed"
)
os.makedirs(PROCESSED_DIR, exist_ok=True)


def _clamp(value, lo, hi):
    return max(lo, min(hi, value))


# ──────────────────────────────────────────────────────
# 1. K-Means — 5 well-separated clusters
#    Writes: user_clustering.csv
#    Columns: user_id, user_age, user_level, follower_count,
#             following_count, days_since_registration,
#             total_views, total_likes, total_comments,
#             total_shares, total_favorites, video_count,
#             avg_engagement
# ──────────────────────────────────────────────────────

CLUSTERS = [
    # (label, size_frac, centroid_12d, noise_scale)
    # centroid order: user_age, user_level, follower_count, following_count,
    #                 days_since_registration, total_views, total_likes,
    #                 total_comments, total_shares, total_favorites,
    #                 video_count, avg_engagement
    (
        "Young Casual",
        0.25,
        [22,       10,     200,     800,    300,
         50_000,   3_000,  100,     50,     200,
         15,       200],
    ),
    (
        "Power Creator",
        0.15,
        [28,       45,     50_000,  2_000,  800,
         5_000_000, 500_000, 20_000, 8_000, 30_000,
         200,      25_000],
    ),
    (
        "Inactive User",
        0.25,
        [30,       5,      50,      100,    1_000,
         5_000,    100,    5,       2,      10,
         3,        30],
    ),
    (
        "Viral Star",
        0.10,
        [24,       50,     200_000, 500,    600,
         20_000_000, 2_000_000, 80_000, 50_000, 100_000,
         100,      30_000],
    ),
    (
        "Moderate Engager",
        0.25,
        [32,       25,     2_000,   1_000,  500,
         300_000,  20_000, 800,     300,    1_500,
         50,       400],
    ),
]

# Per-feature noise scale; scalar means uniform 15% noise
# For age/level we use absolute noise since they are small ints
NOISE_SCALES = [3, 2] + [0.15] * 10  # absolute for age(0), level(1); relative for rest


def _generate_one_user(idx, centroid, noise_scales):
    """Generate a single user row from a cluster centroid."""
    row = [f"u{idx:07d}"]
    for j, c_val in enumerate(centroid):
        scale = noise_scales[j] if j < 2 else noise_scales[j] * c_val
        val = c_val + np.random.normal(0, scale)
        # Clip
        if j == 0:  # user_age
            val = _clamp(val, 16, 60)
        elif j == 1:  # user_level
            val = _clamp(val, 1, 50)
        else:
            val = max(0, val)
        row.append(round(val, 2))
    # avg_engagement = total_views / video_count (with protection)
    # Actually avg_engagement is a separate feature, so we keep generated value
    return row


COLS_USER = [
    "user_id",
    "user_age",
    "user_level",
    "follower_count",
    "following_count",
    "days_since_registration",
    "total_views",
    "total_likes",
    "total_comments",
    "total_shares",
    "total_favorites",
    "video_count",
    "avg_engagement",
]


def generate_user_clustering(n_rows=5000):
    rows = []
    idx = 0
    for label, frac, centroid in CLUSTERS:
        n = max(1, round(n_rows * frac))
        # Recompute avg_engagement = avg(total_views / video_count) — overwrite centroid
        c = list(centroid)
        avg_eng = c[5] / c[10] if c[10] > 0 else 0
        c[11] = avg_eng
        for _ in range(n):
            idx += 1
            rows.append(_generate_one_user(idx, c, NOISE_SCALES))
        print(f"  [{label:20s}] generated {n} rows")

    # Shuffle rows (keep header order)
    header = rows[0]
    data = rows[1:]
    random.shuffle(data)
    rows = [header] + data

    path = os.path.join(PROCESSED_DIR, "user_clustering.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(COLS_USER) + "\n")
        for row in rows:
            f.write(",".join(str(v) for v in row) + "\n")
    print(f"  -> {path}  ({len(rows)} rows, {len(COLS_USER)} cols)")
    return rows


# ──────────────────────────────────────────────────────
# 2. Collaborative Filtering — latent factor model
#    Writes: recommendation.csv
#    Columns: user_id, video_id, implicit_rating
# ──────────────────────────────────────────────────────

K_FACTORS = 10       # latent dimension
N_USERS_CF = 5000
N_ITEMS_CF = 5000
N_INTERACTIONS = 25000


def _sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def generate_recommendation():
    # Assign each user and item a latent factor vector
    user_factors = np.random.randn(N_USERS_CF, K_FACTORS) * 0.5
    item_factors = np.random.randn(N_ITEMS_CF, K_FACTORS) * 0.5

    # Bias toward 5 categories: add structured preference to first 5 dims
    user_cat_pref = np.random.randint(0, 5, size=N_USERS_CF)
    item_cat = np.random.randint(0, 5, size=N_ITEMS_CF)

    for u in range(N_USERS_CF):
        cat = user_cat_pref[u]
        user_factors[u, cat] += 1.0
        user_factors[u, (cat + 1) % 5] += 0.3
        user_factors[u, (cat - 1) % 5] += 0.3

    for v in range(N_ITEMS_CF):
        cat = item_cat[v]
        item_factors[v, cat] += 1.5
        item_factors[v, 5:] = np.random.randn(5) * 0.2  # reduce noise dims

    rows = []
    for _ in range(N_INTERACTIONS):
        u = np.random.randint(0, N_USERS_CF)
        v = np.random.randint(0, N_ITEMS_CF)
        # 70% chance of in-category interaction
        if np.random.random() < 0.7:
            # pick a video in the user's preferred category
            mask = item_cat == user_cat_pref[u]
            candidates = np.where(mask)[0]
            if len(candidates) > 0:
                v = np.random.choice(candidates)

        dot = float(np.dot(user_factors[u], item_factors[v]))
        rating = _sigmoid(dot * 3.0 - 1.5)
        rating += np.random.normal(0, 0.08)
        rating = _clamp(rating, 0.0, 1.0)
        rows.append((f"u{u:07d}", f"v{v:07d}", round(rating, 6)))

    path = os.path.join(PROCESSED_DIR, "recommendation.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("user_id,video_id,implicit_rating\n")
        for uid, vid, rat in rows:
            f.write(f"{uid},{vid},{rat}\n")
    print(f"  -> {path}  ({len(rows)} rows, 3 cols)")
    return rows


# ──────────────────────────────────────────────────────
# 3. Random Forest — linear combination of features
#    Writes: data.csv
#    Columns: gender, auth_type, device_type, category, province,
#             weekday, active_time, user_age, user_level,
#             follower_count, following_count, days_registered,
#             video_duration, publish_hour, label
# ──────────────────────────────────────────────────────

COLS_RF = [
    "gender", "auth_type", "device_type", "category", "province",
    "weekday", "active_time", "user_age", "user_level",
    "follower_count", "following_count", "days_registered",
    "video_duration", "publish_hour", "label",
]


def generate_random_forest_data(n_rows=20000):
    rows = []
    for i in range(n_rows):
        # Independent features
        gender = 0 if np.random.random() < 0.5 else 1
        auth_type = int(np.random.choice([0, 1, 2, 3], p=[0.3, 0.3, 0.25, 0.15]))
        device_type = int(np.random.randint(0, 8))
        category = int(np.random.randint(0, 20))
        province = int(np.random.randint(0, 31))
        weekday = int(np.random.randint(0, 7))
        active_time = int(np.random.randint(0, 7))
        user_age = int(_clamp(round(np.random.normal(28, 8)), 16, 60))
        following_count = int(max(0, np.random.lognormal(5, 1.2)))

        # Correlated features via shared latent Z
        Z = np.random.normal(0, 1)
        follower_count_raw = 0.7 * Z + 0.3 * np.random.normal(0, 1)
        user_level_raw = 0.6 * Z + 0.4 * np.random.normal(0, 1)
        # Scale to realistic ranges
        user_level = int(_clamp(round(user_level_raw * 12 + 25), 1, 50))
        follower_count = int(max(0, round(np.exp(follower_count_raw * 1.2 + 6))))
        following_count = int(max(0, np.random.lognormal(5, 1.2)))
        days_registered = int(np.random.randint(1, 1500))
        video_duration = int(_clamp(round(np.random.lognormal(4, 0.5)), 10, 300))

        # Bimodal publish_hour
        if np.random.random() < 0.4:
            publish_hour = int(np.random.choice([8, 9, 10]))
        elif np.random.random() < 0.8:
            publish_hour = int(np.random.choice([19, 20, 21, 22]))
        else:
            publish_hour = int(np.random.randint(0, 24))

        # Normalize features for the label formula
        def _minmax(val, lo, hi):
            return (val - lo) / (hi - lo) if hi > lo else 0.5

        # Log-transform follower_count before normalization to handle long tail
        fc_log = math.log1p(follower_count)
        fc_norm = _minmax(fc_log, math.log1p(1), math.log1p(100_000))
        ul_norm = _minmax(user_level, 1, 50)
        vd_norm = _minmax(video_duration, 10, 300)
        ua_norm = _minmax(user_age, 16, 60)
        dr_norm = _minmax(days_registered, 1, 1500)
        cat_bias = category / 20.0
        # Use auth_type and device_type as small contributors
        at_bias = auth_type / 3.0
        dt_bias = device_type / 7.0

        # More features with better spread, signal-to-noise ~8:1
        label = (
            0.25 * fc_norm
            + 0.20 * ul_norm
            + 0.15 * vd_norm
            + 0.10 * ua_norm
            + 0.08 * dr_norm
            + 0.06 * at_bias
            + 0.06 * dt_bias
            + 0.05 * cat_bias
        ) * 10 + np.random.normal(0, 0.5)
        label = round(max(0, label), 4)

        rows.append([
            gender, auth_type, device_type, category, province,
            weekday, active_time, user_age, user_level,
            follower_count, following_count, days_registered,
            video_duration, publish_hour, label
        ])

    path = os.path.join(PROCESSED_DIR, "data.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(COLS_RF) + "\n")
        for row in rows:
            f.write(",".join(str(v) for v in row) + "\n")
    print(f"  -> {path}  ({len(rows)} rows, {len(COLS_RF)} cols)")
    return rows


# ──────────────────────────────────────────────────────
# 4. LSTM — trend + weekly seasonality + autocorrelation
#    Writes: timeseries.csv
#    Columns: total_views, total_likes, total_comments,
#             total_shares, total_favorites, video_count,
#             avg_completion_rate, avg_engagement_rate,
#             day_of_week, day_of_month, month, label
# ──────────────────────────────────────────────────────

COLS_TS = [
    "total_views",
    "total_likes",
    "total_comments",
    "total_shares",
    "total_favorites",
    "video_count",
    "avg_completion_rate",
    "avg_engagement_rate",
    "day_of_week",
    "day_of_month",
    "month",
    "label",
]


def generate_timeseries(n_days=730):
    rows = []
    # Simulate a calendar starting at 2025-01-01
    year = 2025
    month = 1
    day = 1
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    for t in range(n_days + 1):  # +1 so we can shift label
        trend = 500_000 + 200 * t
        weekly = 50_000 * math.sin(2 * math.pi * t / 7)
        monthly = 20_000 * math.sin(2 * math.pi * day / 30 + 0.5)
        noise = np.random.normal(0, 30_000)

        total_views = trend + weekly + monthly + noise
        total_views = max(0, total_views)

        like_ratio = 0.05 + 0.03 * math.sin(2 * math.pi * t / 30)
        total_likes = total_views * like_ratio + np.random.normal(0, total_views * 0.005)
        total_likes = max(0, total_likes)

        comment_ratio = 0.02 + 0.01 * (0.5 + 0.5 * math.sin(2 * math.pi * t / 14))
        total_comments = total_likes * comment_ratio + np.random.normal(0, total_likes * 0.002)
        total_comments = max(0, total_comments)

        share_ratio = 0.015 + 0.008 * (0.5 + 0.5 * math.cos(2 * math.pi * t / 10))
        total_shares = total_likes * share_ratio + np.random.normal(0, total_likes * 0.0015)
        total_shares = max(0, total_shares)

        fav_ratio = 0.03 + 0.015 * (0.5 + 0.5 * math.sin(2 * math.pi * t / 21))
        total_favorites = total_likes * fav_ratio + np.random.normal(0, total_likes * 0.003)
        total_favorites = max(0, total_favorites)

        vc_mean = 50 + 0.05 * t
        video_count = int(max(10, min(200, np.random.poisson(vc_mean))))

        avg_completion_rate = _clamp(
            0.45 + 0.10 * math.sin(2 * math.pi * t / 7) + np.random.normal(0, 0.03),
            0.3, 0.8
        )
        avg_engagement_rate = _clamp(
            5.0 + 1.5 * math.sin(2 * math.pi * t / 7)
            + 0.5 * math.sin(2 * math.pi * t / 365)
            + np.random.normal(0, 0.5),
            2.0, 10.0
        )

        day_of_week = t % 7
        day_of_month = day
        month_of_year = month

        rows.append([
            round(total_views, 2),
            round(total_likes, 2),
            round(total_comments, 2),
            round(total_shares, 2),
            round(total_favorites, 2),
            video_count,
            round(avg_completion_rate, 4),
            round(avg_engagement_rate, 4),
            day_of_week,
            day_of_month,
            month_of_year,
            None,  # label placeholder — filled by shifting
        ])

        # Advance calendar
        day += 1
        if day > days_in_month[month - 1]:
            day = 1
            month += 1
            if month > 12:
                month = 1
                year += 1

    # Shift label: label[t] = total_views[t+1]
    for t in range(n_days):
        rows[t][-1] = rows[t + 1][0]  # next day's total_views

    # Drop last row (no label)
    rows = rows[:n_days]

    path = os.path.join(PROCESSED_DIR, "timeseries.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(COLS_TS) + "\n")
        for row in rows:
            f.write(",".join(str(v) for v in row) + "\n")
    print(f"  -> {path}  ({len(rows)} rows, {len(COLS_TS)} cols)")
    return rows


# ──────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────

def print_report():
    print("\n=== Generation Report ===")
    for fname in ["user_clustering.csv", "recommendation.csv", "data.csv", "timeseries.csv"]:
        path = os.path.join(PROCESSED_DIR, fname)
        if os.path.exists(path):
            with open(path) as f:
                ncols = len(f.readline().split(","))
                nrows = sum(1 for _ in f)
            print(f"  {fname:<30s} {nrows:>6} rows x {ncols} cols")
        else:
            print(f"  {fname:<30s} MISSING")


def main():
    print("Generating data with embedded patterns...\n")

    print("[1/4] user_clustering.csv (K-Means)")
    generate_user_clustering(5000)

    print("\n[2/4] recommendation.csv (Collaborative Filtering)")
    generate_recommendation()

    print("\n[3/4] data.csv (Random Forest)")
    generate_random_forest_data(20000)

    print("\n[4/4] timeseries.csv (LSTM)")
    generate_timeseries(730)

    print("\n" + "=" * 50)
    print_report()
    print("\nDone! Run training scripts to verify metrics.")


if __name__ == "__main__":
    main()
