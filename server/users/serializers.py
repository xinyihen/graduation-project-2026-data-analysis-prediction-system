from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    用户信息序列化器
    """

    class Meta:
        model = User
        fields = ["id", "username", "email", "role", "create_time"]


class UserCreateSerializer(serializers.ModelSerializer):
    """
    用户创建序列化器，包含密码字段
    """

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        """
        创建用户时使用create_user方法来正确处理密码
        """
        user = User.objects.create_user(**validated_data)
        return user


class PasswordUpdateSerializer(serializers.Serializer):
    """
    密码更新序列化器
    """

    userid = serializers.IntegerField(label="用户ID")
    current_password = serializers.CharField(write_only=True, label="当前密码")
    new_password = serializers.CharField(write_only=True, min_length=6, label="新密码")
    confirm_password = serializers.CharField(write_only=True, label="确认新密码")

    def validate_userid(self, value):
        """
        验证用户ID是否存在
        """
        try:
            user = User.objects.get(id=value)
            return value
        except User.DoesNotExist:
            raise serializers.ValidationError("用户不存在")

    def validate_current_password(self, value):
        """
        验证当前密码是否正确
        """
        userid = self.initial_data.get("userid")
        if userid:
            try:
                user = User.objects.get(id=userid)
                if not user.check_password(value):
                    raise serializers.ValidationError("当前密码不正确")
            except User.DoesNotExist:
                raise serializers.ValidationError("用户不存在")
        return value

    def validate(self, attrs):
        """
        验证新密码和确认密码是否一致
        """
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("新密码和确认密码不一致")
        return attrs

    def save(self):
        """
        保存新密码
        """
        userid = self.validated_data["userid"]
        user = User.objects.get(id=userid)
        user.set_password(self.validated_data["new_password"])
        user.save()
        return user
