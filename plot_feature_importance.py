import matplotlib.pyplot as plt
import numpy as np
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 特征重要性数据（从模型提取）
features = [
    "video_duration", "follower_count", "days_registered", "following_count",
    "user_level", "publish_hour", "category", "user_age",
    "province", "active_time", "weekday", "device_type",
    "auth_type", "gender"
]
importances = [
    0.123852, 0.123369, 0.122550, 0.117893,
    0.076652, 0.074921, 0.074530, 0.073348,
    0.066045, 0.044428, 0.044181, 0.036642,
    0.013438, 0.008151
]

# 中文标签
labels_cn = [
    "视频时长", "粉丝数", "注册天数", "关注数",
    "用户等级", "发布小时", "视频分类", "用户年龄",
    "所在省份", "活跃时段", "星期几", "设备类型",
    "认证类型", "性别"
]

# 按重要性排序（从高到低）
sorted_idx = np.argsort(importances)[::-1]
features_sorted = [features[i] for i in sorted_idx]
labels_sorted = [labels_cn[i] for i in sorted_idx]
importances_sorted = [importances[i] for i in sorted_idx]

# ===== 图1: 特征重要性条形图 =====
fig, ax = plt.subplots(figsize=(10, 7))
colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(features_sorted)))[::-1]
bars = ax.barh(range(len(features_sorted)), importances_sorted, color=colors, edgecolor='#2c3e50', height=0.7)
ax.set_yticks(range(len(features_sorted)))
ax.set_yticklabels([f"{cn} ({en})" for cn, en in zip(labels_sorted, features_sorted)], fontsize=11)
ax.invert_yaxis()
ax.set_xlabel("特征重要性 (Feature Importance)", fontsize=12)
ax.set_title("随机森林模型特征重要性排序", fontsize=14, fontweight='bold', pad=15)

# 在条形右边标注数值
for bar, val in zip(bars, importances_sorted):
    ax.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height()/2,
            f'{val:.4f}', va='center', fontsize=9)

ax.set_xlim(0, max(importances_sorted) * 1.15)
plt.tight_layout()
plt.savefig('C:\\Users\\86183\\project\\project\\feature_importance.png', dpi=200, bbox_inches='tight')
print("特征重要性图已保存", flush=True)

# ===== 图2: 随机森林算法示意图 =====
fig2, ax2 = plt.subplots(figsize=(12, 8))
ax2.axis('off')

# 标题
ax2.set_title("随机森林 (Random Forest) 算法原理示意图", fontsize=14, fontweight='bold', pad=20)

# 定义各层位置
# 第一层: 原始数据 + 自助采样
data_box = dict(boxstyle="round,pad=0.3", facecolor="#D4E6F1", edgecolor="#2C3E50", linewidth=1.5)
sample_box = dict(boxstyle="round,pad=0.3", facecolor="#FADBD8", edgecolor="#C0392B", linewidth=1.5)
tree_box = dict(boxstyle="round,pad=0.3", facecolor="#D5F5E3", edgecolor="#27AE60", linewidth=1.5)
pred_box = dict(boxstyle="round,pad=0.3", facecolor="#FEF9E7", edgecolor="#F39C12", linewidth=1.5)
result_box = dict(boxstyle="round,pad=0.4", facecolor="#E8DAEF", edgecolor="#8E44AD", linewidth=2)

# 第一行: 原始训练数据
ax2.text(0.5, 0.92, "原始训练数据集", fontsize=12, ha='center', va='center',
         bbox=dict(boxstyle="round,pad=0.4", facecolor="#AED6F1", edgecolor="#2C3E50", linewidth=2))

# 第二行: Bootstrap自助采样 → 多个子集
for i in range(5):
    x = 0.12 + i * 0.19
    ax2.text(x, 0.75, f"自助采样\n子集 {i+1}", fontsize=9, ha='center', va='center',
             bbox=sample_box)
    # 箭头从数据到子集
    ax2.annotate('', xy=(x, 0.82), xytext=(0.5, 0.88),
                 arrowprops=dict(arrowstyle='->', color='#C0392B', lw=1.2))

