# Author: work 452487429@qq.com
# Date: 2025-07-27 15:31:15
# Description: URL configuration for server project.

from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.conf import settings
from django.conf.urls.static import static

# 创建 Swagger 的 schema 视图
schema_view = get_schema_view(
    openapi.Info(
        title="算法接口服务 API",
        default_version="v1",
        description="算法接口服务的API文档",
        terms_of_service="https://www.example.com/policies/terms/",
        contact=openapi.Contact(email="452487429@qq.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/dataset/", include("dataset.api_urls", namespace="dataset_api")),
    path("api/history/", include("history.api_urls", namespace="history_api")),
    path("api/users/", include("users.api_urls", namespace="users_api")),
    path("api/predict/", include("predict.urls")),
    # Swagger 文档URL
    re_path(
        r"^swagger(?P<format>\.json|\.yaml)$",
        schema_view.without_ui(cache_timeout=0),
        name="schema-json",
    ),
    re_path(
        r"^swagger/$",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    re_path(
        r"^redoc/$",
        schema_view.with_ui("redoc", cache_timeout=0),
        name="schema-redoc",
    ),
]

# 添加媒体文件服务（开发环境）
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
