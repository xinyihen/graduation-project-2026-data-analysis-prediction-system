from django.db import models
from django.contrib.auth.models import AbstractUser
from .config import roles_choices

class User(AbstractUser):
    """
    自定义用户模型，扩展Django默认用户模型"""
    role = models.CharField(max_length=30, choices=roles_choices, default='admin', verbose_name='管理员')
    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '管理员'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'