#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音数据分析 - 模型训练Pipeline
功能：配置驱动的多算法训练，支持聚类、推荐、预测
"""

import os
import sys
import json
import logging
import time

# ============================================================
# 🔧 抖音数据分析 - 训练配置
# 算法: K-Means聚类 + 协同过滤推荐 + 随机森林预测 + LSTM时序预测
# ============================================================

# 📊 数据配置
DATA_FILE = "dataset/data/processed/data.csv"
LABEL_COLUMN = "label"
TASK_TYPE = "regression"

# 🤖 算法配置 - 抖音数据分析所需的4个核心算法
ALGORITHMS = [
    "kmeans_clustering",       # 用户/视频聚类分析
    "collaborative_filtering", # 视频推荐
    "random_forest",           # 热度预测 + 特征重要性
    "lstm",                    # 时序趋势预测
]

# 🎯 详细算法配置
ALGORITHM_CONFIGS = {
    # 1. K-Means聚类 - 用户分群/视频分类
    "kmeans_clustering": {
        "trainer": {
            "csv_path": "dataset/data/processed/user_clustering.csv",
            "label_column": None,  # 聚类无需标签
            "task_type": "clustering",
            "test_size": 0.2,
            "val_size": 0.1,
            "random_state": 42,
            "save_split_data": True,
        },
        "run": {
            "n_clusters": 5,
            "init": "k-means++",
            "n_init": "auto",
            "max_iter": 300,
            "tol": 0.0001,
            "random_state": 42,
        },
    },
    
    # 2. 协同过滤推荐 - 视频/话题推荐
    "collaborative_filtering": {
        "trainer": {
            "csv_path": "dataset/data/processed/recommendation.csv",
            "user_column": "user_id",
            "item_column": "video_id",
            "rating_column": "implicit_rating",
            "task_type": "recommendation",
            "test_size": 0.2,
            "val_size": 0.1,
            "random_state": 42,
            "save_split_data": True,
        },
        "run": {
            "similarity_method": "cosine",
            "n_neighbors": 50,
            "n_factors": 50,
            "user_based": True,
        },
    },
    
    # 3. 随机森林 - 热度预测 + 特征重要性分析
    "random_forest": {
        "trainer": {
            "csv_path": "dataset/data/processed/data.csv",
            "label_column": "label",
            "task_type": "regression",
            "test_size": 0.2,
            "val_size": 0.1,
            "random_state": 42,
            "save_split_data": True,
        },
        "run": {
            "n_estimators": 100,
            "max_depth": 10,
            "min_samples_split": 2,
            "oob_score": True,
        },
    },
    
    # 4. LSTM - 时序趋势预测
    "lstm": {
        "trainer": {
            "csv_path": "dataset/data/processed/timeseries.csv",
            "label_column": "label",
            "task_type": "regression",
            "test_size": 0.2,
            "val_size": 0.1,
            "random_state": 42,
            "save_split_data": True,
            "sequence_length": 7,  # 使用7天数据预测
        },
        "run": {
            "hidden_sizes": 64,
            "num_epochs": 100,
            "learning_rate": 0.001,
        },
    },
}

# ⚙️ 训练配置
AUTO_LOAD_CONFIG = False  # 使用硬编码配置，不依赖JSON文件
SHOW_PROGRESS = True  # 是否显示训练进度
PARALLEL_TRAINING = False  # 是否并行训练（暂未实现）

# ============================================================

# 获取项目根目录
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(script_dir)

# 添加项目路径
sys.path.insert(0, root_dir)

# 设置日志（只在控制台输出）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("model_trainer")


class ModelTrainer:
    """独立模型训练器 - 支持配置驱动的多算法训练"""

    def __init__(self, verbose=True):
        self.root_dir = root_dir
        self.verbose = verbose
        self.config = {
            "algorithms": ALGORITHMS,
            "algorithm_options": ALGORITHM_CONFIGS,
        }

        if self.verbose:
            print(f"✅ 加载配置: {len(ALGORITHMS)} 个算法")

    def show_config_summary(self):
        """显示当前训练配置摘要"""
        algorithms = self.config.get("algorithms", [])
        print("📋 训练配置:")
        print(f"   🤖 算法列表: {', '.join(algorithms)}")

        # 从第一个算法的配置中显示数据信息
        if algorithms and self.config.get("algorithm_options"):
            first_algo = algorithms[0]
            first_config = self.config["algorithm_options"].get(first_algo, {})
            trainer_config = first_config.get("trainer", {})

            data_file = trainer_config.get("csv_path") or trainer_config.get(
                "jsonl_path", "未配置"
            )
            label_column = trainer_config.get("label_column", "未配置")
            task_type = trainer_config.get("task_type", "未配置")

            print(f"   📊 数据文件示例: {data_file}")
            print(f"   🎯 目标列示例: {label_column}")
            print(f"   📋 任务类型示例: {task_type}")
            print(f"   💡 提示: 每个算法可能有不同的配置")

    def train_algorithm(self, algorithm, config_override=None):
        """训练单个算法"""
        try:
            if self.verbose:
                print(f"🔧 开始训练: {algorithm}")

            # 获取该算法的具体配置
            algorithm_options = self.config.get("algorithm_options", {})
            algo_config = algorithm_options.get(algorithm, {})
            trainer_config = algo_config.get("trainer", {})
            run_config = algo_config.get("run", {})

            # 处理配置中的选项格式，提取value值
            def extract_values(config):
                processed = {}
                for key, value in config.items():
                    if isinstance(value, dict) and "value" in value:
                        processed[key] = value["value"]
                    else:
                        processed[key] = value
                return processed

            trainer_config = extract_values(trainer_config)
            run_config = extract_values(run_config)

            # 智能处理数据文件参数 - 如果配置缺失，使用默认值
            if "csv_path" not in trainer_config and "jsonl_path" not in trainer_config:
                # 根据算法类型决定使用哪种数据文件参数
                if algorithm.startswith("nlp_"):
                    trainer_config["jsonl_path"] = "dataset/data/processed/data.jsonl"
                else:
                    trainer_config["csv_path"] = "dataset/data/processed/data.csv"

            # 应用配置覆盖
            if config_override:
                trainer_config.update(config_override.get("trainer", {}))
                run_config.update(config_override.get("run", {}))

            # 🔥 动态导入训练器模块
            try:
                module = __import__(f"train.script.{algorithm}", fromlist=[algorithm])

                # 实例化Trainer类并调用run方法
                trainer = module.Trainer(**trainer_config)
                success = trainer.run(**run_config)

            except ImportError:
                # 如果模块不存在，尝试从模板生成
                if self.verbose:
                    print(f"  📝 模块不存在，从模板生成: {algorithm}")
                success = self._generate_and_run_training_script(
                    algorithm, trainer_config, run_config
                )

            if success:
                if self.verbose:
                    print(f"  ✅ {algorithm} 训练完成")
                logger.info(f"{algorithm} 训练成功")
                return True
            else:
                if self.verbose:
                    print(f"  ❌ {algorithm} 训练失败")
                logger.error(f"{algorithm} 训练失败")
                return False

        except Exception as e:
            if self.verbose:
                print(f"  ❌ {algorithm} 训练出错: {e}")
            logger.error(f"{algorithm} 训练异常: {e}")
            return False

    def train_all(self, algorithms=None):
        """训练所有选中的算法"""
        if self.verbose:
            print("🚀 开始模型训练")
            print("=" * 50)

        # 显示配置摘要
        self.show_config_summary()
        print()

        # 确定要训练的算法
        target_algorithms = algorithms or self.config.get("algorithms", [])

        if not target_algorithms:
            if self.verbose:
                print("⚠️ 未配置训练算法，无法执行训练")
            return {"success": 0, "failed": 0, "total": 0}

        logger.info("开始批量模型训练")

        success_count = 0
        failed_count = 0
        start_time = time.time()

        for i, algorithm in enumerate(target_algorithms):
            if self.verbose and SHOW_PROGRESS:
                print(f"[{i + 1}/{len(target_algorithms)}] 训练算法: {algorithm}")

            success = self.train_algorithm(algorithm)
            if success:
                success_count += 1
            else:
                failed_count += 1

        # 计算耗时
        total_time = time.time() - start_time

        # 输出结果摘要
        results = {
            "success": success_count,
            "failed": failed_count,
            "total": len(target_algorithms),
            "time": total_time,
        }

        if self.verbose:
            print("=" * 50)
            print(f"🎯 训练完成摘要:")
            print(f"   ✅ 成功: {success_count}/{len(target_algorithms)} 个算法")
            print(f"   ❌ 失败: {failed_count}/{len(target_algorithms)} 个算法")
            print(f"   ⏱️ 耗时: {total_time:.2f} 秒")

            if success_count > 0:
                print(f"\n💡 提示:")
                print(f"   📁 模型文件: train/models/")
                print(f"   📊 评估结果: runs/eval/")

        logger.info(
            f"批量训练完成: 成功{success_count}, 失败{failed_count}, 耗时{total_time:.2f}秒"
        )
        return results

    def _generate_and_run_training_script(self, algorithm, trainer_config, run_config):
        """动态生成并运行训练脚本"""
        try:
            # 首先尝试从模板生成脚本
            template_path = os.path.join(
                self.root_dir, "template", "train", "script", f"{algorithm}.py"
            )
            output_path = os.path.join(
                self.root_dir, "train", "script", f"{algorithm}.py"
            )

            if not os.path.exists(template_path):
                if self.verbose:
                    print(f"  ⚠️ 模板文件不存在: {template_path}")
                return False

            # 读取模板内容
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()

            # 生成包含硬编码配置的脚本
            script_content = self._inject_config_into_script(
                template_content, trainer_config, run_config
            )

            # 写入到训练脚本目录
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(script_content)

            if self.verbose:
                print(f"  📝 生成训练脚本: {output_path}")

            # 动态导入并执行
            import importlib.util

            spec = importlib.util.spec_from_file_location(
                f"train_script_{algorithm}", output_path
            )
            module = importlib.util.module_from_spec(spec)

            # 执行训练
            spec.loader.exec_module(module)

            # 实例化Trainer并运行
            trainer = module.Trainer(**trainer_config)
            result = trainer.run(**run_config)

            return result

        except Exception as e:
            if self.verbose:
                print(f"  ❌ 动态生成脚本失败: {e}")
            logger.error(f"动态生成脚本失败: {e}")
            return False

    def _inject_config_into_script(self, template_content, trainer_config, run_config):
        """将配置注入到模板脚本中"""
        from datetime import datetime

        # 生成配置代码
        config_lines = []
        config_lines.append(
            "# ============================================================"
        )
        config_lines.append("# 🔧 自动生成的配置 - 请勿手动修改")
        config_lines.append(
            f"# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )
        config_lines.append(
            "# ============================================================"
        )
        config_lines.append("")

        # 训练器配置
        if trainer_config:
            config_lines.append("# 📊 训练器配置")
            for key, value in trainer_config.items():
                if isinstance(value, str):
                    config_lines.append(f'{key.upper()} = "{value}"')
                else:
                    config_lines.append(f"{key.upper()} = {value}")
            config_lines.append("")

        # 运行配置
        if run_config:
            config_lines.append("# 🚀 运行配置")
            for key, value in run_config.items():
                if isinstance(value, str):
                    config_lines.append(f'{key.upper()} = "{value}"')
                else:
                    config_lines.append(f"{key.upper()} = {value}")
            config_lines.append("")

        config_lines.append(
            "# ============================================================"
        )
        config_lines.append("")

        config_code = "\n".join(config_lines)

        # 在导入语句后插入配置
        lines = template_content.split("\n")

        # 找到导入语句结束的位置
        insert_position = 0
        for i, line in enumerate(lines):
            if line.strip().startswith("import ") or line.strip().startswith("from "):
                insert_position = i + 1
            elif line.strip() == "" and insert_position > 0:
                insert_position = i + 1
                break

        # 插入配置代码
        lines.insert(insert_position, config_code)

        return "\n".join(lines)

    def list_available_algorithms(self):
        """列出所有可用的训练算法"""
        # 优先从模板目录查找
        template_dir = os.path.join(self.root_dir, "template", "train", "script")
        algorithms = []

        if os.path.exists(template_dir):
            for file in os.listdir(template_dir):
                if (
                    file.endswith(".py")
                    and file != "__init__.py"
                    and not file.startswith(".")
                ):
                    algorithm_name = file[:-3]  # 去掉.py后缀
                    algorithms.append(algorithm_name)

        # 同时检查已生成的脚本
        train_script_dir = os.path.join(self.root_dir, "train", "script")
        if os.path.exists(train_script_dir):
            for file in os.listdir(train_script_dir):
                if (
                    file.endswith(".py")
                    and file != "__init__.py"
                    and not file.startswith(".")
                ):
                    algorithm_name = file[:-3]  # 去掉.py后缀
                    if algorithm_name not in algorithms:
                        algorithms.append(algorithm_name)

        algorithms.sort()
        return algorithms

    def show_status(self):
        """显示训练状态"""
        print("=" * 60)
        print("🎯 模型训练状态")
        print("=" * 60)

        # 显示可用算法
        available = self.list_available_algorithms()
        print(f"📚 可用算法 ({len(available)} 个):")
        for algo in available:
            print(f"   - {algo}")

        # 显示配置中选中的算法
        selected = self.config.get("algorithms", [])
        print(f"\n⚙️ 配置中选中 ({len(selected)} 个):")
        for algo in selected:
            status = "✅" if algo in available else "❌"
            print(f"   {status} {algo}")

        # 显示已训练的模型
        models_dir = os.path.join(self.root_dir, "train", "models")
        trained = []
        if os.path.exists(models_dir):
            for file in os.listdir(models_dir):
                if file.endswith((".joblib", ".pkl", ".pth")):
                    model_name = file.split(".")[0]
                    trained.append(model_name)

        trained.sort()
        print(f"\n🤖 已训练模型 ({len(trained)} 个):")
        for model in trained:
            print(f"   - {model}")

        print("=" * 60)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="独立模型训练器")
    parser.add_argument("--config", "-c", help="指定配置文件路径")
    parser.add_argument("--algorithms", "-a", nargs="+", help="指定要训练的算法")
    parser.add_argument("--status", action="store_true", help="显示训练状态")
    parser.add_argument("--list", action="store_true", help="列出可用算法")
    parser.add_argument("--quiet", "-q", action="store_true", help="静默模式")

    args = parser.parse_args()

    # 创建训练器
    trainer = ModelTrainer(verbose=not args.quiet)

    # 配置文件参数已不需要（使用硬编码配置）

    if args.status:
        # 显示状态
        trainer.show_status()
    elif args.list:
        # 列出算法
        algorithms = trainer.list_available_algorithms()
        print(f"可用训练算法 ({len(algorithms)} 个):")
        for algo in algorithms:
            print(f"  - {algo}")
    else:
        # 执行训练
        results = trainer.train_all(args.algorithms)

        if not args.quiet:
            if results["success"] > 0:
                print("\n✅ 训练执行成功")
            else:
                print("\n❌ 训练执行失败")


if __name__ == "__main__":
    main()
