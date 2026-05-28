#!/usr/bin/env python
# -*- coding: utf-8 -*-

import requests
import logging
from typing import Optional, Dict, Any
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class HistoryAPI:
    """历史记录API客户端"""

    def __init__(self, base_url: str = "http://127.0.0.1:12340"):
        """
        初始化API客户端

        Args:
            base_url: API基础URL
        """
        self.base_url = base_url.rstrip("/")
        self.api_endpoint = f"{self.base_url}/api/history/history/"

    def add_record(
        self,
        input_data: str,
        result: str,
        comment: Optional[str] = None,
        image_path: Optional[str] = None,
        video_path: Optional[str] = None,
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        通过API添加历史记录

        Args:
            input_data: 输入数据
            result: 预测结果
            comment: 备注（可选）
            image_path: 图片文件路径（可选）
            video_path: 视频文件路径（可选）
            timeout: 请求超时时间（秒）

        Returns:
            API响应数据

        Raises:
            requests.RequestException: 请求失败
            ValueError: 响应格式错误
        """

        # 准备表单数据
        form_data = {
            "input": input_data,
            "result": result,
        }

        if comment:
            form_data["comment"] = comment

        # 准备文件数据
        files = {}

        try:
            # 处理图片文件
            if image_path and os.path.exists(image_path):
                files["image"] = ("image.jpg", open(image_path, "rb"), "image/jpeg")

            # 处理视频文件
            if video_path and os.path.exists(video_path):
                files["video"] = ("video.mp4", open(video_path, "rb"), "video/mp4")

            # 发送请求
            headers = {
                "User-Agent": "PredictionUI/1.0.0",
                "Accept": "*/*",
            }

            logger.info(f"发送API请求到: {self.api_endpoint}")
            response = requests.post(
                self.api_endpoint,
                data=form_data,
                files=files,
                headers=headers,
                timeout=timeout,
            )

            # 检查响应状态
            response.raise_for_status()

            # 解析JSON响应
            try:
                data = response.json()

                # 检查业务状态码
                if data.get("code") == 0:
                    logger.info(f"记录创建成功，ID: {data.get('data', {}).get('id')}")
                    return data
                else:
                    error_msg = data.get("message", "未知错误")
                    raise ValueError(f"API返回错误: {error_msg}")

            except ValueError as e:
                raise ValueError(f"JSON解析失败: {str(e)}")

        except requests.Timeout:
            raise requests.RequestException("请求超时")
        except requests.ConnectionError:
            raise requests.RequestException("连接失败，请确保API服务正在运行")
        except requests.RequestException as e:
            raise requests.RequestException(f"请求失败: {str(e)}")
        finally:
            # 关闭文件句柄
            for file_obj in files.values():
                if hasattr(file_obj, "close"):
                    file_obj.close()
                elif isinstance(file_obj, tuple) and len(file_obj) > 1:
                    if hasattr(file_obj[1], "close"):
                        file_obj[1].close()

    def test_connection(self) -> bool:
        """
        测试API连接

        Returns:
            连接是否正常
        """
        try:
            # 发送简单的HEAD请求测试连接
            response = requests.head(self.base_url, timeout=5)
            return response.status_code < 500
        except:
            return False


def save_prediction_history(
    input_data: str,
    result: str,
    comment: Optional[str] = None,
    image_path: Optional[str] = None,
    video_path: Optional[str] = None,
) -> bool:
    """
    保存预测历史记录的便捷函数

    Args:
        input_data: 输入数据
        result: 预测结果
        comment: 备注（可选）
        image_path: 图片文件路径（可选）
        video_path: 视频文件路径（可选）

    Returns:
        bool: 保存是否成功
    """
    try:
        api = HistoryAPI()
        response = api.add_record(
            input_data=input_data,
            result=result,
            comment=comment,
            image_path=image_path,
            video_path=video_path,
        )
        return response.get("code") == 0
    except Exception as e:
        logger.error(f"保存预测历史失败: {str(e)}")
        return False


# 使用示例
if __name__ == "__main__":
    api = HistoryAPI()

    # 测试连接
    if api.test_connection():
        print("✓ API连接正常")

        # 测试添加记录
        try:
            result = api.add_record(
                input_data="测试输入数据", result="测试预测结果", comment="API测试记录"
            )
            print(f"✓ 记录添加成功: {result}")
        except Exception as e:
            print(f"❌ 添加记录失败: {str(e)}")
    else:
        print("❌ API连接失败")
