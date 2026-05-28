from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DatasetViewSet, DatasetFieldsView, MapView, ChartView

app_name = "dataset_api"

# 创建路由器并注册视图
router = DefaultRouter()
router.register(r"dataset", DatasetViewSet, basename="dataset")

# API URL 配置
urlpatterns = [
    path("", include(router.urls)),
    path("fields/", DatasetFieldsView.as_view(), name="dataset-fields"),
    path("map/", MapView.as_view(), name="dataset-map"),
    path("chart/", ChartView.as_view(), name="dataset-chart"),
]
