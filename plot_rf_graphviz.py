from graphviz import Digraph
import os

# 确保 Graphviz dot.exe 在 PATH 中
os.environ['PATH'] += r';C:\Program Files\Graphviz\bin'

# ============================================================
# 整体流程图 — 使用 subgraph 分阶段布局
# ============================================================
dot = Digraph(name='RandomForest', format='png')
dot.attr(
    rankdir='TB',
    splines='ortho',
    fontname='SimHei',
    fontsize='12',
    bgcolor='white',
    dpi='250',
    label='随机森林（Random Forest）算法原理图',
    labelloc='t',
    labeljust='c',
    pad='0.5'
)

dot.attr('node', shape='box', style='filled,rounded', fontname='SimHei')

# ============================================================
# Stage 1: 原始数据集
# ============================================================
dot.node('data', '原始训练数据集\nN 个样本 · 14 维特征\n(视频时长、粉丝数、注册天数、…、性别)',
         fillcolor='#D4E6F1', color='#2980B9', fontsize='10')

# ============================================================
# Stage 2: Bootstrap 自助采样 → 5个子集
# ============================================================
with dot.subgraph(name='cluster_bootstrap') as sg:
    sg.attr(label='Bootstrap 自助采样', style='dashed', color='#E67E22', fontsize='11', fontcolor='#E67E22')
    sg.attr('node', fillcolor='#FDEBD0', color='#E67E22', fontsize='9')
    for i in range(5):
        sg.node(f'sample{i}', f'自助采样子集 {i+1}\n有放回抽样\n≈63.2% 原样本')

# ============================================================
# Stage 3: 决策树
# ============================================================
with dot.subgraph(name='cluster_trees') as sg:
    sg.attr(label='决策树训练（随机特征选择）', style='dashed', color='#27AE60', fontsize='11', fontcolor='#27AE60')
    for i in range(5):
        # 每棵树内部结构
        with sg.subgraph(name=f'tree{i}') as tsg:
            tsg.attr('node', shape='ellipse', style='filled', fillcolor='#D5F5E3', color='#27AE60')
            tsg.node(f'root{i}', f'决策树 {i+1}', fontsize='9')
            # 树的分裂节点
            tsg.attr('node', shape='plaintext', fillcolor='white', color='#27AE60', fontsize='8')
            tsg.node(f'l{i}', '特征 A\n≤ 阈值 ?', shape='box', style='filled,rounded', fillcolor='#E8F8F5', color='#1ABC9C')
            tsg.node(f'r{i}', '特征 B\n≤ 阈值 ?', shape='box', style='filled,rounded', fillcolor='#E8F8F5', color='#1ABC9C')
            # 叶子
            tsg.attr('node', shape='box', style='filled', fillcolor='#ABEBC6', color='#27AE60', fontsize='8')
            tsg.node(f'll{i}', '叶节点')
            tsg.node(f'lr{i}', '叶节点')
            tsg.node(f'rl{i}', '叶节点')
            tsg.node(f'rr{i}', '叶节点')
            # 连接
            tsg.edge(f'root{i}', f'l{i}')
            tsg.edge(f'root{i}', f'r{i}')
            tsg.edge(f'l{i}', f'll{i}')
            tsg.edge(f'l{i}', f'lr{i}')
            tsg.edge(f'r{i}', f'rl{i}')
            tsg.edge(f'r{i}', f'rr{i}')

# ============================================================
# Stage 4: 预测值
# ============================================================
with dot.subgraph(name='cluster_pred') as sg:
    sg.attr(label='单棵树预测结果', style='dashed', color='#8E44AD', fontsize='11', fontcolor='#8E44AD')
    sg.attr('node', shape='box', style='filled,rounded', fillcolor='#E8DAEF', color='#8E44AD', fontsize='9')
    for i in range(5):
        sg.node(f'pred{i}', f'预测值 ŷ{i+1}')

# ============================================================
# Final: 集成结果
# ============================================================
dot.node('ensemble', '集成预测结果：Bagging 取均值\n回归：ŷ = (1/T) Σ ŷᵢ    分类：多数投票',
         fillcolor='#D5F5E3', color='#1E8449', fontsize='10', fontcolor='#1E8449')

# ============================================================
# 信息面板
# ============================================================
info_text = '''<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="4" CELLPADDING="6" BGCOLOR="#F8F9FA">
<TR><TD><B>模型参数</B></TD></TR>
<HR/>
<TR><TD ALIGN="LEFT">决策树数量 (T)：500</TD></TR>
<TR><TD ALIGN="LEFT">最大深度：30</TD></TR>
<TR><TD ALIGN="LEFT">特征维度 (m)：14</TD></TR>
<TR><TD ALIGN="LEFT">节点最小样本：5</TD></TR>
<TR><TD ALIGN="LEFT">模型评估 R²：0.619</TD></TR>
<TR><TD ALIGN="LEFT">RMSE：0.536</TD></TR>
</TABLE>>'''
dot.node('info', info_text, shape='plaintext', fontsize='9')

# ============================================================
# 随机特征选择标注
# ============================================================
dot.node('rand_feat', '每个节点随机选择\n√m ≈ 4 个候选特征\n取最优分裂',
         fillcolor='#FADBD8', color='#E74C3C', fontsize='9')

# ============================================================
# 图例说明
# ============================================================
legend_text = '''<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="2" CELLPADDING="4">
<TR><TD><B>算法流程说明：</B></TD></TR>
<HR/>
<TR><TD ALIGN="LEFT">1. Bootstrap 采样：从原始数据有放回抽取 N 个样本，生成 T 个子集</TD></TR>
<TR><TD ALIGN="LEFT">2. 随机特征选择：每个节点从 m 个特征中随机选 √m 个候选，选最优分裂</TD></TR>
<TR><TD ALIGN="LEFT">3. 并行训练：对每个子集独立训练一棵决策树，不剪枝</TD></TR>
<TR><TD ALIGN="LEFT">4. Bagging 集成：所有决策树预测结果取均值（回归）/ 多数投票（分类）</TD></TR>
<TR><TD ALIGN="LEFT">5. 优势：降低过拟合，提高泛化能力，对高维数据鲁棒</TD></TR>
</TABLE>>'''
dot.node('legend', legend_text, shape='plaintext', fontsize='9')

# ============================================================
# 连接关系
# ============================================================

# data → samples
for i in range(5):
    dot.edge('data', f'sample{i}', color='#E67E22', penwidth='1.2')

# samples → trees
for i in range(5):
    dot.edge(f'sample{i}', f'root{i}', color='#27AE60', penwidth='1.2')

# trees → pred
for i in range(5):
    dot.edge(f'root{i}', f'pred{i}', color='#8E44AD', penwidth='1.2')

# pred → ensemble
for i in range(5):
    dot.edge(f'pred{i}', 'ensemble', color='#8E44AD', penwidth='1.5')

# 随机特征标注连接到第一棵树
dot.edge('rand_feat', 'root0', style='dashed', color='#E74C3C', arrowhead='none')

# ============================================================
# 输出
# ============================================================
output_path = 'C:\\Users\\86183\\project\\project\\random_forest_graphviz'
dot.render(output_path, cleanup=True)
print(f"Graphviz 图已保存: {output_path}.png", flush=True)
