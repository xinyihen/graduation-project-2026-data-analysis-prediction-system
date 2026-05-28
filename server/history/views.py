from django.shortcuts import render, get_object_or_404
from .models import History


def history_list(request):
    """显示历史记录列表"""
    histories = History.objects.all()
    return render(request, "history/list.html", {"histories": histories})


def history_detail(request, history_id):
    """显示单个历史记录的详细信息"""
    history = get_object_or_404(History, id=history_id)
    return render(request, "history/detail.html", {"history": history})
