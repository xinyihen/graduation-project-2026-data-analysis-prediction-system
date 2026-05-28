#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Django管理命令：导入数据集
将CSV文件导入到dataset表中，支持字段映射和数据类型转换
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from typing import Dict, List, Optional, Tuple
import os
import csv
import glob


class Command(BaseCommand):
    help = "从CSV文件导入数据到dataset表"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="导入前先清空表数据",
        )
        parser.add_argument(
            "--directory",
            type=str,
            default="static/dataset",
            help="CSV文件所在目录 (默认: static/dataset)",
        )
        parser.add_argument(
            "--skip-if-exists",
            action="store_true",
            help="如果表中已有数据则跳过导入",
        )

    def handle(self, *args, **options):
        """执行导入命令"""
        self.stdout.write(self.style.SUCCESS("开始数据导入..."))

        try:
            # 检查是否需要跳过导入
            if options["skip_if_exists"]:
                from dataset.models import Dataset

                # 检查表是否存在且有数据
                try:
                    data_count = Dataset.objects.count()
                    if data_count > 0:
                        self.stdout.write(
                            self.style.WARNING(
                                f"✓ dataset表已存在数据（{data_count} 条记录），跳过导入"
                            )
                        )
                        return
                    else:
                        self.stdout.write("dataset表为空，继续执行导入...")
                except Exception as e:
                    # 表不存在或查询失败，继续执行导入
                    self.stdout.write(f"dataset表不存在或查询失败，继续执行导入: {e}")

            # 清空表数据（如果指定）
            if options["clear"]:
                self.stdout.write("清空现有数据...")
                result = self.clear_dataset_table()
                if result["success"]:
                    self.stdout.write(self.style.SUCCESS(result["message"]))
                else:
                    self.stdout.write(self.style.ERROR(result["message"]))
                    return

            # 执行导入
            directory = options["directory"]
            self.stdout.write(f"从目录 {directory} 导入数据...")

            with transaction.atomic():
                result = self.import_csv_to_db(directory, "dataset")

            if result["success"]:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"✓ 导入成功！{result['message']}\n"
                        f"  CSV文件: {result.get('csv_file', 'N/A')}\n"
                        f"  导入记录数: {result.get('imported_count', 0)}"
                    )
                )
            else:
                self.stdout.write(self.style.ERROR(f"✗ 导入失败：{result['message']}"))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"✗ 执行导入时出错: {e}"))
            import traceback

            traceback.print_exc()

    def build_field_mappings(
        self,
    ) -> Tuple[Dict[str, str], Dict[str, str], Dict[str, str]]:
        """从 dataset/config.py 构建映射字典。"""
        original_to_field: Dict[str, str] = {}
        field_to_original: Dict[str, str] = {}
        field_to_type: Dict[str, str] = {}

        try:
            from dataset.config import dataset_info
        except Exception:
            dataset_info = None

        if isinstance(dataset_info, list):
            for item in dataset_info:
                original = item.get("original")
                field = item.get("field")
                data_type = item.get("data_type") or "string"
                if original and field:
                    original_to_field[str(original)] = str(field)
                    field_to_original[str(field)] = str(original)
                    field_to_type[str(field)] = str(data_type)

        return original_to_field, field_to_original, field_to_type

    def safe_cast(self, value: Optional[str], data_type: str) -> Optional[object]:
        """基于数据类型做安全转换，失败返回 None。"""
        if value is None:
            return None
        value = value.strip()
        if value == "":
            return None
        dt = (data_type or "string").lower()
        try:
            if dt in ("int", "integer"):
                return int(float(value))
            if dt in ("float",):
                return float(value)
            return value
        except Exception:
            return None

    def find_first_csv(self, directory):
        """在指定目录下查找第一个CSV文件"""
        if not os.path.exists(directory):
            raise FileNotFoundError(f"目录不存在: {directory}")

        # 搜索目录下的所有CSV文件
        csv_pattern = os.path.join(directory, "*.csv")
        csv_files = glob.glob(csv_pattern)

        if not csv_files:
            return None

        # 返回第一个找到的CSV文件
        return csv_files[0]

    def get_model_fields(self):
        """获取Dataset模型的字段信息"""
        from dataset.models import Dataset

        # 获取所有字段，跳过id字段
        fields = []
        for field in Dataset._meta.fields:
            if field.name != "id":
                fields.append(field.name)
        return fields

    def read_csv_data(self, csv_file_path):
        """读取CSV文件数据"""
        if not os.path.exists(csv_file_path):
            raise FileNotFoundError(f"CSV文件不存在: {csv_file_path}")

        try:
            with open(
                csv_file_path, "r", encoding="utf-8-sig", newline=""
            ) as csvfile:  # 使用utf-8-sig处理BOM
                reader = csv.DictReader(csvfile)
                headers = list(reader.fieldnames or [])
                # 清理表头中可能存在的BOM字符
                headers = [h.strip().lstrip("\ufeff") for h in headers]
                rows: List[Dict[str, str]] = []
                for row in reader:
                    # 清理键名中的BOM字符
                    clean_row = {}
                    for k, v in row.items():
                        clean_key = k.strip().lstrip("\ufeff") if k else k
                        clean_row[clean_key] = v if v is not None else ""
                    rows.append(clean_row)
            return {"headers": headers, "rows": rows}
        except Exception as e:
            raise Exception(f"读取CSV文件失败: {e}")

    def import_data_to_table(self, data_rows, table_name):
        """将数据导入到指定的数据表中"""
        if not data_rows:
            self.stdout.write("没有数据需要导入")
            return 0

        try:
            from dataset.models import Dataset

            # 获取模型字段
            fields = self.get_model_fields()

            if not fields:
                raise Exception(f"模型 {table_name} 没有可用的字段")

            successful_imports = 0

            original_to_field, field_to_original, field_to_type = (
                self.build_field_mappings()
            )
            is_dict_shape = bool(data_rows and isinstance(data_rows[0], dict))

            for row_index, row in enumerate(data_rows):
                try:
                    # 构建Django模型实例的数据
                    model_data = {}

                    if is_dict_shape:
                        # 按映射：数据库列 -> 原表头 -> 值
                        for db_field in fields:
                            original_header = field_to_original.get(db_field)
                            raw_value = (
                                row.get(original_header) if original_header else None
                            )
                            processed_value = self.safe_cast(
                                raw_value, field_to_type.get(db_field, "string")
                            )
                            model_data[db_field] = processed_value
                    else:
                        # 回退：按位置
                        for field_index, db_field in enumerate(fields):
                            value = None
                            if field_index < len(row):
                                cell = row[field_index]
                                value = cell.strip() if cell else None
                                if value == "":
                                    value = None
                            model_data[db_field] = value

                    # 创建Django模型实例并保存
                    dataset_instance = Dataset(**model_data)
                    dataset_instance.save()
                    successful_imports += 1

                except Exception as e:
                    self.stdout.write(f"插入第 {row_index + 1} 行数据失败: {e}")
                    continue

            self.stdout.write(f"成功导入 {successful_imports} 条记录到表 {table_name}")
            return successful_imports

        except Exception as e:
            raise Exception(f"数据导入失败: {e}")

    def import_csv_to_db(self, directory, table_name):
        """主方法：将指定目录下的第一个CSV文件导入到数据库表中"""
        try:
            # 1. 查找第一个CSV文件
            self.stdout.write(f"正在搜索目录: {directory}")
            csv_file = self.find_first_csv(directory)

            if not csv_file:
                return {
                    "success": False,
                    "message": f"在目录 {directory} 中未找到CSV文件",
                }

            self.stdout.write(f"找到CSV文件: {csv_file}")

            # 2. 读取CSV数据
            self.stdout.write("正在读取CSV文件...")
            payload = self.read_csv_data(csv_file)
            rows = payload.get("rows", []) if isinstance(payload, dict) else payload
            self.stdout.write(f"读取到 {len(rows)} 行数据")

            # 3. 导入到数据库
            self.stdout.write(f"正在导入数据到表 {table_name}...")
            imported_count = self.import_data_to_table(rows, table_name)

            return {
                "success": True,
                "message": f"成功导入 {imported_count} 条记录",
                "csv_file": csv_file,
                "imported_count": imported_count,
            }

        except Exception as e:
            return {"success": False, "message": f"导入失败: {str(e)}"}

    def clear_dataset_table(self):
        """清空dataset表中的所有数据"""
        try:
            from dataset.models import Dataset

            deleted_count, _ = Dataset.objects.all().delete()

            return {
                "success": True,
                "message": f"成功清空dataset表，删除了 {deleted_count} 条记录",
            }
        except Exception as e:
            return {"success": False, "message": f"清空数据表失败: {str(e)}"}
