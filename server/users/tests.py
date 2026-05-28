from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import User

User = get_user_model()


class UserModelTest(TestCase):
    """用户模型测试"""

    def setUp(self):
        self.user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "role": "admin",
        }

    def test_create_user(self):
        """测试创建用户"""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.role, "admin")
        self.assertTrue(user.check_password("testpass123"))

    def test_user_str_method(self):
        """测试用户模型的__str__方法"""
        user = User.objects.create_user(**self.user_data)
        expected_str = f"{user.username} ({user.get_role_display()})"
        self.assertEqual(str(user), expected_str)


class UserAPITest(APITestCase):
    """用户API测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            role="admin",
        )
        self.user_data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "newpass123",
            "role": "admin",
        }

    def test_create_user_api(self):
        """测试创建用户API"""
        url = reverse("users_api:user-list")
        response = self.client.post(url, self.user_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["code"], 0)
        self.assertEqual(response.data["message"], "用户创建成功")

    def test_login_api(self):
        """测试登录API"""
        url = reverse("users_api:user-login")
        login_data = {"username": "testuser", "password": "testpass123"}
        response = self.client.post(url, login_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 0)
        self.assertEqual(response.data["message"], "登录成功")
        self.assertEqual(response.data["data"]["username"], "testuser")

    def test_login_api_invalid_credentials(self):
        """测试无效凭据登录API"""
        url = reverse("users_api:user-login")
        login_data = {"username": "testuser", "password": "wrongpass"}
        response = self.client.post(url, login_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 40002)
        self.assertEqual(response.data["message"], "用户名或密码错误")

    def test_logout_api(self):
        """测试登出API"""
        # 先登录
        self.client.force_authenticate(user=self.user)
        url = reverse("users_api:user-logout")
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 0)
        self.assertEqual(response.data["message"], "登出成功")


class PasswordUpdateAPITest(APITestCase):
    """密码更新API测试"""

    def setUp(self):
        self.user1 = User.objects.create_user(
            username="testuser1",
            email="test1@example.com",
            password="oldpass123",
            role="admin",
        )
        self.user2 = User.objects.create_user(
            username="testuser2",
            email="test2@example.com",
            password="oldpass456",
            role="admin",
        )
        self.url = reverse("users_api:user-update-password")

    def test_update_password_success(self):
        """测试成功更新密码"""
        password_data = {
            "userid": self.user1.id,
            "current_password": "oldpass123",
            "new_password": "newpass123",
            "confirm_password": "newpass123",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 0)
        self.assertEqual(response.data["message"], "密码更新成功")

        # 验证密码确实已更新
        self.user1.refresh_from_db()
        self.assertTrue(self.user1.check_password("newpass123"))
        self.assertFalse(self.user1.check_password("oldpass123"))

    def test_update_password_wrong_current_password(self):
        """测试当前密码错误"""
        password_data = {
            "userid": self.user1.id,
            "current_password": "wrongpass",
            "new_password": "newpass123",
            "confirm_password": "newpass123",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 40001)
        self.assertIn("current_password", response.data["data"])

    def test_update_password_mismatch(self):
        """测试新密码和确认密码不一致"""
        password_data = {
            "userid": self.user1.id,
            "current_password": "oldpass123",
            "new_password": "newpass123",
            "confirm_password": "differentpass",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 40001)
        self.assertIn("non_field_errors", response.data["data"])

    def test_update_password_short_password(self):
        """测试新密码过短"""
        password_data = {
            "userid": self.user1.id,
            "current_password": "oldpass123",
            "new_password": "123",  # 少于6位
            "confirm_password": "123",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 40001)
        self.assertIn("new_password", response.data["data"])

    def test_update_password_nonexistent_user(self):
        """测试用户ID不存在"""
        password_data = {
            "userid": 999999,  # 不存在的用户ID
            "current_password": "oldpass123",
            "new_password": "newpass123",
            "confirm_password": "newpass123",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 40001)
        self.assertIn("userid", response.data["data"])

    def test_update_password_missing_userid(self):
        """测试缺少用户ID"""
        password_data = {
            # 缺少userid
            "current_password": "oldpass123",
            "new_password": "newpass123",
            "confirm_password": "newpass123",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["code"], 40001)
        self.assertIn("userid", response.data["data"])

    def test_update_password_different_user(self):
        """测试为不同用户更新密码"""
        password_data = {
            "userid": self.user2.id,
            "current_password": "oldpass456",
            "new_password": "newpass456",
            "confirm_password": "newpass456",
        }

        response = self.client.post(self.url, password_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["code"], 0)
        self.assertEqual(response.data["message"], "密码更新成功")

        # 验证user2的密码已更新，user1的密码未变
        self.user2.refresh_from_db()
        self.assertTrue(self.user2.check_password("newpass456"))
        self.assertFalse(self.user2.check_password("oldpass456"))

        # user1的密码应该未变
        self.user1.refresh_from_db()
        self.assertTrue(self.user1.check_password("oldpass123"))
