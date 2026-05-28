from rest_framework import serializers


class PopularityInputSerializer(serializers.Serializer):
    gender = serializers.ChoiceField(choices=["男", "女"])
    auth_type = serializers.ChoiceField(choices=["无认证", "个人认证", "企业认证", "官方认证"])
    device_type = serializers.ChoiceField(choices=["iPhone", "Android", "iPad", "其他"])
    category = serializers.CharField()
    province = serializers.CharField()
    weekday = serializers.ChoiceField(choices=["周一", "周二", "周三", "周四", "周五", "周六", "周日"])
    active_time = serializers.CharField()
    user_age = serializers.IntegerField(min_value=16, max_value=60)
    user_level = serializers.IntegerField(min_value=1, max_value=50)
    follower_count = serializers.IntegerField(min_value=0)
    following_count = serializers.IntegerField(min_value=0)
    days_registered = serializers.IntegerField(min_value=1, max_value=3000)
    video_duration = serializers.IntegerField(min_value=5, max_value=300)
    publish_hour = serializers.IntegerField(min_value=0, max_value=23)


class ClusterInputSerializer(serializers.Serializer):
    user_age = serializers.IntegerField(min_value=16, max_value=60)
    user_level = serializers.IntegerField(min_value=1, max_value=50)
    follower_count = serializers.IntegerField(min_value=0)
    following_count = serializers.IntegerField(min_value=0)
    days_registered = serializers.IntegerField(min_value=1, max_value=3000)
    total_views = serializers.IntegerField(min_value=0)
    total_likes = serializers.IntegerField(min_value=0)
    total_comments = serializers.IntegerField(min_value=0)
    total_shares = serializers.IntegerField(min_value=0)
    total_favorites = serializers.IntegerField(min_value=0)
    video_count = serializers.IntegerField(min_value=0)


class LSTMInputSerializer(serializers.Serializer):
    mode = serializers.ChoiceField(choices=["single", "batch"])
    video_id = serializers.CharField(required=False, allow_blank=True)
    sort_by = serializers.ChoiceField(
        choices=["total_desc", "total_asc"],
        required=False,
        default="total_desc",
    )
    top_n = serializers.IntegerField(required=False, default=20, min_value=1, max_value=100)
    video_id_start = serializers.CharField(required=False, allow_blank=True, default="")
    video_id_end = serializers.CharField(required=False, allow_blank=True, default="")


class RecommendInputSerializer(serializers.Serializer):
    user_id = serializers.CharField(required=False, allow_null=True, default=None)
    categories = serializers.ListField(
        child=serializers.CharField(), required=False, default=[]
    )
    tags = serializers.ListField(
        child=serializers.CharField(), required=False, default=[]
    )
    duration_min = serializers.IntegerField(required=False, default=0)
    duration_max = serializers.IntegerField(required=False, default=300)
    prefer_hot = serializers.BooleanField(required=False, default=False)
    only_hot = serializers.BooleanField(required=False, default=False)
    sort_by = serializers.ChoiceField(
        choices=["match", "views", "likes", "new", "cf", "hybrid"],
        required=False,
        default="match",
    )
    top_n = serializers.IntegerField(required=False, default=20, min_value=1, max_value=100)
