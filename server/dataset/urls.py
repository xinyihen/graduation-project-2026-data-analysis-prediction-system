from django.urls import path
from . import views

app_name = "dataset"

# 传统 Django 视图的 URL 配置
# 目前 dataset 模块没有传统视图，所以暂时为空
urlpatterns = [
    # 如果将来需要添加传统视图，可以在这里添加
    # path("", views.dataset_list, name="list"),
    # path("<int:dataset_id>/", views.dataset_detail, name="detail"),
]
