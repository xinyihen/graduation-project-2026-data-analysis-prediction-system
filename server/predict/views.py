import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import (
    PopularityInputSerializer,
    ClusterInputSerializer,
    LSTMInputSerializer,
    RecommendInputSerializer,
)
from .inference import (
    predict_popularity,
    predict_cluster,
    predict_lstm_single,
    predict_lstm_batch,
    get_recommendations,
)

logger = logging.getLogger(__name__)


class PopularityPredictView(APIView):
    """POST /api/predict/popularity/ — 视频热度预测"""

    def post(self, request):
        serializer = PopularityInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            result = predict_popularity(serializer.validated_data)
            return Response(result)
        except FileNotFoundError as e:
            logger.error(f"Model not found: {e}")
            return Response({"error": "模型未找到，请先训练模型"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as e:
            logger.exception(f"Popularity prediction failed")
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ClusterPredictView(APIView):
    """POST /api/predict/cluster/ — 用户分群预测"""

    def post(self, request):
        serializer = ClusterInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            result = predict_cluster(serializer.validated_data)
            return Response(result)
        except FileNotFoundError as e:
            logger.error(f"Model not found: {e}")
            return Response({"error": "模型未找到，请先训练模型"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except Exception as e:
            logger.exception(f"Cluster prediction failed")
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class LSTMPredictView(APIView):
    """POST /api/predict/lstm/ — LSTM 时序预测"""

    def post(self, request):
        serializer = LSTMInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        try:
            if data["mode"] == "single":
                if not data.get("video_id"):
                    return Response({"error": "单视频预测模式需要提供 video_id"}, status=status.HTTP_400_BAD_REQUEST)
                result = predict_lstm_single(data["video_id"])
            else:
                result = predict_lstm_batch(
                    sort_by=data.get("sort_by", "total_desc"),
                    top_n=data.get("top_n", 20),
                    video_id_start=data.get("video_id_start", ""),
                    video_id_end=data.get("video_id_end", ""),
                )
            return Response(result)
        except (FileNotFoundError, ValueError) as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.exception(f"LSTM prediction failed")
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class RecommendView(APIView):
    """POST /api/predict/recommend/ — 视频推荐"""

    def post(self, request):
        serializer = RecommendInputSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        try:
            feats = {
                "user_id": data.get("user_id"),
                "categories": data.get("categories", []),
                "tags": data.get("tags", []),
                "duration_range": [data.get("duration_min", 0), data.get("duration_max", 300)],
                "prefer_hot": data.get("prefer_hot", False),
                "only_hot": data.get("only_hot", False),
                "sort_by": data.get("sort_by", "match"),
                "top_n": data.get("top_n", 20),
            }
            result = get_recommendations(feats)
            return Response(result)
        except RuntimeError as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.exception(f"Recommendation failed")
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
