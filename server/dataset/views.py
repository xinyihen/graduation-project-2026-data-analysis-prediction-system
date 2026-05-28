from django.db import models
from rest_framework import viewsets, views, status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Dataset
from .serializers import (
    DatasetSerializer,
    DatasetFieldsSerializer,
    MapRequestSerializer,
    ChartRequestSerializer,
)
from .config import dataset_info
from .bigdata import (
    bigdata_use,
    hive_get_grouped_data,
    hive_get_aggregated_data,
    hive_get_distinct_values,
    hive_get_field_values_list,
)


# 统一配置：图表数据采样最大条数
CHART_DATA_MAX_COUNT = 50


# ============ 数据访问层：根据 bigdata_use 切换数据源 ============


def get_aggregated_map_data(name_field, value_field):
    """
    获取地图聚合数据

    Args:
        name_field: 名称字段
        value_field: 值字段

    Returns:
        聚合数据列表 [{"name": ..., "value": ...}, ...]
    """
    if bigdata_use:
        # 从 Hive 获取聚合数据
        results = hive_get_aggregated_data(name_field, value_field, "SUM")
        map_data = []
        for item in results:
            if item.get(name_field) and item.get("total_value") is not None:
                map_data.append(
                    {"name": item[name_field], "value": float(item["total_value"])}
                )
        return map_data
    else:
        # 从 Django ORM 获取聚合数据
        query_result = (
            Dataset.objects.values(name_field)
            .annotate(total_value=models.Sum(value_field))
            .order_by(name_field)
        )
        map_data = []
        for item in query_result:
            if item[name_field] and item["total_value"] is not None:
                map_data.append(
                    {"name": item[name_field], "value": float(item["total_value"])}
                )
        return map_data


def get_chart_data_by_fields(
    name_field, value_field, group_field=None, group_value=None
):
    """
    获取图表数据

    Args:
        name_field: 名称字段
        value_field: 值字段
        group_field: 分组字段（可选）
        group_value: 分组值（可选）

    Returns:
        数据列表 [{"x_value": ..., "y_value": ...}, ...]
    """
    if bigdata_use:
        # 从 Hive 获取数据
        results = hive_get_grouped_data(
            name_field, value_field, group_field, group_value, name_field
        )
        data_list = []
        for item in results:
            if item.get(name_field) and item.get(value_field) is not None:
                data_list.append(
                    {
                        "x_value": str(item[name_field]),
                        "y_value": float(item[value_field]),
                    }
                )
        return data_list
    else:
        # 从 Django ORM 获取数据
        if group_field and group_value is not None:
            queryset = Dataset.objects.filter(**{group_field: group_value})
        else:
            queryset = Dataset.objects.all()

        all_data = queryset.values(name_field, value_field).order_by(name_field)
        data_list = []
        for item in all_data:
            if item[name_field] and item[value_field] is not None:
                data_list.append(
                    {
                        "x_value": str(item[name_field]),
                        "y_value": float(item[value_field]),
                    }
                )
        return data_list


def get_distinct_group_values(group_field):
    """
    获取分组字段的唯一值

    Args:
        group_field: 分组字段

    Returns:
        唯一值列表
    """
    if bigdata_use:
        return hive_get_distinct_values(group_field)
    else:
        return list(Dataset.objects.values_list(group_field, flat=True).distinct())


def get_table_data(query_fields, group_field=None, group_value=None):
    """
    获取表格数据

    Args:
        query_fields: 查询字段列表
        group_field: 分组字段（可选）
        group_value: 分组值（可选）

    Returns:
        表格行数据列表
    """
    if bigdata_use:
        # 从 Hive 获取数据
        from .bigdata import get_hive_table, execute_hive_query

        table = get_hive_table()
        field_str = ", ".join(query_fields)
        sql = f"SELECT {field_str} FROM {table}"
        if group_field and group_value is not None:
            sql += f" WHERE {group_field} = '{group_value}'"
        results = execute_hive_query(sql)
        table_rows = []
        for row in results:
            table_row = [str(row.get(field, "")) for field in query_fields]
            table_rows.append(table_row)
        return table_rows
    else:
        # 从 Django ORM 获取数据
        if group_field and group_value is not None:
            queryset = Dataset.objects.filter(**{group_field: group_value})
        else:
            queryset = Dataset.objects.all()

        table_data = queryset.values(*query_fields)
        table_rows = []
        for row in table_data:
            table_row = [str(row.get(field, "")) for field in query_fields]
            table_rows.append(table_row)
        return table_rows


