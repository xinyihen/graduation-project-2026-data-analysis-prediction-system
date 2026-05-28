from django.contrib import admin
from .models import Dataset


# 注册 Dataset 模型到管理界面
@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    """
    动态生成的数据集管理界面
    """

    # 根据配置文件动态生成列表显示字段和搜索字段
    def __init__(self, model, admin_site):
        from .config import dataset_info

        # 动态设置列表显示的字段
        self.list_display = ["id"] + [field["field"] for field in dataset_info[:5]]

        # 动态设置搜索字段（只搜索字符串类型的字段）
        self.search_fields = [
            field["field"] for field in dataset_info if field["data_type"] == "string"
        ]

        super().__init__(model, admin_site)
