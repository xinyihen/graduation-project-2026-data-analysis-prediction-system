from rest_framework import serializers
from .models import History


class HistorySerializer(serializers.ModelSerializer):
    """历史记录序列化器"""

    input = serializers.CharField(
        help_text="输入的算法参数或查询内容", style={"base_template": "textarea.html"}
    )
    result = serializers.CharField(
        help_text="算法处理后的结果", style={"base_template": "textarea.html"}
    )
    image = serializers.ImageField(
        help_text="上传的图片文件",
        required=False,
        allow_null=True,
        style={"base_template": "file_upload.html"},
    )
    video = serializers.FileField(
        help_text="上传的视频文件",
        required=False,
        allow_null=True,
        style={"base_template": "file_upload.html"},
    )
    comment = serializers.CharField(
        help_text="可选的备注信息",
        required=False,
        allow_null=True,
        style={"base_template": "textarea.html"},
    )
    datatime = serializers.DateTimeField(
        help_text="记录创建的时间",
        read_only=True,
        format="%Y-%m-%d %H:%M:%S",  # type: ignore
    )

    class Meta:
        model = History
        fields = [
            "id",
            "input",
            "result",
            "image",
            "video",
            "comment",
            "datatime",
        ]
        read_only_fields = ["id", "datatime"]


class HistoryUploadSerializer(serializers.Serializer):
    """专门用于文件上传的序列化器，用于Swagger文档显示"""

    input = serializers.CharField(help_text="输入的算法参数或查询内容", required=True)
    result = serializers.CharField(help_text="算法处理后的结果", required=True)
    image = serializers.ImageField(
        help_text="上传的图片文件", required=False, allow_null=True
    )
    video = serializers.FileField(
        help_text="上传的视频文件", required=False, allow_null=True
    )
    comment = serializers.CharField(
        help_text="可选的备注信息", required=False, allow_null=True
    )