def get_word_data(field_names, group_field=None, group_value=None):
    """
    获取词云数据

    Args:
        field_names: 字段名列表
        group_field: 分组字段（可选）
        group_value: 分组值（可选）

    Returns:
        词云数据列表
    """
    all_word_data = []
    if bigdata_use:
        # 从 Hive 获取数据
        for field_name in field_names:
            word_list = hive_get_field_values_list(field_name, group_field, group_value)
            for word in word_list:
                if word:
                    all_word_data.append(str(word))
    else:
        # 从 Django ORM 获取数据
        if group_field and group_value is not None:
            queryset = Dataset.objects.filter(**{group_field: group_value})
        else:
            queryset = Dataset.objects.all()

        for field_name in field_names:
            word_data = queryset.values_list(field_name, flat=True)
            for word in word_data:
                if word:
                    all_word_data.append(str(word))

    return all_word_data


def sample_data_by_arithmetic_sequence(data_list, max_count=CHART_DATA_MAX_COUNT):
    """
    按等差数列均匀采样数据

    Args:
        data_list: 原始数据列表
        max_count: 最大返回条数，默认50

    Returns:
        采样后的数据列表
    """
    if len(data_list) <= max_count:
        return data_list

    # 计算等差数列的步长
    step = len(data_list) / max_count
    sampled_data = []

    for i in range(max_count):
        index = int(i * step)
        if index < len(data_list):
            sampled_data.append(data_list[index])

    return sampled_data


# Create your views here.


class DatasetViewSet(viewsets.ModelViewSet):
    """
    数据集的 API 视图集
    提供标准的 CRUD 操作
    """

    queryset = Dataset.objects.all()
    serializer_class = DatasetSerializer


class DatasetFieldsView(views.APIView):
    """
    返回数据集字段信息的 API 视图
    """

    def get(self, request):
        """返回数据集的字段信息"""
        serializer = DatasetFieldsSerializer(instance=dataset_info, many=True)
        return Response(serializer.data)


