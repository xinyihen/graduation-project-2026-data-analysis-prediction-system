from django.apps import AppConfig
from django.db import models


class DatasetConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "dataset"

    def ready(self):
        """在应用初始化时动态创建数据库字段"""
        # 导入 Dataset 模型和字段配置
        try:
            from .models import Dataset
            from .config import dataset_info

            # 根据配置文件动态添加字段
            for field_config in dataset_info:
                field_name = field_config["field"]
                field_type = field_config["data_type"]

                # 判断字段类型并创建相应的字段
                if field_type == "string":
                    field = models.CharField(
                        verbose_name=field_config["display_name"],
                        max_length=255,
                        null=True,
                        blank=True,
                    )
                elif field_type == "float":
                    field = models.FloatField(
                        verbose_name=field_config["display_name"],
                        null=True,
                        blank=True,
                    )
                elif field_type == "integer" or field_type == "int":
                    field = models.IntegerField(
                        verbose_name=field_config["display_name"],
                        null=True,
                        blank=True,
                    )
                elif field_type == "boolean" or field_type == "bool":
                    field = models.BooleanField(
                        verbose_name=field_config["display_name"],
                        null=True,
                        blank=True,
                    )
                elif field_type == "date":
                    field = models.DateField(
                        verbose_name=field_config["display_name"],
                        null=True,
                        blank=True,
                    )
                elif field_type == "datetime":
                    field = models.DateTimeField(
                        verbose_name=field_config["display_name"],
                        null=True,
                        blank=True,
                    )
                elif field_type == "image":
                    field = models.ImageField(
                        upload_to="dataset/images/",
                        verbose_name=field_config["display_name"],
                        blank=True,
                        null=True,
                        help_text=f"上传的{field_config['display_name']}文件",
                    )
                else:
                    field = models.TextField(
                        verbose_name=field_config["display_name"],
                        null=True,
                        blank=True,
                    )

                # 将字段添加到模型中
                field.contribute_to_class(Dataset, field_name)
        except (ImportError, RuntimeError):
            # 避免在导入时出现循环导入问题
            pass
