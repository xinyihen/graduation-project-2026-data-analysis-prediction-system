from django.urls import path
from .views import (
    PopularityPredictView,
    ClusterPredictView,
    LSTMPredictView,
    RecommendView,
)

urlpatterns = [
    path("popularity/", PopularityPredictView.as_view(), name="predict-popularity"),
    path("cluster/", ClusterPredictView.as_view(), name="predict-cluster"),
    path("lstm/", LSTMPredictView.as_view(), name="predict-lstm"),
    path("recommend/", RecommendView.as_view(), name="predict-recommend"),
]