# 第三行: 决策树
for i in range(5):
    x = 0.12 + i * 0.19
    # 画树形符号
    tree_lines = [
        [(x, 0.55), (x-0.04, 0.47), (x+0.04, 0.47)],
        [(x, 0.55), (x-0.03, 0.62), (x+0.03, 0.62)],
        [(x-0.04, 0.47), (x-0.06, 0.40), (x-0.02, 0.40)],
        [(x+0.04, 0.47), (x+0.02, 0.40), (x+0.06, 0.40)],
    ]
    for line in tree_lines:
        ax2.plot([p[0] for p in line], [p[1] for p in line], color='#27AE60', lw=1.5)
    ax2.plot(x, 0.55, 'o', color='#27AE60', markersize=8)
    ax2.text(x, 0.55, f"决策树\n{i+1}", fontsize=9, ha='center', va='center',
             bbox=dict(boxstyle="circle,pad=0.3", facecolor="#D5F5E3", edgecolor="#27AE60", linewidth=1.5))
    # 箭头从子集到树
    ax2.annotate('', xy=(x, 0.66), xytext=(x, 0.72),
                 arrowprops=dict(arrowstyle='->', color='#27AE60', lw=1.2))

# "随机选择特征" 标注
ax2.text(0.88, 0.62, "每个节点随机选择\n部分特征进行分裂", fontsize=8, ha='center',
         bbox=dict(boxstyle="round,pad=0.2", facecolor="#FADBD8", edgecolor='none', alpha=0.7))

# 第四行: 预测结果
for i in range(5):
    x = 0.12 + i * 0.19
    ax2.text(x, 0.30, f"预测值 {i+1}", fontsize=9, ha='center', va='center',
             bbox=pred_box)
    ax2.annotate('', xy=(x, 0.37), xytext=(x, 0.43),
                 arrowprops=dict(arrowstyle='->', color='#F39C12', lw=1.2))

# 汇聚箭头 + 最终结果
# 横线汇聚
ax2.annotate('', xy=(0.42, 0.30), xytext=(0.12, 0.30),
             arrowprops=dict(arrowstyle='->', color='#8E44AD', lw=1.5, connectionstyle='arc3,rad=0'))
ax2.annotate('', xy=(0.58, 0.30), xytext=(0.80, 0.30),
             arrowprops=dict(arrowstyle='->', color='#8E44AD', lw=1.5, connectionstyle='arc3,rad=0'))
ax2.plot([0.42, 0.58], [0.30, 0.30], color='#8E44AD', lw=2)
ax2.annotate('', xy=(0.50, 0.18), xytext=(0.50, 0.30),
             arrowprops=dict(arrowstyle='->', color='#8E44AD', lw=2))

# 最终结果
ax2.text(0.5, 0.10, "取所有决策树预测结果的均值\n（回归任务）或多数投票（分类任务）\n\n最终预测结果", fontsize=11, ha='center', va='center',
         bbox=result_box)

# 图例说明
legend_text = (
    "算法流程说明:\n"
    "1. Bootstrap自助采样: 从原始数据中有放回地随机抽取N个样本子集\n"
    "2. 决策树训练: 对每个子集训练一棵决策树，每节点随机选择部分特征\n"
    "3. 集成预测: 所有决策树的预测结果取平均（回归）/ 多数投票（分类）\n\n"
    f"本系统使用: 500棵决策树, 最大深度30, 回归任务(R²={0.619})"
)
ax2.text(0.02, 0.02, legend_text, fontsize=8, va='bottom', ha='left',
         bbox=dict(boxstyle="round,pad=0.4", facecolor='white', edgecolor='#BDC3C7', alpha=0.8))

plt.savefig('C:\\Users\\86183\\project\\project\\random_forest_schematic.png', dpi=200, bbox_inches='tight')
print("随机森林示意图已保存", flush=True)
