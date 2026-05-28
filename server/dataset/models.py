from django.db import models


class Dataset(models.Model):
    """
    根据 config.py 中的 DATASET_FIELDS
    """

    id = models.AutoField(primary_key=True)

    # 自动创建字段，在 __init__.py 中完成

    class Meta:
        verbose_name = "数据集"
        verbose_name_plural = "数据集"
        db_table = "dataset"

    def __str__(self):
        return f"数据集记录 #{self.id}"