class MapView(views.APIView):
    """
    地图数据 API 视图
    根据name_original和value_original参数返回地图格式数据
    """

    @swagger_auto_schema(
        operation_description="获取地图数据接口",
        operation_summary="根据指定字段生成地图可视化数据",
        request_body=MapRequestSerializer,
        responses={
            200: openapi.Response(
                description="成功返回地图数据",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="响应消息"
                        ),
                        "data": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "series": openapi.Schema(
                                    type=openapi.TYPE_ARRAY,
                                    items=openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "data": openapi.Schema(
                                                type=openapi.TYPE_ARRAY,
                                                items=openapi.Schema(
                                                    type=openapi.TYPE_OBJECT,
                                                    properties={
                                                        "name": openapi.Schema(
                                                            type=openapi.TYPE_STRING,
                                                            description="地区名称",
                                                        ),
                                                        "value": openapi.Schema(
                                                            type=openapi.TYPE_NUMBER,
                                                            description="数值",
                                                        ),
                                                    },
                                                ),
                                            ),
                                        },
                                    ),
                                )
                            },
                        ),
                    },
                ),
            ),
            400: openapi.Response(
                description="请求参数错误",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="错误状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误消息"
                        ),
                        "error": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误详情"
                        ),
                        "details": openapi.Schema(
                            type=openapi.TYPE_OBJECT, description="详细错误信息"
                        ),
                    },
                ),
            ),
            500: openapi.Response(
                description="服务器内部错误",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="错误状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误消息"
                        ),
                        "error": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误详情"
                        ),
                    },
                ),
            ),
        },
        tags=["图表数据API"],
    )
    def post(self, request):
        """处理地图数据请求"""
        try:
            # 使用序列化器验证请求数据
            serializer = MapRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {
                        "code": 400,
                        "message": "请求参数错误",
                        "error": "参数验证失败",
                        "details": serializer.errors,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            validated_data = serializer.validated_data
            name_original = validated_data["name_original"]
            value_original = validated_data["value_original"]

            # 从dataset_info中查找对应的字段名
            name_field = None
            value_field = None

            for field_info in dataset_info:
                if field_info["original"] == name_original:
                    name_field = field_info["field"]
                if field_info["original"] == value_original:
                    value_field = field_info["field"]

            # 使用数据访问层获取聚合数据（自动根据 bigdata_use 切换数据源）
            map_data = get_aggregated_map_data(name_field, value_field)

            # 组装最终的响应数据
            response_data = {
                "code": 200,
                "message": "获取地图数据成功",
                "data": {"series": [{"data": map_data}]},
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"code": 500, "message": "服务器内部错误", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ChartView(views.APIView):
    """
    图表数据 API 视图
    根据指定参数返回图表配置数据
    """

    @swagger_auto_schema(
        operation_description="获取图表数据接口",
        operation_summary="根据指定字段生成图表可视化配置",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=[
                "chart_type",
                "group_original",
                "name_original",
                "value_original",
            ],
            properties={
                "chart_type": openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "value": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="图表类型值（如：line, bar, pie, scatter, radar, table, word）",
                            enum=[
                                "line",
                                "bar",
                                "pie",
                                "scatter",
                                "radar",
                                "table",
                                "word",
                            ],
                        )
                    },
                ),
                "group_original": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="分组字段名称（如：区域），空字符串表示不分组",
                ),
                "name_original": openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(type=openapi.TYPE_STRING),
                    description='X轴字段名称或字段列表。对于table图表使用数组格式如：["开盘价", "收盘价"]；对于其他图表使用单元素数组如：["日期"]',
                ),
                "value_original": openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Y轴数值字段名称（如：开盘价），table图表可为空，word图表必须指定",
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="成功返回图表数据",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="响应消息"
                        ),
                        "data": openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            description="图表数据。当group_original为空字符串时返回option对象，否则返回对象（每个分组值作为key）。支持line/bar/pie/scatter/radar等图表类型",
                            additional_properties=openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "xAxis": openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "name": openapi.Schema(
                                                type=openapi.TYPE_STRING,
                                                description="X轴名称",
                                            ),
                                            "data": openapi.Schema(
                                                type=openapi.TYPE_ARRAY,
                                                items=openapi.Schema(
                                                    type=openapi.TYPE_STRING
                                                ),
                                                description="X轴数据",
                                            ),
                                        },
                                    ),
                                    "yAxis": openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "name": openapi.Schema(
                                                type=openapi.TYPE_STRING,
                                                description="Y轴名称",
                                            )
                                        },
                                    ),
                                    "series": openapi.Schema(
                                        type=openapi.TYPE_ARRAY,
                                        items=openapi.Schema(
                                            type=openapi.TYPE_OBJECT,
                                            properties={
                                                "type": openapi.Schema(
                                                    type=openapi.TYPE_STRING,
                                                    description="系列类型",
                                                ),
                                                "data": openapi.Schema(
                                                    type=openapi.TYPE_ARRAY,
                                                    items=openapi.Schema(
                                                        type=openapi.TYPE_NUMBER
                                                    ),
                                                    description="系列数据，根据图表类型不同格式：line/bar为数值数组，pie为name-value对象数组，scatter为二维数组，radar为value数组",
                                                ),
                                            },
                                        ),
                                    ),
                                    "radar": openapi.Schema(
                                        type=openapi.TYPE_OBJECT,
                                        properties={
                                            "indicator": openapi.Schema(
                                                type=openapi.TYPE_ARRAY,
                                                items=openapi.Schema(
                                                    type=openapi.TYPE_OBJECT,
                                                    properties={
                                                        "name": openapi.Schema(
                                                            type=openapi.TYPE_STRING
                                                        ),
                                                        "max": openapi.Schema(
                                                            type=openapi.TYPE_NUMBER
                                                        ),
                                                    },
                                                ),
                                                description="radar图表指示器配置",
                                            )
                                        },
                                        description="radar图表专用配置",
                                    ),
                                },
                            ),
                        ),
                    },
                ),
            ),
            400: openapi.Response(
                description="请求参数错误",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="错误状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误消息"
                        ),
                        "error": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误详情"
                        ),
                        "details": openapi.Schema(
                            type=openapi.TYPE_OBJECT, description="详细错误信息"
                        ),
                    },
                ),
            ),
            500: openapi.Response(
                description="服务器内部错误",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="错误状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误消息"
                        ),
                        "error": openapi.Schema(
                            type=openapi.TYPE_STRING, description="错误详情"
                        ),
                    },
                ),
            ),
        },
        tags=["图表数据API"],
    )
    def post(self, request):
        """处理图表数据请求"""
        try:
            # 使用序列化器验证请求数据
            serializer = ChartRequestSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {
                        "code": 400,
                        "message": "请求参数错误",
                        "error": "参数验证失败",
                        "details": serializer.errors,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            validated_data = serializer.validated_data
            chart_type = validated_data["chart_type"]["value"]
            group_original = validated_data["group_original"]
            name_original = validated_data["name_original"]
            value_original = validated_data["value_original"]

            # 从dataset_info中查找对应的字段名
            group_field = None
            name_field = None
            value_field = None

            for field_info in dataset_info:
                if field_info["original"] == group_original:
                    group_field = field_info["field"]
                # 处理name_original可能是数组的情况
                if isinstance(name_original, list):
                    # 对于数组，只处理第一个元素来获取name_field（用于非table图表）
                    if (
                        len(name_original) > 0
                        and field_info["original"] == name_original[0]
                    ):
                        name_field = field_info["field"]
                else:
                    if field_info["original"] == name_original:
                        name_field = field_info["field"]
                if field_info["original"] == value_original:
                    value_field = field_info["field"]

            # 查询数据库
            if group_original == "":
                # 如果group_original为空，不进行分组，直接查询所有数据返回第一个元素
                if chart_type in ["line", "bar", "pie", "scatter", "radar"]:
                    # 这些图表类型需要name_field和value_field
                    if name_field and value_field:
                        # 使用数据访问层获取数据（自动根据 bigdata_use 切换数据源）
                        data_list = get_chart_data_by_fields(name_field, value_field)

                        # 应用采样限制50条数据
                        sampled_data = sample_data_by_arithmetic_sequence(data_list)

                        # 提取X轴数据和Y轴数据
                        x_axis_data = [item["x_value"] for item in sampled_data]
                        y_axis_data = [item["y_value"] for item in sampled_data]
                    else:
                        return Response(
                            {
                                "code": 400,
                                "message": "缺少必要的字段映射",
                                "error": "name_field或value_field为空",
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                # 处理name_original参数（统一支持数组格式）
                if isinstance(name_original, list):
                    name_original_parsed = name_original
                else:
                    # 兼容字符串格式，转换为单元素数组
                    name_original_parsed = [name_original]

                # 根据图表类型组装不同的option格式
                if chart_type in ["line", "bar"]:
                    # line和bar图表使用xAxis/yAxis格式
                    chart_data = {
                        "xAxis": {
                            "name": name_original_parsed[0]
                            if name_original_parsed
                            else "",
                            "data": x_axis_data,
                        },
                        "yAxis": {"name": value_original},
                        "series": [{"type": chart_type, "data": y_axis_data}],
                    }
                elif chart_type == "pie":
                    # pie图表使用series格式，data为name-value对
                    pie_data = []
                    for i, (name, value) in enumerate(zip(x_axis_data, y_axis_data)):
                        pie_data.append({"name": str(name), "value": value})

                    chart_data = {"series": [{"type": "pie", "data": pie_data}]}
                elif chart_type == "scatter":
                    # scatter图表使用xAxis/yAxis格式，series.data为二维数组
                    scatter_data = []
                    for i, (name, value) in enumerate(zip(x_axis_data, y_axis_data)):
                        scatter_data.append([i, value])  # 使用索引作为x轴位置

                    chart_data = {
                        "xAxis": {
                            "name": name_original_parsed[0]
                            if name_original_parsed
                            else ""
                        },
                        "yAxis": {"name": value_original},
                        "series": [{"type": "scatter", "data": scatter_data}],
                    }
                elif chart_type == "radar":
                    # radar图表使用radar.indicator和series格式
                    indicator_data = []
                    for name in x_axis_data:
                        indicator_data.append(
                            {"name": str(name), "max": 100}
                        )  # 默认max为100

                    radar_data = [{"value": y_axis_data, "name": value_original}]

                    chart_data = {
                        "radar": {"indicator": indicator_data},
                        "series": [{"type": "radar", "data": radar_data}],
                    }
                elif chart_type == "table":
                    # table图表：name_original为字段列表，value_original不使用
                    # 查询所有指定字段的数据
                    if isinstance(name_original_parsed, list):
                        # 构建查询字段
                        query_fields = []
                        for field_name in name_original_parsed:
                            # 通过name_original获取对应的field
                            field_info = next(
                                (
                                    item
                                    for item in dataset_info
                                    if item["original"] == field_name
                                ),
                                None,
                            )
                            if field_info:
                                query_fields.append(field_info["field"])

                        if query_fields:
                            # 使用数据访问层获取数据（自动根据 bigdata_use 切换数据源）
                            table_rows = get_table_data(query_fields)

                            # 应用采样限制数据
                            sampled_rows = sample_data_by_arithmetic_sequence(
                                table_rows
                            )

                            chart_data = {
                                "columns": name_original_parsed,  # 列名
                                "data": sampled_rows,  # 表格数据
                            }
                        else:
                            chart_data = {"columns": [], "data": []}
                    else:
                        chart_data = {"columns": [], "data": []}
                elif chart_type == "word":
                    # word图表：使用name_original数组中的字段值，value_original不使用
                    if (
                        isinstance(name_original_parsed, list)
                        and len(name_original_parsed) > 0
                    ):
                        # 获取所有指定字段的值
                        field_names = []

                        for field_name in name_original_parsed:
                            # 通过name_original获取对应的field
                            field_info = next(
                                (
                                    item
                                    for item in dataset_info
                                    if item["original"] == field_name
                                ),
                                None,
                            )
                            if field_info:
                                field_names.append(field_info["field"])

                        if field_names:
                            # 使用数据访问层获取数据（自动根据 bigdata_use 切换数据源）
                            all_word_data = get_word_data(field_names)

                            # 直接返回拉平的列表，去重后返回
                            unique_word_data = list(set(all_word_data))  # 去重
                            # 应用采样限制数据
                            sampled_word_data = sample_data_by_arithmetic_sequence(
                                unique_word_data
                            )
                            chart_data = {
                                "name": ", ".join(name_original_parsed),
                                "data": sampled_word_data,
                            }
                        else:
                            chart_data = {
                                "name": ", ".join(name_original_parsed),
                                "data": [],
                            }
                    else:
                        chart_data = {"name": "word", "data": []}
                else:
                    # 默认使用line格式
                    chart_data = {
                        "xAxis": {
                            "name": name_original_parsed[0]
                            if name_original_parsed
                            else "",
                            "data": x_axis_data,
                        },
                        "yAxis": {"name": value_original},
                        "series": [{"type": chart_type, "data": y_axis_data}],
                    }
            else:
                # 按group_field分组处理
                # 使用数据访问层获取分组值（自动根据 bigdata_use 切换数据源）
                groups = get_distinct_group_values(group_field)
                chart_data = {}

                for group_value in groups:
                    if group_value:  # 确保分组值不为空
                        # 根据图表类型获取数据
                        if chart_type in ["line", "bar", "pie", "scatter", "radar"]:
                            # 这些图表类型需要name_field和value_field
                            if name_field and value_field:
                                # 使用数据访问层获取数据（自动根据 bigdata_use 切换数据源）
                                data_list = get_chart_data_by_fields(
                                    name_field, value_field, group_field, group_value
                                )

                                # 应用采样限制数据
                                sampled_data = sample_data_by_arithmetic_sequence(
                                    data_list
                                )

                                # 提取X轴数据和Y轴数据
                                x_axis_data = [item["x_value"] for item in sampled_data]
                                y_axis_data = [item["y_value"] for item in sampled_data]
                            else:
                                continue  # 跳过缺少字段的分组

                        # 处理name_original参数（统一支持数组格式）
                        if isinstance(name_original, list):
                            name_original_parsed = name_original
                        else:
                            # 兼容字符串格式，转换为单元素数组
                            name_original_parsed = [name_original]

                        # 根据图表类型为当前分组组装不同的option格式
                        if chart_type in ["line", "bar"]:
                            # line和bar图表使用xAxis/yAxis格式
                            group_option = {
                                "xAxis": {
                                    "name": name_original_parsed[0]
                                    if name_original_parsed
                                    else "",
                                    "data": x_axis_data,
                                },
                                "yAxis": {"name": value_original},
                                "series": [{"type": chart_type, "data": y_axis_data}],
                            }
                        elif chart_type == "pie":
                            # pie图表使用series格式，data为name-value对
                            pie_data = []
                            for i, (name, value) in enumerate(
                                zip(x_axis_data, y_axis_data)
                            ):
                                pie_data.append({"name": str(name), "value": value})

                            group_option = {
                                "series": [{"type": "pie", "data": pie_data}]
                            }
                        elif chart_type == "scatter":
                            # scatter图表使用xAxis/yAxis格式，series.data为二维数组
                            scatter_data = []
                            for i, (name, value) in enumerate(
                                zip(x_axis_data, y_axis_data)
                            ):
                                scatter_data.append([i, value])  # 使用索引作为x轴位置

                            group_option = {
                                "xAxis": {
                                    "name": name_original_parsed[0]
                                    if name_original_parsed
                                    else ""
                                },
                                "yAxis": {"name": value_original},
                                "series": [{"type": "scatter", "data": scatter_data}],
                            }
                        elif chart_type == "radar":
                            # radar图表使用radar.indicator和series格式
                            indicator_data = []
                            for name in x_axis_data:
                                indicator_data.append(
                                    {"name": str(name), "max": 100}
                                )  # 默认max为100

                            radar_data = [
                                {"value": y_axis_data, "name": value_original}
                            ]

                            group_option = {
                                "radar": {"indicator": indicator_data},
                                "series": [{"type": "radar", "data": radar_data}],
                            }
                        elif chart_type == "table":
                            # table图表：name_original为字段列表，value_original不使用
                            if isinstance(name_original_parsed, list):
                                # 构建查询字段
                                query_fields = []
                                for field_name in name_original_parsed:
                                    field_info = next(
                                        (
                                            item
                                            for item in dataset_info
                                            if item["original"] == field_name
                                        ),
                                        None,
                                    )
                                    if field_info:
                                        query_fields.append(field_info["field"])

                                if query_fields:
                                    # 使用数据访问层获取数据（自动根据 bigdata_use 切换数据源）
                                    table_rows = get_table_data(
                                        query_fields, group_field, group_value
                                    )

                                    # 应用采样限制数据
                                    sampled_rows = sample_data_by_arithmetic_sequence(
                                        table_rows
                                    )

                                    group_option = {
                                        "columns": name_original_parsed,  # 列名
                                        "data": sampled_rows,  # 表格数据
                                    }
                                else:
                                    group_option = {"columns": [], "data": []}
                            else:
                                group_option = {"columns": [], "data": []}
                        elif chart_type == "word":
                            # word图表：使用name_original数组中的字段值，value_original不使用
                            if (
                                isinstance(name_original_parsed, list)
                                and len(name_original_parsed) > 0
                            ):
                                # 获取所有指定字段的值
                                field_names = []

                                for field_name in name_original_parsed:
                                    # 通过name_original获取对应的field
                                    field_info = next(
                                        (
                                            item
                                            for item in dataset_info
                                            if item["original"] == field_name
                                        ),
                                        None,
                                    )
                                    if field_info:
                                        field_names.append(field_info["field"])

                                if field_names:
                                    # 使用数据访问层获取数据（自动根据 bigdata_use 切换数据源）
                                    all_word_data = get_word_data(
                                        field_names, group_field, group_value
                                    )

                                    # 直接返回拉平的列表，去重后返回
                                    unique_word_data = list(set(all_word_data))  # 去重
                                    # 应用采样限制数据
                                    sampled_word_data = (
                                        sample_data_by_arithmetic_sequence(
                                            unique_word_data
                                        )
                                    )
                                    group_option = {
                                        "name": ", ".join(name_original_parsed),
                                        "data": sampled_word_data,
                                    }
                                else:
                                    group_option = {
                                        "name": ", ".join(name_original_parsed),
                                        "data": [],
                                    }
                            else:
                                group_option = {"name": "word", "data": []}
                        else:
                            # 默认使用line格式
                            group_option = {
                                "xAxis": {
                                    "name": name_original_parsed[0]
                                    if name_original_parsed
                                    else "",
                                    "data": x_axis_data,
                                },
                                "yAxis": {"name": value_original},
                                "series": [{"type": chart_type, "data": y_axis_data}],
                            }

                        # 使用分组值作为key
                        chart_data[str(group_value)] = group_option

                # 如果没有任何数据，返回空配置字典
                if not chart_data:
                    chart_data = {
                        "empty": {
                            "xAxis": {"type": name_original, "data": []},
                            "yAxis": {"type": value_original},
                            "series": [{"type": chart_type, "data": []}],
                        }
                    }

            # 组装最终的响应数据
            response_data = {
                "code": 200,
                "message": "获取图表数据成功",
                "data": chart_data,
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"code": 500, "message": "服务器内部错误", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
