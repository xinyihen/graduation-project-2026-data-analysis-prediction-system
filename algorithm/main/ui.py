#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立UI界面管理器
功能：启动和管理数据分析和预测界面
"""

import os
import sys
import json
import logging
import time
import subprocess
import webbrowser
import socket

# ============================================================
# 🔧 配置区域 - 独立运行配置
# ============================================================

# 🖥️ UI配置
UI_DATA_PORT = 8510  # 数据展示界面端口
UI_PREDICT_PORT = 8511  # 预测界面端口
UI_RECOMMEND_PORT = 8512  # 推荐系统界面端口
UI_LSTM_PORT = 8513  # LSTM预测界面端口
AUTO_OPEN_BROWSER = True  # 是否自动打开浏览器
HEADLESS_MODE = True  # 是否使用无头模式
CHECK_PORT_AVAILABLE = True  # 是否检查端口可用性

# 🎯 框架配置 - 硬编码设置（优先级最高，不依赖JSON）
# 自动生成时间: 2025-10-16 11:07:58
# ============================================================
UI_DATA_FRAMEWORK = "streamlit"  # 数据展示界面框架
UI_PREDICT_FRAMEWORK = "streamlit"  # 预测界面框架
UI_RECOMMEND_FRAMEWORK = "streamlit"  # 推荐系统界面框架
UI_LSTM_FRAMEWORK = "streamlit"  # LSTM预测界面框架
USE_HARDCODED_FRAMEWORK = True  # 使用硬编码框架设置
# ============================================================

#  安全配置 - 用于iframe嵌入
ENABLE_CORS = False  # 禁用CORS保护以支持iframe
ENABLE_XSRF_PROTECTION = False  # 禁用XSRF保护以支持iframe
ALLOW_WEBSOCKET_ORIGIN = True  # 允许WebSocket跨域

#  界面配置
STREAMLIT_THEME = "light"  # 界面主题 (light/dark)

# ⚙️ 启动配置
STARTUP_WAIT_TIME = 8  # 启动等待时间（秒）- 增加等待时间
USE_UV_RUN = True  # 使用uv run命令启动

# ============================================================

# 获取项目根目录
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(script_dir)

# 添加项目路径
sys.path.insert(0, root_dir)

# 设置日志（只在控制台输出）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("ui_manager")


class UIManager:
    """独立UI界面管理器 - 支持多种Streamlit应用的启动和管理"""

    def __init__(self, verbose=True):
        self.root_dir = root_dir
        self.verbose = verbose
        self.config_path = os.path.join(root_dir, "config", "algorithm.json")
        self.config = self._load_config()
        self.running_processes = {}  # 记录运行中的进程

    def _load_config(self):
        """加载UI配置 - 优先使用硬编码配置，不依赖JSON文件"""

        # 🎯 优先使用硬编码框架配置
        if USE_HARDCODED_FRAMEWORK:
            data_framework = UI_DATA_FRAMEWORK
            predict_framework = UI_PREDICT_FRAMEWORK
            recommend_framework = UI_RECOMMEND_FRAMEWORK
            if self.verbose:
                print("✅ 使用硬编码框架配置")
                print(f"   📊 数据界面框架: {data_framework}")
                print(f"   🎯 预测界面框架: {predict_framework}")
                print(f"   🎬 推荐系统框架: {recommend_framework}")
        else:
            # 🔍 自动检测UI文件使用的框架（备用方案）
            data_framework = self._detect_ui_file_framework("visual/ui_data.py")
            predict_framework = self._detect_ui_file_framework("visual/ui_predict.py")
            recommend_framework = self._detect_ui_file_framework("visual/ui_recommend.py")

            # 如果检测失败，尝试从JSON配置读取作为备用
            if data_framework == "unknown" or predict_framework == "unknown" or recommend_framework == "unknown":
                try:
                    with open(self.config_path, "r", encoding="utf-8") as f:
                        json_config = json.load(f)

                    visual_config = json_config.get("visual", {})
                    framework_config = visual_config.get("framework", {})

                    if (
                        isinstance(framework_config, dict)
                        and "value" in framework_config
                    ):
                        fallback_framework = framework_config.get("value", "streamlit")
                    else:
                        fallback_framework = "streamlit"

                    if data_framework == "unknown":
                        data_framework = fallback_framework
                    if predict_framework == "unknown":
                        predict_framework = fallback_framework
                    if recommend_framework == "unknown":
                        recommend_framework = fallback_framework

                except Exception:
                    # JSON读取失败，使用默认值
                    if data_framework == "unknown":
                        data_framework = "streamlit"
                    if predict_framework == "unknown":
                        predict_framework = "streamlit"
                    if recommend_framework == "unknown":
                        recommend_framework = "streamlit"

        # 尝试读取JSON配置中的其他UI设置（如果存在，否则使用硬编码默认值）
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                json_config = json.load(f)
            ui_config = json_config.get("ui", {})
        except Exception:
            # JSON不存在或读取失败，使用硬编码默认值
            ui_config = {}
            if self.verbose:
                print("⚠️ JSON配置文件不存在，使用硬编码默认配置")

        config = {
            "ui_data_port": ui_config.get("data_port", UI_DATA_PORT),
            "ui_predict_port": ui_config.get("predict_port", UI_PREDICT_PORT),
            "ui_recommend_port": ui_config.get("recommend_port", UI_RECOMMEND_PORT),
            "ui_lstm_port": ui_config.get("lstm_port", UI_LSTM_PORT),
            "auto_open_browser": ui_config.get("auto_open_browser", AUTO_OPEN_BROWSER),
            "theme": ui_config.get("theme", STREAMLIT_THEME),
            "headless": ui_config.get("headless", HEADLESS_MODE),
            "enable_cors": ui_config.get("enable_cors", ENABLE_CORS),
            "enable_xsrf": ui_config.get("enable_xsrf", ENABLE_XSRF_PROTECTION),
            "allow_websocket_origin": ui_config.get(
                "allow_websocket_origin", ALLOW_WEBSOCKET_ORIGIN
            ),
            "data_framework": data_framework,
            "predict_framework": predict_framework,
            "recommend_framework": recommend_framework,
            "lstm_framework": UI_LSTM_FRAMEWORK,
        }

        if self.verbose:
            print("✅ UI配置加载成功")
            print(f"   📊 数据界面框架: {data_framework}")
            print(f"   🎯 预测界面框架: {predict_framework}")
            print(f"   🎬 推荐系统框架: {recommend_framework}")

        return config

    def _check_port_available(self, port):
        """检查端口是否可用"""
        if not CHECK_PORT_AVAILABLE:
            return True

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1)
                result = sock.connect_ex(("localhost", port))
                return result != 0  # 0表示端口被占用
        except Exception:
            return True

    def _find_available_port(self, start_port, max_attempts=10):
        """查找可用端口"""
        for i in range(max_attempts):
            port = start_port + i
            if self._check_port_available(port):
                return port
        return None

    def _check_framework_availability(self, framework):
        """检查框架是否可用"""
        framework_packages = {
            "streamlit": "streamlit",
            "gradio": "gradio",
            "panel": "panel",
            "pywebio": "pywebio",
            "shiny": "shiny",
            "fastapi": "fastapi",
        }

        package_name = framework_packages.get(framework)
        if not package_name:
            return True  # 未知框架假设可用

        try:
            __import__(package_name)
            # FastAPI 还需要 uvicorn
            if framework == "fastapi":
                __import__("uvicorn")
            return True
        except ImportError:
            if self.verbose:
                print(f"  框架 {framework} 未安装 (缺少 {package_name})")
            return False

    def _get_fallback_framework(self, preferred_framework):
        """获取备用框架"""
        fallback_order = ["streamlit", "gradio", "fastapi", "panel", "pywebio", "shiny"]

        # 如果首选框架可用，直接返回
        if self._check_framework_availability(preferred_framework):
            return preferred_framework

        # 否则按优先级查找可用框架
        for framework in fallback_order:
            if self._check_framework_availability(framework):
                if self.verbose:
                    print(f"  使用备用框架: {framework}")
                return framework

        # 都不可用，返回streamlit（最基础的）
        return "streamlit"

    def _check_streamlit_ready(self, port, timeout=10):
        """检查Streamlit是否准备就绪"""
        try:
            import requests
        except ImportError:
            # 如果没有requests，简单返回True
            return True

        url = f"http://localhost:{port}"
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=2)
                if response.status_code == 200:
                    return True
            except:
                pass
            time.sleep(0.5)

        return False

    def _get_framework_start_command(self, framework, app_path, port):
        """根据框架生成启动命令 - 支持所有框架类型"""
        base_python = [sys.executable]

        if USE_UV_RUN:
            base_cmd = ["uv", "run"] + base_python
        else:
            base_cmd = base_python

        # 根据框架类型选择启动方式
        if framework == "streamlit":
            # Streamlit框架：使用streamlit run命令
            return base_cmd + [
                "-m",
                "streamlit",
                "run",
                app_path,
                "--server.port",
                str(port),
                "--server.headless",
                str(self.config["headless"]).lower(),
                "--server.runOnSave",
                "false",
                "--logger.level",
                "error",
            ]
        elif framework == "fastapi":
            # FastAPI框架：使用uvicorn启动
            # 确保使用正确的模块路径
            if "visual/app.py" in app_path or "visual\\app.py" in app_path:
                app_module = "visual.app"
            else:
                # 通用转换逻辑
                app_module = app_path.replace("/", ".").replace("\\", ".").replace(".py", "")
            
            if USE_UV_RUN:
                return ["uv", "run", "uvicorn", f"{app_module}:app", "--host", "127.0.0.1", "--port", str(port), "--reload"]
            else:
                return ["uvicorn", f"{app_module}:app", "--host", "127.0.0.1", "--port", str(port), "--reload"]
        elif framework == "panel":
            # Panel框架：直接运行Python文件，Panel应用会自己处理端口
            return base_cmd + [app_path, "--port", str(port)]
        elif framework == "gradio":
            # Gradio框架：直接运行Python文件
            return base_cmd + [app_path, "--port", str(port)]
        elif framework == "pywebio":
            # PyWebIO框架：直接运行Python文件
            return base_cmd + [app_path, "--port", str(port)]
        elif framework == "shiny":
            # Shiny框架：直接运行Python文件
            return base_cmd + [app_path, "--port", str(port)]
        else:
            # 默认：直接运行Python文件
            return base_cmd + [app_path, "--port", str(port)]

    def _get_direct_start_command(self, app_path, port):
        """直接启动UI文件的命令（不传递框架参数）"""
        base_python = [sys.executable]

        if USE_UV_RUN:
            base_cmd = ["uv", "run"] + base_python
        else:
            base_cmd = base_python

        # 直接运行Python文件，传递端口参数
        return base_cmd + [app_path, "--port", str(port)]

    def _detect_ui_file_framework(self, app_file):
        """检测UI文件使用的框架类型"""
        app_path = os.path.join(self.root_dir, app_file)
        if not os.path.exists(app_path):
            return "unknown"

        try:
            with open(app_path, "r", encoding="utf-8") as f:
                content = f.read()

            # 检测支持的框架特征
            if "from fastapi import" in content or "FastAPI(" in content:
                return "fastapi"
            elif "from shiny import" in content or "import shiny" in content:
                return "shiny"
            elif "import panel as pn" in content or "pn.extension" in content:
                return "panel"
            elif "import streamlit as st" in content or "st.write" in content:
                return "streamlit"
            elif (
                "import gradio as gr" in content
                or "gr.Interface" in content
                or "gr.Blocks" in content
            ):
                return "gradio"
            elif "import pywebio" in content or "from pywebio import" in content:
                return "pywebio"
            else:
                return "unknown"
        except Exception:
            return "unknown"

    def _start_ui_app(self, app_name, app_file, framework, port, auto_open=None):
        """启动UI应用 - 根据框架配置选择启动方式"""
        try:
            if self.verbose:
                print(f"启动{app_name} ({framework})...")

            # 检查应用文件是否存在
            app_path = os.path.join(self.root_dir, app_file)
            if not os.path.exists(app_path):
                if self.verbose:
                    print(f"   应用文件不存在: {app_path}")
                return False, None

            # 检查框架是否安装
            if not self._check_framework_availability(framework):
                if self.verbose:
                    print(f"   框架 {framework} 未安装，跳过启动{app_name}")
                return False, None

            # 检查端口可用性
            if not self._check_port_available(port):
                if self.verbose:
                    print(f"   端口 {port} 被占用，查找可用端口...")
                new_port = self._find_available_port(port)
                if new_port:
                    port = new_port
                    if self.verbose:
                        print(f"   使用端口: {port}")
                else:
                    if self.verbose:
                        print("   无法找到可用端口")
                    return False, None

            # 根据框架选择启动命令
            cmd = self._get_framework_start_command(framework, app_path, port)

            # 为Streamlit添加额外配置
            if framework == "streamlit":
                if self.config["theme"]:
                    cmd.extend(["--theme.base", self.config["theme"]])
                if not self.config["enable_cors"]:
                    cmd.extend(["--server.enableCORS", "false"])
                if not self.config["enable_xsrf"]:
                    cmd.extend(["--server.enableXsrfProtection", "false"])
                if self.config["allow_websocket_origin"]:
                    cmd.extend(["--server.corsAllowedOrigins", "*"])

            # 启动进程
            if self.verbose:
                print(f"   启动命令: {' '.join(cmd)}")

            process = subprocess.Popen(
                cmd,
                cwd=self.root_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            # 等待启动
            time.sleep(STARTUP_WAIT_TIME)

            # 检查进程是否正常运行
            if process.poll() is None:
                if self.verbose:
                    print(f"   等待{app_name}完全启动...")

                time.sleep(2)

                # 检查服务是否可访问（主要针对web框架）
                if framework in ["streamlit", "gradio", "shiny"]:
                    ready = self._check_service_ready(port)
                else:
                    ready = True  # 其他框架假设启动成功

                if ready:
                    self.running_processes[app_name] = {
                        "process": process,
                        "port": port,
                        "framework": framework,
                        "url": f"http://localhost:{port}",
                        "file": app_file,
                    }

                    if self.verbose:
                        print(f"   {app_name}启动成功!")
                        print(f"     访问地址: http://localhost:{port}")

                    # 自动打开浏览器
                    if auto_open is None:
                        auto_open = self.config["auto_open_browser"]

                    if auto_open:
                        try:
                            webbrowser.open(f"http://localhost:{port}")
                            if self.verbose:
                                print(f"     已自动打开{app_name}页面")
                        except Exception as e:
                            if self.verbose:
                                print(f"     自动打开浏览器失败: {e}")

                    logger.info(f"{app_name}启动成功，端口: {port}, 框架: {framework}")
                    return True, port
                else:
                    if self.verbose:
                        print(f"   {app_name}启动失败 - 端口不可访问")
                    return False, None
            else:
                # 进程已退出，获取错误信息
                stdout, stderr = process.communicate()
                if self.verbose:
                    print(f"   {app_name}启动失败")
                    if stderr:
                        print(f"    错误信息: {stderr.strip()}")
                    if stdout:
                        print(f"    输出信息: {stdout.strip()}")
                return False, None

        except Exception as e:
            if self.verbose:
                print(f"   启动{app_name}失败: {e}")
            logger.error(f"{app_name}启动异常: {e}")
            return False, None

    def _check_service_ready(self, port, timeout=10):
        """检查服务是否准备就绪"""
        try:
            import requests
        except ImportError:
            return True

        url = f"http://localhost:{port}"
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=2)
                if response.status_code == 200:
                    return True
            except:
                pass
            time.sleep(0.5)

        return False

    def _start_streamlit_app(self, app_name, app_file, port, auto_open=None):
        """启动单个Streamlit应用"""
        try:
            if self.verbose:
                print(f" 启动{app_name}...")

            # 检查应用文件是否存在
            app_path = os.path.join(self.root_dir, app_file)
            if not os.path.exists(app_path):
                if self.verbose:
                    print(f"   应用文件不存在: {app_path}")
                return False, None

            # 检查端口可用性
            if not self._check_port_available(port):
                if self.verbose:
                    print(f"   端口 {port} 被占用，查找可用端口...")
                new_port = self._find_available_port(port)
                if new_port:
                    port = new_port
                    if self.verbose:
                        print(f"   使用端口: {port}")
                else:
                    if self.verbose:
                        print(f"   无法找到可用端口")
                    return False, None

            # 构建Streamlit启动命令
            cmd = [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                app_path,
                "--server.port",
                str(port),
                "--server.headless",
                str(self.config["headless"]).lower(),
                "--server.runOnSave",
                "false",
                "--logger.level",
                "error",
            ]

            # 添加主题配置
            if self.config["theme"]:
                cmd.extend(["--theme.base", self.config["theme"]])

            # 添加CORS和XSRF保护配置 - 为iframe嵌入优化
            if not self.config["enable_cors"]:
                cmd.extend(["--server.enableCORS", "false"])
            if not self.config["enable_xsrf"]:
                cmd.extend(["--server.enableXsrfProtection", "false"])
            if self.config["allow_websocket_origin"]:
                cmd.extend(["--server.corsAllowedOrigins", "*"])

            # 使用uv run命令启动
            if USE_UV_RUN:
                cmd = ["uv", "run"] + cmd

            # 启动进程 - 显示错误信息以便调试
            if self.verbose:
                print(f"   启动命令: {' '.join(cmd)}")

            process = subprocess.Popen(
                cmd,
                cwd=self.root_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            # 等待启动
            time.sleep(STARTUP_WAIT_TIME)

            # 检查进程是否正常运行
            if process.poll() is None:
                # 进程正在运行，进一步检查是否真正启动成功
                if self.verbose:
                    print(f"   等待{app_name}完全启动...")

                # 额外等待并检查端口是否可访问
                time.sleep(2)  # 额外等待

                if self._check_streamlit_ready(port):
                    # 进程正在运行且端口可访问
                    self.running_processes[app_name] = {
                        "process": process,
                        "port": port,
                        "url": f"http://localhost:{port}",
                        "file": app_file,
                    }

                    if self.verbose:
                        print(f"   {app_name}启动成功!")
                        print(f"     访问地址: http://localhost:{port}")

                    # 自动打开浏览器
                    if auto_open is None:
                        auto_open = self.config["auto_open_browser"]

                    if auto_open:
                        try:
                            webbrowser.open(f"http://localhost:{port}")
                            if self.verbose:
                                print(f"     已自动打开{app_name}页面")
                        except Exception as e:
                            if self.verbose:
                                print(f"     自动打开浏览器失败: {e}")

                    logger.info(f"{app_name}启动成功，端口: {port}")
                    return True, port
                else:
                    if self.verbose:
                        print(f"   {app_name}启动失败 - 端口不可访问")
                    return False, None
            else:
                # 进程已退出，获取错误信息
                stdout, stderr = process.communicate()
                if self.verbose:
                    print(f"   {app_name}启动失败")
                    if stderr:
                        print(f"    错误信息: {stderr.strip()}")
                    if stdout:
                        print(f"    输出信息: {stdout.strip()}")
                return False, None

        except Exception as e:
            if self.verbose:
                print(f"   启动{app_name}失败: {e}")
            logger.error(f"{app_name}启动异常: {e}")
            return False, None

    def start_data_ui(self, port=None, auto_open=None):
        """启动数据展示界面"""
        port = port or self.config["ui_data_port"]
        framework = self.config["data_framework"]
        
        # FastAPI 使用统一的 app.py 后端
        if framework == "fastapi":
            return self._start_ui_app(
                "FastAPI数据展示界面", "visual/app.py", framework, port, auto_open
            )
        else:
            return self._start_ui_app(
                "数据展示界面", "visual/ui_data.py", framework, port, auto_open
            )

    def start_predict_ui(self, port=None, auto_open=None):
        """启动预测界面"""
        port = port or self.config["ui_predict_port"]
        framework = self.config["predict_framework"]
        
        # FastAPI 使用统一的 app.py 后端
        if framework == "fastapi":
            return self._start_ui_app(
                "FastAPI预测界面", "visual/app.py", framework, port, auto_open
            )
        else:
            return self._start_ui_app(
                "预测界面", "visual/ui_predict.py", framework, port, auto_open
            )

    def start_recommend_ui(self, port=None, auto_open=None):
        """启动推荐系统界面"""
        port = port or self.config["ui_recommend_port"]
        framework = self.config["recommend_framework"]

        return self._start_ui_app(
            "推荐系统界面", "visual/ui_recommend.py", framework, port, auto_open
        )

    def start_lstm_ui(self, port=None, auto_open=None):
        """启动LSTM预测界面"""
        port = port or self.config["ui_lstm_port"]
        framework = self.config["lstm_framework"]

        return self._start_ui_app(
            "LSTM预测界面", "visual/ui_lstm_predict.py", framework, port, auto_open
        )

    def start_all_ui(self, auto_open=None):
        """启动所有UI界面"""
        if self.verbose:
            print(" 启动所有UI界面")
            print("=" * 50)

        results = {}
        
        # 检查是否使用 FastAPI
        data_framework = self.config["data_framework"]
        predict_framework = self.config["predict_framework"]
        
        if data_framework == "fastapi" or predict_framework == "fastapi":
            # FastAPI 模式：启动单一服务，提供多个路由
            if self.verbose:
                print("检测到 FastAPI 框架，启动统一后端服务...")
            
            # 使用预测界面的端口作为主端口
            main_port = self.config["ui_predict_port"]
            success, port = self._start_ui_app(
                "FastAPI统一服务", "visual/app.py", "fastapi", main_port, auto_open
            )
            
            results["fastapi_service"] = {"success": success, "port": port}
            
            if success and self.verbose:
                print(f"\n 🚀 FastAPI 服务已启动:")
                print(f"    预测界面: http://localhost:{port}/predict")
                print(f"    数据分析: http://localhost:{port}/data")
                print(f"    API文档: http://localhost:{port}/docs")
        else:
            # 传统模式：分别启动三个服务
            # 启动数据展示界面
            success, port = self.start_data_ui(auto_open=False)  # 第一个不自动打开
            results["data_ui"] = {"success": success, "port": port}

            # 启动预测界面
            success, port = self.start_predict_ui(auto_open=False)
            results["predict_ui"] = {"success": success, "port": port}

            # 启动推荐系统界面
            success, port = self.start_recommend_ui(auto_open=False)
            results["recommend_ui"] = {"success": success, "port": port}

            # 启动LSTM预测界面
            success, port = self.start_lstm_ui(
                auto_open=auto_open
            )  # 只有最后一个自动打开
            results["lstm_ui"] = {"success": success, "port": port}

        # 输出结果摘要
        success_count = sum(1 for r in results.values() if r["success"])
        total_count = len(results)

        if self.verbose:
            print("=" * 50)
            print(f" UI启动摘要:")
            print(f"    成功: {success_count}/{total_count} 个界面")

            if success_count > 0:
                print(f"\n 访问地址:")
                for name, result in results.items():
                    if result["success"]:
                        if "data" in name:
                            ui_name = "数据展示"
                        elif "predict" in name:
                            ui_name = "预测界面"
                        else:
                            ui_name = "推荐系统"
                        print(f"    {ui_name}: http://localhost:{result['port']}")

                print(f"\n💡 提示:")
                print(f"   🛑 停止服务: Ctrl+C")
                print(f"   🔄 重启界面: 重新运行此命令")

        logger.info(f"UI批量启动完成: 成功{success_count}/{total_count}")
        return results

    def stop_ui(self, app_name=None):
        """停止UI界面"""
        if app_name:
            # 停止指定界面
            if app_name in self.running_processes:
                process_info = self.running_processes[app_name]
                process_info["process"].terminate()
                del self.running_processes[app_name]
                if self.verbose:
                    print(f" {app_name}已停止")
                return True
            else:
                if self.verbose:
                    print(f" {app_name}未在运行")
                return False
        else:
            # 停止所有界面
            stopped_count = 0
            for name, process_info in list(self.running_processes.items()):
                try:
                    process_info["process"].terminate()
                    stopped_count += 1
                    if self.verbose:
                        print(f" {name}已停止")
                except Exception as e:
                    if self.verbose:
                        print(f" 停止{name}失败: {e}")

            self.running_processes.clear()

            if self.verbose:
                print(f"🛑 已停止 {stopped_count} 个界面")

            return stopped_count > 0

    def show_status(self):
        """显示UI运行状态"""
        print("=" * 60)
        print(" UI界面运行状态")
        print("=" * 60)

        # 显示配置信息
        print(f"⚙️ 配置:")
        print(
            f"    数据界面: {self.config['data_framework']} (端口: {self.config['ui_data_port']})"
        )
        print(
            f"    预测界面: {self.config['predict_framework']} (端口: {self.config['ui_predict_port']})"
        )
        print(
            f"    推荐系统: {self.config['recommend_framework']} (端口: {self.config['ui_recommend_port']})"
        )
        print(
            f"    自动打开浏览器: {'是' if self.config['auto_open_browser'] else '否'}"
        )
        print(f"    界面主题: {self.config['theme']}")
        print(f"    CORS保护: {'禁用' if not self.config['enable_cors'] else '启用'}")
        print(f"    XSRF保护: {'禁用' if not self.config['enable_xsrf'] else '启用'}")
        print(
            f"    WebSocket跨域: {'允许' if self.config['allow_websocket_origin'] else '禁止'}"
        )

        # 显示可用界面
        ui_files = {
            "数据展示界面": "visual/ui_data.py",
            "预测界面": "visual/ui_predict.py",
            "推荐系统界面": "visual/ui_recommend.py",
        }

        print(f"\n📁 可用界面:")
        for name, file_path in ui_files.items():
            full_path = os.path.join(self.root_dir, file_path)
            status = "" if os.path.exists(full_path) else ""
            print(f"   {status} {name}: {file_path}")

        # 显示运行中的界面
        print(f"\n 运行中的界面 ({len(self.running_processes)} 个):")
        if self.running_processes:
            for name, info in self.running_processes.items():
                framework = info.get("framework", "unknown")
                print(f"    {name} ({framework}): http://localhost:{info['port']}")
        else:
            print(f"   (无)")

        print("=" * 60)

    def show_config_summary(self):
        """显示当前UI配置摘要"""
        print("📋 UI配置:")
        print(
            f"    数据界面: {self.config['data_framework']} (端口: {self.config['ui_data_port']})"
        )
        print(
            f"    预测界面: {self.config['predict_framework']} (端口: {self.config['ui_predict_port']})"
        )
        print(
            f"    推荐系统: {self.config['recommend_framework']} (端口: {self.config['ui_recommend_port']})"
        )
        print(
            f"    自动打开浏览器: {'是' if self.config['auto_open_browser'] else '否'}"
        )
        print(f"    界面主题: {self.config['theme']}")
        print(f"    CORS保护: {'禁用' if not self.config['enable_cors'] else '启用'}")
        print(f"    XSRF保护: {'禁用' if not self.config['enable_xsrf'] else '启用'}")
        print(
            f"    WebSocket跨域: {'允许' if self.config['allow_websocket_origin'] else '禁止'}"
        )


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="独立UI界面管理器")
    parser.add_argument("--data", action="store_true", help="只启动数据展示界面")
    parser.add_argument("--predict", action="store_true", help="只启动预测界面")
    parser.add_argument("--recommend", action="store_true", help="只启动推荐系统界面")
    parser.add_argument("--all", action="store_true", help="启动所有界面")
    parser.add_argument("--port", type=int, help="指定端口（仅单界面启动时有效）")
    parser.add_argument("--no-browser", action="store_true", help="不自动打开浏览器")
    parser.add_argument("--status", action="store_true", help="显示UI运行状态")
    parser.add_argument("--stop", help="停止指定界面")
    parser.add_argument("--quiet", "-q", action="store_true", help="静默模式")
    parser.add_argument("--disable-cors", action="store_true", help="禁用CORS保护")
    parser.add_argument("--disable-xsrf", action="store_true", help="禁用XSRF保护")
    parser.add_argument(
        "--allow-websocket-origin", type=str, help="允许WebSocket跨域的源"
    )
    parser.add_argument("--use-uv-run", action="store_true", help="使用uv run命令启动")
    parser.add_argument(
        "--framework",
        choices=[
            "streamlit",
            "gradio",
            "panel",
            "pywebio",
            "shiny",
        ],
        help="强制指定UI框架",
    )
    parser.add_argument(
        "--list-frameworks", action="store_true", help="列出所有支持的框架"
    )

    args = parser.parse_args()

    # 列出框架信息
    if args.list_frameworks:
        print("支持的UI框架:")
        frameworks = {
            "streamlit": "Streamlit - 数据科学应用框架",
            "gradio": "Gradio - 机器学习界面",
            "panel": "Panel - 数据可视化应用",
            "pywebio": "PyWebIO - 简单Web应用",
            "shiny": "Shiny for Python - 交互式Web应用",
        }
        for fw, desc in frameworks.items():
            print(f"  • {fw}: {desc}")
        return

    # 创建UI管理器
    ui_manager = UIManager(verbose=not args.quiet)

    # 更新配置 - 为iframe嵌入优化
    if args.disable_cors:
        ui_manager.config["enable_cors"] = False
    if args.disable_xsrf:
        ui_manager.config["enable_xsrf"] = False
    if args.allow_websocket_origin:
        ui_manager.config["allow_websocket_origin"] = True

    # 框架覆盖
    if args.framework:
        if not args.quiet:
            print(f" 强制使用框架: {args.framework}")
        ui_manager.config["data_framework"] = args.framework
        ui_manager.config["predict_framework"] = args.framework

    auto_open = not args.no_browser

    try:
        if args.status:
            # 显示状态
            ui_manager.show_status()
        elif args.stop:
            # 停止界面
            ui_manager.stop_ui(args.stop)
        elif args.data:
            # 启动数据界面
            success, port = ui_manager.start_data_ui(args.port, auto_open)
            if success and not args.quiet:
                print("\n 数据展示界面启动成功")
                print("按 Ctrl+C 停止服务...")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    ui_manager.stop_ui("数据展示界面")
                    print("\n👋 数据界面已停止")
        elif args.predict:
            # 启动预测界面
            success, port = ui_manager.start_predict_ui(args.port, auto_open)
            if success and not args.quiet:
                print("\n 预测界面启动成功")
                print("按 Ctrl+C 停止服务...")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    ui_manager.stop_ui("预测界面")
                    print("\n👋 预测界面已停止")
        elif args.recommend:
            # 启动推荐系统界面
            success, port = ui_manager.start_recommend_ui(args.port, auto_open)
            if success and not args.quiet:
                print("\n🎯 推荐系统界面启动成功")
                print("按 Ctrl+C 停止服务...")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    ui_manager.stop_ui("推荐系统界面")
                    print("\n👋 推荐系统界面已停止")
        else:
            # 默认启动所有界面
            results = ui_manager.start_all_ui(auto_open)
            success_count = sum(1 for r in results.values() if r["success"])

            if success_count > 0 and not args.quiet:
                print("\n UI界面启动成功")
                print("按 Ctrl+C 停止所有服务...")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    ui_manager.stop_ui()
                    print("\n👋 所有界面已停止")
            elif not args.quiet:
                print("\n UI界面启动失败")

    except KeyboardInterrupt:
        if not args.quiet:
            print("\n🛑 用户中断，正在停止服务...")
        ui_manager.stop_ui()
        if not args.quiet:
            print("👋 再见!")
    except Exception as e:
        if not args.quiet:
            print(f"\n UI管理器出错: {e}")


if __name__ == "__main__":
    main()
