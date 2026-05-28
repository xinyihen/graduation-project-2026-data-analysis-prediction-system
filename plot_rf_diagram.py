import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(1, 1, figsize=(14, 9))
ax.set_xlim(-1, 19)
ax.set_ylim(-1, 10)
ax.axis('off')
ax.set_facecolor('white')

# ============================================================
# 辅助函数
# ============================================================

def draw_box(ax, x, y, w, h, text, color, edge, fs=9, bold=False, fc=None):
    """绘制圆角矩形框"""
    fc = fc or color
    rect = mpatches.FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.12",
        facecolor=fc, edgecolor=edge, linewidth=1.5 if bold else 1.0,
        alpha=0.9
    )
    ax.add_patch(rect)
    ax.text(x, y, text, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal')


def draw_arrow(ax, x1, y1, x2, y2, color='#7f8c8d', lw=1.2, style='->'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color, lw=lw))


def draw_tree(ax, cx, cy, scale=1.0, color='#27ae60'):
    """画一棵简化的决策树结构"""
    s = scale
    # 根节点
    ax.plot(cx, cy, 'o', color=color, markersize=14 * s, zorder=5)
    ax.text(cx, cy, 'R', ha='center', va='center', fontsize=8 * s, color='white', fontweight='bold', zorder=6)
    # 左子树
    ax.plot([cx, cx - 0.22 * s], [cy - 0.12 * s, cy - 0.40 * s], color=color, lw=1.2 * s)
    ax.plot(cx - 0.22 * s, cy - 0.40 * s, 'o', color=color, markersize=10 * s, zorder=5)
    ax.text(cx - 0.22 * s, cy - 0.40 * s, 'L', ha='center', va='center', fontsize=7 * s, color='white', fontweight='bold', zorder=6)
    # 右子树
    ax.plot([cx, cx + 0.22 * s], [cy - 0.12 * s, cy - 0.40 * s], color=color, lw=1.2 * s)
    ax.plot(cx + 0.22 * s, cy - 0.40 * s, 'o', color=color, markersize=10 * s, zorder=5)
    ax.text(cx + 0.22 * s, cy - 0.40 * s, 'R', ha='center', va='center', fontsize=7 * s, color='white', fontweight='bold', zorder=6)
    # 叶子节点
    for dx in [-0.35, -0.10, 0.10, 0.35]:
        ax.plot([cx + dx * 0.65, cx + dx], [cy - 0.40 * s, cy - 0.65 * s], color=color, lw=1.0 * s)
        ax.plot(cx + dx, cy - 0.65 * s, 's', color='#a8e6cf', markersize=6 * s, zorder=5)


# ============================================================
# 区域标题
# ============================================================
fig.suptitle('随机森林（Random Forest）算法原理', fontsize=18, fontweight='bold', y=0.98, color='#2c3e50')

# 阶段标签
stages = [
    (9, 9.3, 'Stage 1: 原始数据', '#2980b9'),
    (9, 7.2, 'Stage 2: Bootstrap自助采样', '#e67e22'),
    (9, 5.0, 'Stage 3: 决策树训练（随机特征选择）', '#27ae60'),
    (9, 2.6, 'Stage 4: 集成预测（Bagging）', '#8e44ad'),
]
for sx, sy, stitle, scolor in stages:
    ax.text(sx, sy, stitle, ha='center', va='center', fontsize=11, fontweight='bold', color=scolor)


# ============================================================
# Stage 1: 原始数据集
# ============================================================
draw_box(ax, 9, 8.5, 4.5, 0.7,
         "原始训练数据集  |  N 个样本  |  14 维特征\n(视频时长、粉丝数、注册天数、...、性别)",
         '#d4e6f1', '#2980b9', fs=9)

# 从数据集向下箭头
for i in range(5):
    dx = 2 + i * 3.5
    draw_arrow(ax, 9, 8.1, dx, 7.5, '#e67e22', 1.0)


# ============================================================
# Stage 2: Bootstrap 自助采样 → 5个子集
# ============================================================
for i in range(5):
    dx = 2 + i * 3.5
    draw_box(ax, dx, 6.8, 2.8, 0.7,
             f"自助采样子集 {i+1}\n(有放回抽样, 约 63.2% 原样本)",
             '#fdebd0', '#e67e22', fs=7.5)

