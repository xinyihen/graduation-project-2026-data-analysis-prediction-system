from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend, FilterSet
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import History
from .serializers import HistorySerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


class HistoryFilterSet(FilterSet):
    """历史记录过滤器"""

    class Meta:
        model = History
        fields = {
            "id": ["exact", "in"],
            "input": ["exact", "icontains"],
            "result": ["exact", "icontains"],
            "comment": ["exact", "icontains"],
            "datatime": ["exact", "gt", "gte", "lt", "lte", "year", "month", "day"],
        }


class HistoryViewSet(viewsets.ModelViewSet):
    """
    历史记录API视图集
    提供完整的CRUD操作
    """

    queryset = History.objects.all()
    serializer_class = HistorySerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = HistoryFilterSet
    search_fields = ["input", "result", "comment"]
    ordering_fields = "__all__"
    ordering = ["-datatime"]

    @swagger_auto_schema(
        operation_summary="获取历史记录列表",
        operation_description="返回分页后的历史记录列表数据",
        responses={
            200: openapi.Response(
                description="成功获取历史记录列表",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(type=openapi.TYPE_OBJECT),
                        ),
                    },
                ),
            )
        },
    )
    def list(self, request, *args, **kwargs):
        """获取历史记录列表"""
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(
                {"code": 0, "message": "Success", "data": serializer.data}
            )

        serializer = self.get_serializer(queryset, many=True)
        return Response({"code": 0, "message": "Success", "data": serializer.data})

    @swagger_auto_schema(
        operation_summary="获取单个历史记录",
        operation_description="根据ID获取单个历史记录的详细信息",
        responses={
            200: openapi.Response(
                description="成功获取历史记录详情",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(type=openapi.TYPE_OBJECT),
                    },
                ),
            ),
            404: "未找到指定的历史记录",
        },
    )
    def retrieve(self, request, *args, **kwargs):
        """获取单个历史记录详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({"code": 0, "message": "Success", "data": serializer.data})

    @swagger_auto_schema(
        operation_summary="创建历史记录",
        operation_description="创建一个新的历史记录，支持上传图片和视频文件。请在Swagger UI中切换到 'multipart/form-data' 模式进行文件上传测试。",
        responses={
            201: openapi.Response(
                description="历史记录创建成功",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(type=openapi.TYPE_OBJECT),
                    },
                ),
            ),
            400: "参数校验失败",
        },
    )
    def create(self, request, *args, **kwargs):
        """创建历史记录"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return Response(
                {"code": 0, "message": "创建成功", "data": serializer.data},
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"code": 40001, "message": "参数校验失败", "data": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @swagger_auto_schema(
        operation_summary="更新历史记录",
        operation_description="根据ID更新历史记录的信息，支持上传图片和视频文件。请在Swagger UI中切换到 'multipart/form-data' 模式进行文件上传测试。",
        responses={
            200: openapi.Response(
                description="历史记录更新成功",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(type=openapi.TYPE_OBJECT),
                    },
                ),
            ),
            400: "参数校验失败",
            404: "未找到指定的历史记录",
        },
    )
    def update(self, request, *args, **kwargs):
        """更新历史记录"""
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            self.perform_update(serializer)
            return Response({"code": 0, "message": "更新成功", "data": serializer.data})
        return Response(
            {"code": 40001, "message": "参数校验失败", "data": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @swagger_auto_schema(
        operation_summary="删除历史记录",
        operation_description="根据ID删除一条历史记录",
        responses={
            204: openapi.Response(
                description="历史记录删除成功",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="空数据",
                            nullable=True,
                        ),
                    },
                ),
            ),
            404: "未找到指定的历史记录",
        },
    )
    def destroy(self, request, *args, **kwargs):
        """删除历史记录"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(
            {"code": 0, "message": "删除成功", "data": None},
            status=status.HTTP_204_NO_CONTENT,
        )
