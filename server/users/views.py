from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .models import User
from .forms import UserRegisterForm

@csrf_exempt
def user_register(request):
    """
    用户注册接口
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': '只接受POST请求'}, status=405)
    
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        email = data.get('email', '')
        role = data.get('role', 'student')
        
        # 检查用户名是否已存在
        if User.objects.filter(username=username).exists():
            return JsonResponse({'status': 'error', 'message': '用户名已存在'}, status=400)
            
        # 创建新用户
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )
        
        return JsonResponse({
            'status': 'success',
            'message': '注册成功',
            'data': {
                'user_id': user.id,
                'username': user.username,
                'role': user.role
            }
        })
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
def user_login(request):
    """
    用户登录接口
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': '只接受POST请求'}, status=405)
    
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        # 验证用户
        user = authenticate(username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # 返回用户信息，包括角色
            return JsonResponse({
                'status': 'success',
                'message': '登录成功',
                'data': {
                    'user_id': user.id,
                    'username': user.username,
                    'role': user.role,
                    'email': user.email
                }
            })
        else:
            return JsonResponse({'status': 'error', 'message': '用户名或密码错误'}, status=400)
            
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
def user_logout(request):
    """
    用户登出接口
    """
    logout(request)
    return JsonResponse({'status': 'success', 'message': '登出成功'})
