from rest_framework import serializers
from .models import Dataset
from .config import dataset_info


class FlexibleFieldSerializer(serializers.Field):
    """
    灵活的字段序列化器，支持字符串和数组
    """

    def to_internal_value(self, data):
        # 接受字符串或数组
        if isinstance(data, str) or isinstance(data, list):
            return data
        raise serializers.ValidationError("字段必须是字符串或数组")

    def to_representation(self, value):
        return value

    def get_attribute(self, instance):
        # 确保在序列化时正确处理
        return super().get_attribute(instance)

    def run_validation(self, data):
        # 重写验证逻辑，确保正确处理数组
        if isinstance(data, str) or isinstance(data, list):
            return data
        raise serializers.ValidationError("字段必须是字符串或数组")


class DatasetSerializer(serializers.ModelSerializer):
    """
    根据配置文件动态生成的数据集序列化器
    """

    class Meta:
        model = Dataset
        fields = ["id"] + [field_config["field"] for field_config in dataset_info]


class DatasetFieldsSerializer(serializers.Serializer):
    """
    用于返回数据集字段信息的序列化器
    """

    field = serializers.CharField()
    original = serializers.CharField()
    display_name = serializers.CharField()
    data_type = serializers.CharField()


class MapRequestSerializer(serializers.Serializer):
    """
    地图API请求参数序列化器
    """

    name_original = serializers.CharField(
        required=True,
        help_text="原始字段名称，用于分组统计（如：区域）",
        max_length=100,
    )
    value_original = serializers.CharField(
        required=True,
        help_text="原始值字段名称，用于数值聚合（如：收盘价）",
        max_length=100,
    )

    def validate(self, data):
        """验证请求参数是否在dataset_info中存在"""
        name_original = data.get("name_original")
        value_original = data.get("value_original")

        # 检查name_original是否存在
        name_exists = any(field["original"] == name_original for field in dataset_info)
        if not name_exists:
            raise serializers.ValidationError(
                {
                    "name_original": f'字段 "{name_original}" 不存在，可用字段：{[field["original"] for field in dataset_info]}'
                }
            )

        # 检查value_original是否存在
        value_exists = any(
            field["original"] == value_original for field in dataset_info
        )
        if not value_exists:
            raise serializers.ValidationError(
                {
                    "value_original": f'字段 "{value_original}" 不存在，可用字段：{[field["original"] for field in dataset_info]}'
                }
            )

        return data


class MapDataItemSerializer(serializers.Serializer):
    """
    地图数据项序列化器
    """

    name = serializers.CharField(help_text="地区名称")
    value = serializers.FloatField(help_text="数值")


class MapSeriesSerializer(serializers.Serializer):
    """
    地图系列数据序列化器
    """

    data = MapDataItemSerializer(many=True, help_text="地图数据列表")


class MapResponseSerializer(serializers.Serializer):
    """
    地图API响应序列化器
    """

    code = serializers.IntegerField(help_text="状态码")
    message = serializers.CharField(help_text="响应消息")
    data = serializers.DictField(help_text="响应数据")

    def to_representation(self, instance):
        return {
            "code": instance.get("code", 200),
            "message": instance.get("message", "成功"),
            "data": {
                "series": MapSeriesSerializer(
                    instance.get("data", {}).get("series", []), many=True
                ).data
            },
        }


class ErrorResponseSerializer(serializers.Serializer):
    """
    错误响应序列化器
    """

    code = serializers.IntegerField(help_text="错误状态码")
    message = serializers.CharField(help_text="错误消息")
    error = serializers.CharField(help_text="错误详情", required=False)
    details = serializers.DictField(help_text="详细错误信息", required=False)


class ChartTypeSerializer(serializers.Serializer):
    """
    图表类型序列化器
    """

    value = serializers.CharField(
        required=True, help_text="图表类型值（如：line, bar, pie等）"
    )


class ChartRequestSerializer(serializers.Serializer):
    """
    图表API请求参数序列化器
    """

    chart_type = ChartTypeSerializer(required=True, help_text="图表类型配置")
    group_original = serializers.CharField(
        required=True,
        help_text="分组字段名称（如：区域），空字符串表示只返回第一个分组",
        max_length=100,
        allow_blank=True,
    )
    name_original = FlexibleFieldSerializer(
        required=True,
        help_text="X轴字段名称（如：日期）或字段列表（用于table图表）",
    )
    value_original = serializers.CharField(
        required=True,
        help_text="Y轴数值字段名称（如：开盘价）",
        max_length=100,
        allow_blank=True,
    )

    def validate(self, data):
        """验证请求参数是否在dataset_info中存在"""
        group_original = data.get("group_original")
        name_original = data.get("name_original")
        value_original = data.get("value_original")
        chart_type = data.get("chart_type", {}).get("value", "")

        # 检查所有字段是否存在
        available_fields = [field["original"] for field in dataset_info]

        # 根据图表类型进行不同的验证
        if chart_type == "table":
            # table图表：name_original应该是字段列表，value_original可以为空
            if isinstance(name_original, str):
                try:
                    import json

                    name_original_list = json.loads(name_original)
                except (json.JSONDecodeError, TypeError):
                    raise serializers.ValidationError(
                        {"name_original": "table图表需要name_original为有效的字段列表"}
                    )
            else:
                name_original_list = name_original

            if not isinstance(name_original_list, list):
                raise serializers.ValidationError(
                    {"name_original": "table图表需要name_original为字段列表"}
                )

            # 验证列表中的每个字段是否存在
            for field_name in name_original_list:
                if field_name not in available_fields:
                    raise serializers.ValidationError(
                        {
                            "name_original": f'字段 "{field_name}" 不存在，可用字段：{available_fields}'
                        }
                    )

        elif chart_type == "word":
            # word图表：name_original必须是数组且不能为空，value_original可以为空
            if isinstance(name_original, str):
                try:
                    import json

                    name_original_list = json.loads(name_original)
                except (json.JSONDecodeError, TypeError):
                    raise serializers.ValidationError(
                        {"name_original": "word图表需要name_original为有效的字段列表"}
                    )
            else:
                name_original_list = name_original

            if not isinstance(name_original_list, list) or len(name_original_list) == 0:
                raise serializers.ValidationError(
                    {"name_original": "word图表需要name_original为非空字段列表"}
                )

            # 验证列表中的每个字段是否存在
            for field_name in name_original_list:
                if field_name not in available_fields:
                    raise serializers.ValidationError(
                        {
                            "name_original": f'字段 "{field_name}" 不存在，可用字段：{available_fields}'
                        }
                    )

        else:
            # 其他图表类型：name_original和value_original都必须存在
            # 检查value_original
            if value_original == "":
                raise serializers.ValidationError(
                    {"value_original": "value_original不能为空"}
                )
            if value_original not in available_fields:
                raise serializers.ValidationError(
                    {
                        "value_original": f'字段 "{value_original}" 不存在，可用字段：{available_fields}'
                    }
                )

            # 检查name_original（现在统一支持数组格式）
            if isinstance(name_original, str):
                # 如果是字符串，检查是否存在
                if name_original == "":
                    raise serializers.ValidationError(
                        {"name_original": "name_original不能为空"}
                    )
                if name_original not in available_fields:
                    raise serializers.ValidationError(
                        {
                            "name_original": f'字段 "{name_original}" 不存在，可用字段：{available_fields}'
                        }
                    )
            elif isinstance(name_original, list):
                # 如果是数组，检查每个元素
                if len(name_original) == 0:
                    raise serializers.ValidationError(
                        {"name_original": "name_original数组不能为空"}
                    )
                for field_name in name_original:
                    if field_name not in available_fields:
                        raise serializers.ValidationError(
                            {
                                "name_original": f'字段 "{field_name}" 不存在，可用字段：{available_fields}'
                            }
                        )
            else:
                raise serializers.ValidationError(
                    {"name_original": "name_original必须是字符串或数组"}
                )

        # 特殊处理group_original：空字符串是有效的，非空时必须存在于字段中
        if group_original != "" and group_original not in available_fields:
            raise serializers.ValidationError(
                {
                    "group_original": f'字段 "{group_original}" 不存在，可用字段：{available_fields}，或使用空字符串表示只返回第一个分组'
                }
            )

        return data


class ChartAxisSerializer(serializers.Serializer):
    """
    图表轴序列化器
    """

    type = serializers.CharField(help_text="轴类型")
    data = serializers.ListField(
        child=serializers.CharField(), help_text="轴数据", required=False
    )


class ChartSeriesItemSerializer(serializers.Serializer):
    """
    图表系列项序列化器
    """

    type = serializers.CharField(help_text="系列类型")
    data = serializers.ListField(child=serializers.FloatField(), help_text="系列数据")


class ChartOptionSerializer(serializers.Serializer):
    """
    图表配置序列化器
    """

    xAxis = ChartAxisSerializer(help_text="X轴配置")
    yAxis = ChartAxisSerializer(help_text="Y轴配置")
    series = ChartSeriesItemSerializer(many=True, help_text="系列数据列表")


class ChartResponseSerializer(serializers.Serializer):
    """
    图表API响应序列化器
    """

    code = serializers.IntegerField(help_text="状态码")
    message = serializers.CharField(help_text="响应消息")
    data = serializers.DictField(help_text="响应数据")
