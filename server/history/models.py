from django.db import models


class History(models.Model):
    """历史记录模型"""

    input = models.TextField(verbose_name="输入内容")
    result = models.TextField(verbose_name="结果")
    image = models.ImageField(
        upload_to="history/images/",
        verbose_name="图片文件",
        blank=True,
        null=True,
        help_text="上传的图片文件",
    )
    video = models.FileField(
        upload_to="history/videos/",
        verbose_name="视频文件",
        blank=True,
        null=True,
        help_text="上传的视频文件",
    )
    comment = models.TextField(verbose_name="备注", blank=True, null=True)
    datatime = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "历史记录"
        verbose_name_plural = "历史记录"
        ordering = ["-datatime"]

    def __str__(self):
        return f"历史记录 {self.id} - {self.datatime}"  # type: ignore
