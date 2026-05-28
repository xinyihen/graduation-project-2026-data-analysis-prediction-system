# 算法模板

## 项目介绍

这是一个算法流程模板项目，包含从数据生成、模型训练到界面展示的完整流程。

## 功能特点

- 支持模拟数据生成
- 支持多种机器学习模型训练
- 提供基于Streamlit的交互式UI界面
- 灵活的配置系统
- 支持完整流程自动化执行

## 目录结构

```
├── dataset/                # 数据集相关目录
│   ├── data/               # 存放原始和处理后的数据
│   │   ├── source/         # 存放原始数据
│   │   └── processed/      # 存放处理后的数据文件
│   ├── script/             # 存放数据处理脚本
│   └── analysis.py         # 数据分析工具，提供数据可视化和统计功能
│
├── train/                  # 训练相关目录
│   ├── models/             # 存放训练好的模型文件（.pkl, .h5等）
│   ├── script/             # 存放模型定义和训练脚本
│   └── train.py            # 训练入口脚本，提供命令行参数解析
│
├── visual/                 # 可视化相关目录
│   ├── script/             # 存放可视化脚本
│   └── ui.py               # 用户界面，提供交互式数据探索
│
├── runs/                   # 运行结果和日志目录
│   ├── train/              # 存放训练过程输出和日志
│   ├── eval/               # 存放模型评估结果和图表
│   ├── analysis/           # 存放数据分析结果和可视化图表
│   └── script/             # 存放项目运行脚本
│
├── tools/                  # 工具函数和辅助脚本目录
│   ├── pipeline.py         # 流程工具类，用于执行完整流程
│   └── ...
│
├── config/                 # 配置文件目录
│   └── template_config.json # 配置模板
│
└── run_pipeline.py         # 流程执行工具入口脚本
```

## 配置文件说明

### 数据路径配置

在 `config/template_config.json` 文件中，您可以通过 `csv_path` 参数指定要加载的CSV数据文件路径。该路径支持两种格式：

1. **相对路径**：相对于项目根目录的路径
   ```json
   "csv_path": "./dataset/data/processed/laptop_processed.csv"
   ```

2. **绝对路径**：完整的文件系统路径
   ```json
   "csv_path": "C:/Users/username/data/dataset.csv"  // Windows
   "csv_path": "/home/username/data/dataset.csv"     // Linux/Mac
   ```

### 模型预测UI

模型预测UI支持以下功能：

1. 从配置文件中指定的路径加载数据
2. 上传自定义数据集
3. 自动检测和编码分类特征
4. 处理特征数量不匹配的情况
5. 显示预测结果、置信度和特征重要性

## 快速开始

### 1. 执行完整流程

运行以下命令执行完整的流程（数据生成、模型训练、UI展示）：

```bash
uv run tools/run_pipeline.py
```

### 2. 仅生成数据

```bash
uv run run_pipeline.py --mode data --theme laptop --lines 500 --distribution normal
```

### 3. 仅训练模型

```bash
uv run run_pipeline.py --mode train --model random_forest
```

### 4. 仅启动UI界面

```bash
uv run run_pipeline.py --mode ui --port 8501
```

### 5. 自定义配置文件

```bash
uv run run_pipeline.py --config my_custom_config.json
```

## 参数说明

### 运行模式

- `--mode`: 运行模式
  - `full`: 完整流程（默认）
  - `data`: 仅生成数据
  - `train`: 仅训练模型
  - `ui`: 仅启动UI

### 数据生成参数

- `--theme`: 数据主题，默认为 laptop
- `--lines`: 生成数据行数，默认为 500
- `--distribution`: 数据分布类型，默认为 normal

### 模型训练参数

- `--model`: 模型类型，可选值：random_forest, decision_tree, knn等
- `--label`: 标签列名，默认使用配置文件中的设置

### UI参数

- `--port`: UI界面端口号，默认为 8501

