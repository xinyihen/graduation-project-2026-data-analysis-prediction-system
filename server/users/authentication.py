from rest_framework.authentication import SessionAuthentication


class SessionAuthenticationWithoutCSRF(SessionAuthentication):
    """
    自定义会话认证类，跳过CSRF检查
    仅用于开发环境，生产环境应该启用CSRF保护
    """

    def enforce_csrf(self, request):
        """
        跳过CSRF检查
        """
        return  # 不进行任何CSRF检查