# 子集向下箭头
for i in range(5):
    dx = 2 + i * 3.5
    draw_arrow(ax, dx, 6.4, dx, 5.7, '#27ae60', 1.0)


# ============================================================
# Stage 3: 决策树
# ============================================================
tree_positions = [2, 5.5, 9, 12.5, 16]
for i, dx in enumerate(tree_positions):
    draw_tree(ax, dx, 5.1, scale=0.9, color='#27ae60')
    # 树标签
    draw_box(ax, dx, 3.8, 2.0, 0.5, f"决策树 {i+1}", '#d5f5e3', '#27ae60', fs=8)

# "随机特征选择" 标注
ax.annotate('每个节点随机选择\n√m 个特征 (m=14)\n取最优分裂',
            xy=(17, 5.5), xytext=(18.2, 5.5),
            ha='center', va='center', fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor='#fadbd8', edgecolor='#e74c3c', alpha=0.8),
            arrowprops=dict(arrowstyle='->', color='#e74c3c', lw=1.2))

# 树向下箭头
for i, dx in enumerate(tree_positions):
    draw_arrow(ax, dx, 3.5, dx, 2.9, '#8e44ad', 1.0)


# ============================================================
# Stage 4: 集成预测
# ============================================================
# 预测值框
for i, dx in enumerate(tree_positions):
    draw_box(ax, dx, 2.3, 1.8, 0.5, f"预测值 {i+1}", '#e8daef', '#8e44ad', fs=8)

# 汇聚线
# 水平汇聚线
ax.plot([2, 5.5, 9, 12.5, 16], [1.9, 1.9, 1.9, 1.9, 1.9],
        color='#8e44ad', lw=2, zorder=3)
# 汇聚箭头到最终结果
ax.plot([2, 9], [1.9, 1.9], color='#8e44ad', lw=2, zorder=3)
draw_arrow(ax, 9, 1.9, 9, 1.2, '#8e44ad', 2.0)

# 最终结果框
draw_box(ax, 9, 0.5, 6.0, 1.0,
         "集成预测结果：取所有决策树预测的均值\n回归任务：ŷ = (1/T) Σ ŷᵢ    分类任务：多数投票",
         '#d5f5e3', '#1e8449', fs=9, bold=True)


# ============================================================
# 参数信息面板
# ============================================================
info_text = (
    "模型参数\n"
    "─────────────────\n"
    "决策树数量 (T):  500\n"
    "最大深度:           30\n"
    "特征维度 (m):     14\n"
    "节点最小样本:     5\n"
    "模型评估 R²:      0.619\n"
    "RMSE:                  0.536"
)
ax.text(18.5, 7.0, info_text, ha='left', va='top', fontsize=8,
        bbox=dict(boxstyle="round,pad=0.6", facecolor='#f8f9fa', edgecolor='#bdc3c7', linewidth=1.2))


# ============================================================
# 图例说明
# ============================================================
legend_y = 0.2
legend_text = (
    "算法流程:\n"
    "1. Bootstrap采样: 从原始数据中有放回地随机抽取 N 个样本，生成 T 个子集\n"
    "2. 随机特征选择: 每个节点从 m 个特征中随机选择 √m 个候选特征，选最优分裂\n"
    "3. 并行训练: 对每个子集独立训练一棵决策树，不剪枝\n"
    "4. Bagging集成: 所有决策树的预测结果取平均值（回归）或多数投票（分类）\n"
    "5. 优势: 降低过拟合风险，提高泛化能力，对高维数据鲁棒"
)
ax.text(-0.5, -0.3, legend_text, ha='left', va='bottom', fontsize=7.5,
        bbox=dict(boxstyle="round,pad=0.5", facecolor='white', edgecolor='#bdc3c7', alpha=0.85))


plt.subplots_adjust(top=0.92)
plt.savefig('C:\\Users\\86183\\project\\project\\random_forest_schematic_v2.png', dpi=250, bbox_inches='tight', facecolor='white')
print("重绘完成: random_forest_schematic_v2.png", flush=True)
