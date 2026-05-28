'''
Author: work 452487429@qq.com
Date: 2025-07-27 16:02:47
LastEditors: work 452487429@qq.com
LastEditTime: 2025-07-27 16:03:11
FilePath: /algorithm_server/users/forms.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class UserRegisterForm(UserCreationForm):
    """
    用户注册表单
    """
    class Meta:
        model = User
        fields = ['username', 'password1', 'password2', 'role', 'email']
        
    def __init__(self, *args, **kwargs):
        super(UserRegisterForm, self).__init__(*args, **kwargs)
        self.fields['role'].required = True
        
class UserLoginForm(AuthenticationForm):
    """
    用户登录表单
    """
    class Meta:
        model = User
        fields = ['username', 'password']