## 配置参数说明

```json
"predict": {
  "model_file": "./train/models/random_forest_model_20250721-175202.joblib",  // 模型文件路径
  "csv_path": "./dataset/data/processed/laptop_processed.csv",                // 数据文件路径
  "label_column": "Price_Value",                                              // 标签列名
  "columns_per_row": 3,                                                       // UI中每行显示的列数
  "show_confidence": true,                                                    // 是否显示预测置信度
  "show_feature_importance": true,                                            // 是否显示特征重要性
  "result_prefix": "预测价格: ",                                               // 预测结果前缀
  "confidence_prefix": "置信度: ",                                             // 置信度前缀
  "theme": "light",                                                           // UI主题
  "layout": "centered"                                                        // 页面布局
}
```

## 随机森林模型训练器

### 简单版本 (RandomForestTrainer)

`train/script/random_forest_simple.py` 提供了一个单一类的随机森林模型训练器，支持分类和回归任务。

#### 特点

- 单一类设计：所有功能集成在一个类中
- 支持分类和回归任务
- 自动保存模型文件、评估指标和训练损失曲线
- 提供特征重要性分析

#### 使用方法

```python
from train.script.random_forest_simple import RandomForestTrainer

# 初始化训练器
trainer = RandomForestTrainer(
    csv_path="dataset/your_data.csv",  # CSV文件路径
    label_column="target",            # 标签列名
    task_type="classification",       # 或 "regression"
    output_dir="train"                # 输出目录
)

# 运行训练流程
results = trainer.run(
    n_estimators=100,                 # 树的数量
    max_depth=10,                     # 树的最大深度
    min_samples_split=2,              # 分裂内部节点所需的最小样本数
    oob_score=True                    # 是否计算袋外分数
)
```

#### 输出文件

训练后将生成以下文件：

- 模型文件：`train/models/random_forest_model_[时间戳].joblib`
- 评估指标：`train/random_forest_model_metrics_[时间戳].csv`
- 损失曲线：`train/random_forest_model_loss_curve_[时间戳].png`（如果有）

### 模块化版本 (RandomForestPipeline)

`train/script/random_forest_trainer.py` 提供了一个完整的随机森林模型训练流水线，支持分类和回归任务。

#### 特点

- 模块化设计：每个步骤都是一个独立的类
- 支持分类和回归任务
- 自动保存模型文件、评估指标和训练损失曲线
- 提供特征重要性分析

#### 使用方法

```python
from train.script.random_forest_trainer import RandomForestPipeline

# 初始化流水线
pipeline = RandomForestPipeline(
    csv_path="dataset/your_data.csv",  # CSV文件路径
    label_column="target",            # 标签列名
    task_type="classification",       # 或 "regression"
    output_dir="train"                # 输出目录
)

# 运行训练流水线
results = pipeline.run(
    n_estimators=100,                 # 树的数量
    max_depth=10,                     # 树的最大深度
    test_size=0.2,                    # 测试集比例
    random_state=42                   # 随机种子
)
```

## 决策树模型训练器

`train/script/decision_tree_trainer.py` 提供了一个完整的决策树模型训练器，支持分类和回归任务。

### 特点

- 单一类设计：所有功能集成在一个类中
- 支持分类和回归任务
- 自动处理分类特征和缺失值
- 使用不同复杂度参数训练多个模型，记录性能变化
- 提供交叉验证评估
- 生成决策树可视化图或文本表示
- 模型文件保存在train/models目录，评估结果和图表保存在runs/eval目录

### 使用方法

```python
from train.script.decision_tree_trainer import DecisionTreeTrainer

# 初始化训练器
trainer = DecisionTreeTrainer(
    csv_path="dataset/your_data.csv",  # CSV文件路径
    label_column="target",            # 标签列名
    task_type="classification",       # 或 "regression"
    output_dir="train",               # 模型保存目录
    eval_dir="runs/eval"              # 评估结果和图表保存目录
)

# 运行训练流程
results = trainer.run(
    max_depth=10,                     # 树的最大深度
    min_samples_split=5,              # 分裂内部节点所需的最小样本数
    min_samples_leaf=2,               # 叶节点所需的最小样本数
    ccp_alpha=0.0                     # 复杂度参数，用于剪枝
)
```

### 输出文件

训练后将生成以下文件：

- 模型文件：`train/models/decision_tree_model_[时间戳].joblib`
- 评估指标：`runs/eval/decision_tree_model_metrics_[时间戳].csv`
- 损失曲线：`runs/eval/decision_tree_model_loss_curve_[时间戳].png`
- 决策树可视化：`runs/eval/decision_tree_model_tree_viz_[时间戳].png`（树较小时）
- 决策树文本表示：`runs/eval/decision_tree_model_tree_text_[时间戳].txt`（树较大时）

### 决策树与随机森林的比较

- **决策树**：单一树模型，易于解释，但容易过拟合。通过剪枝参数控制复杂度。
- **随机森林**：多树集成模型，泛化能力更强，但解释性较弱。通过树的数量和特征随机性提高多样性。

## 自动化流程脚本 tools/run_pipeline.py 说明

`tools/run_pipeline.py` 是本项目的自动化流程主控脚本，用于一键串联数据生成、数据处理、模型训练、评估、报告生成和可视化等各个环节。它通过调用项目中其他模块的类和函数，实现了完整的机器学习/数据分析流水线。

### 主要功能

- **配置管理**：加载和管理项目配置文件。
- **数据生成**：调用数据模拟模块自动生成原始数据。
- **数据处理**：调用数据清洗模块对原始数据进行标准化处理。
- **模型训练**：根据配置自动选择算法，调用相应训练脚本进行模型训练。
- **模型评估**：对训练好的模型进行评估（部分流程可选）。
- **报告生成**：自动生成数据分析和模型评估报告。
- **可视化配置**：更新可视化界面所需的配置，便于后续交互式数据探索。

### 工作流程

1. **数据生成**  
   自动生成原始数据文件，保存在 `dataset/data/source/` 目录下。
2. **数据处理**  
   对原始数据进行清洗、去重、标准化等处理，输出到 `dataset/data/processed/` 目录。
3. **模型训练**  
   读取处理后的数据，自动选择并调用指定算法进行训练，模型文件保存在 `train/models/` 目录。
4. **模型评估**  
   对训练好的模型进行评估，评估结果保存在 `runs/eval/` 目录。
5. **报告生成**  
   自动生成数据分析和模型评估报告，保存在 `runs/analysis/` 目录。
6. **可视化配置**  
   更新可视化界面所需的配置，便于后续通过 `visual/ui.py` 进行交互式数据探索。

> **说明：**  
> 每一步的输出会作为下一步的输入，整个流程自动衔接，用户只需运行一次脚本即可完成全部操作。

### 使用方法

在项目根目录下运行：

```bash
uv run tools/run_pipeline.py --config config/template_config.json
```

常用参数说明：

- `--config`：指定配置文件路径
- `--algorithm`：指定训练算法（优先级高于配置文件）
- `--skip-data-gen`：跳过数据生成
- `--skip-data-process`：跳过数据处理
- `--skip-train`：跳过模型训练
- `--skip-eval`：跳过模型评估
- `--skip-report`：跳过报告生成
- `--skip-ui`：跳过可视化配置
- `--data-file`：指定数据文件路径
- `--model-file`：指定模型文件路径
- `--list-algorithms`：列出可用的算法

### 代码风格与规范

- 所有路径均基于项目根目录，保证跨平台兼容性。
- 日志和输出均支持中文，便于理解和调试。
- 支持 Windows 系统环境。

如需详细了解每个环节的实现细节，请参考对应模块的文档或源码。
