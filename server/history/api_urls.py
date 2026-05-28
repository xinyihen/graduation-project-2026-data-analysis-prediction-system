from rest_framework.routers import DefaultRouter
from .api_views import HistoryViewSet

app_name = "history_api"

router = DefaultRouter()
router.register("history", HistoryViewSet, basename="history")

urlpatterns = router.urls
