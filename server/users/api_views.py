from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import authenticate, login, logout
from .models import User
from .serializers import UserSerializer, UserCreateSerializer, PasswordUpdateSerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


class UserViewSet(viewsets.ModelViewSet):
    """
    用户管理API视图集
    提供用户的CRUD操作和登录/登出功能
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        """
        设置所有操作都允许未认证访问
        """
        permission_classes = [permissions.AllowAny]
        return [permission() for permission in permission_classes]

    def get_serializer_class(self):
        """
        根据操作选择不同的序列化器
        """
        if self.action == "create":
            return UserCreateSerializer
        elif self.action == "update_password":
            return PasswordUpdateSerializer
        return UserSerializer

    @swagger_auto_schema(
        operation_summary="获取用户列表",
        operation_description="返回系统中所有用户的列表",
        responses={
            200: openapi.Response(
                description="成功获取用户列表",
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
        """获取用户列表"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({"code": 0, "message": "Success", "data": serializer.data})

    @swagger_auto_schema(
        operation_summary="获取单个用户",
        operation_description="根据ID获取单个用户的详细信息",
        responses={
            200: openapi.Response(
                description="成功获取用户详情",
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
            404: "未找到指定用户",
        },
    )
    def retrieve(self, request, *args, **kwargs):
        """获取单个用户详情"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({"code": 0, "message": "Success", "data": serializer.data})

    @swagger_auto_schema(
        operation_summary="创建新用户",
        operation_description="创建一个新的用户账户",
        request_body=UserCreateSerializer,
        responses={
            201: openapi.Response(
                description="用户创建成功",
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
        """创建新用户"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return Response(
                {"code": 200, "message": "用户创建成功", "data": serializer.data},
                status=status.HTTP_201_CREATED,
            )
        return Response(
            {"code": 40001, "message": "参数校验失败", "data": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @swagger_auto_schema(
        operation_summary="用户登录",
        operation_description="使用用户名和密码登录系统",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["username", "password"],
            properties={
                "username": openapi.Schema(
                    type=openapi.TYPE_STRING, description="用户名"
                ),
                "password": openapi.Schema(
                    type=openapi.TYPE_STRING, description="密码"
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="登录成功",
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
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "user_id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                "username": openapi.Schema(type=openapi.TYPE_STRING),
                                "role": openapi.Schema(type=openapi.TYPE_STRING),
                                "email": openapi.Schema(type=openapi.TYPE_STRING),
                            },
                        ),
                    },
                ),
            ),
            400: "用户名或密码错误",
        },
    )
    @action(detail=False, methods=["post"])
    def login(self, request):
        """用户登录"""
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            return Response(
                {
                    "code": 200,
                    "message": "登录成功",
                    "data": {
                        "user_id": user.id,
                        "username": user.username,
                        "role": user.role,
                        "email": user.email,
                    },
                }
            )
        else:
            return Response(
                {"code": 40002, "message": "用户名或密码错误", "data": None},
                status=status.HTTP_400_BAD_REQUEST,
            )

    @swagger_auto_schema(
        operation_summary="用户登出",
        operation_description="退出当前登录会话",
        responses={
            200: openapi.Response(
                description="登出成功",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(type=openapi.TYPE_OBJECT, nullable=True),
                    },
                ),
            )
        },
    )
    @action(detail=False, methods=["post"])
    def logout(self, request):
        """用户登出"""
        logout(request)
        return Response({"code": 0, "message": "登出成功", "data": None})

    @swagger_auto_schema(
        operation_summary="更新密码",
        operation_description="通过用户ID和当前密码验证身份，更新用户密码",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["userid", "current_password", "new_password", "confirm_password"],
            properties={
                "userid": openapi.Schema(
                    type=openapi.TYPE_INTEGER, description="用户ID"
                ),
                "current_password": openapi.Schema(
                    type=openapi.TYPE_STRING, description="当前密码"
                ),
                "new_password": openapi.Schema(
                    type=openapi.TYPE_STRING, description="新密码", minLength=6
                ),
                "confirm_password": openapi.Schema(
                    type=openapi.TYPE_STRING, description="确认新密码"
                ),
            },
        ),
        responses={
            200: openapi.Response(
                description="密码更新成功",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "code": openapi.Schema(
                            type=openapi.TYPE_INTEGER, description="状态码"
                        ),
                        "message": openapi.Schema(
                            type=openapi.TYPE_STRING, description="状态信息"
                        ),
                        "data": openapi.Schema(type=openapi.TYPE_OBJECT, nullable=True),
                    },
                ),
            ),
            400: "参数校验失败或用户不存在",
        },
    )
    @action(detail=False, methods=["post"])
    def update_password(self, request):
        """更新密码"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"code": 0, "message": "密码更新成功", "data": None})
        return Response(
            {"code": 40001, "message": "参数校验失败", "data": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )
