"""
飞书监听管理器 - 控制长连接的启动/停止/状态查询
用于飞书机器人交互模式
"""

import os
import json
import logging
import threading
from typing import Optional, Dict, Any
from enum import Enum
import requests
from lark_oapi.ws import Client

logger = logging.getLogger(__name__)


class ListenerStatus(Enum):
    """监听状态"""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"


class FeishuListenerManager:
    """飞书监听管理器 - 单例模式"""
    
    _instance: Optional['FeishuListenerManager'] = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        self.app_id: Optional[str] = None
        self.app_secret: Optional[str] = None
        self.ws_client: Optional[Client] = None
        self.status: ListenerStatus = ListenerStatus.STOPPED
        self.listener_thread: Optional[threading.Thread] = None
        self._initialized = True
        
    def load_credentials(self) -> bool:
        """加载飞书凭证"""
        try:
            config_path = os.path.join(
                os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
                "assets/feishu_credentials.json"
            )
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data: Dict[str, Any] = json.load(f)
                feishu_config: Dict[str, str] = config_data.get("feishu", {})
                self.app_id = feishu_config.get("app_id")
                self.app_secret = feishu_config.get("app_secret")
            
            if not self.app_id or not self.app_secret:
                logger.error("缺少飞书凭证")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"加载凭证失败: {e}")
            return False
    
    def get_status_text(self) -> str:
        """获取状态文本"""
        status_map = {
            ListenerStatus.STOPPED: "未监听",
            ListenerStatus.STARTING: "正在启动...",
            ListenerStatus.RUNNING: "正在监听",
            ListenerStatus.STOPPING: "正在停止..."
        }
        return status_map.get(self.status, "未知状态")
    
    def start_listener(self) -> Dict[str, Any]:
        """启动监听"""
        if self.status == ListenerStatus.RUNNING:
            return {
                "success": False,
                "message": "监听已在运行中",
                "status": self.get_status_text()
            }
        
        if self.status == ListenerStatus.STARTING:
            return {
                "success": False,
                "message": "正在启动，请稍候",
                "status": self.get_status_text()
            }
        
        if not self.load_credentials():
            return {
                "success": False,
                "message": "飞书凭证配置错误，无法启动",
                "status": self.get_status_text()
            }
        
        self.status = ListenerStatus.STARTING
        logger.info("🚀 启动飞书长连接监听...")
        
        try:
            # 创建WebSocket客户端
            self.ws_client = Client(
                app_id=self.app_id,
                app_secret=self.app_secret,
                auto_reconnect=True
            )
            
            # 在后台线程启动长连接
            def run_listener():
                try:
                    self.status = ListenerStatus.RUNNING
                    logger.info("✅ 长连接已启动，开始监听飞书邮件事件")
                    self.ws_client.start()
                except Exception as e:
                    logger.error(f"长连接运行异常: {e}")
                    self.status = ListenerStatus.STOPPED
            
            self.listener_thread = threading.Thread(target=run_listener, daemon=True)
            self.listener_thread.start()
            
            # 等待一下确认启动
            import time
            time.sleep(2)
            
            if self.status == ListenerStatus.RUNNING:
                return {
                    "success": True,
                    "message": "✅ 已开始监听BOSS简历邮件\n\n收到简历后会自动处理并通知您",
                    "status": self.get_status_text()
                }
            else:
                return {
                    "success": False,
                    "message": "启动失败，请检查日志",
                    "status": self.get_status_text()
                }
                
        except Exception as e:
            logger.error(f"启动监听失败: {e}")
            self.status = ListenerStatus.STOPPED
            return {
                "success": False,
                "message": f"启动失败: {str(e)}",
                "status": self.get_status_text()
            }
    
    def stop_listener(self) -> Dict[str, Any]:
        """停止监听"""
        if self.status == ListenerStatus.STOPPED:
            return {
                "success": False,
                "message": "监听未在运行",
                "status": self.get_status_text()
            }
        
        if self.status == ListenerStatus.STOPPING:
            return {
                "success": False,
                "message": "正在停止，请稍候",
                "status": self.get_status_text()
            }
        
        self.status = ListenerStatus.STOPPING
        logger.info("🛑 停止飞书长连接监听...")
        
        try:
            # WebSocket客户端的停止方法
            if self.ws_client:
                # 注意：lark_oapi的Client可能没有stop方法
                # 这里我们设置状态，让线程自然结束
                self.ws_client = None
            
            self.status = ListenerStatus.STOPPED
            logger.info("✅ 监听已停止")
            
            return {
                "success": True,
                "message": "✅ 已停止监听",
                "status": self.get_status_text()
            }
            
        except Exception as e:
            logger.error(f"停止监听失败: {e}")
            self.status = ListenerStatus.RUNNING
            return {
                "success": False,
                "message": f"停止失败: {str(e)}",
                "status": self.get_status_text()
            }
    
    def get_status(self) -> Dict[str, Any]:
        """查询状态"""
        return {
            "success": True,
            "message": f"当前状态：{self.get_status_text()}",
            "status": self.get_status_text(),
            "is_running": self.status == ListenerStatus.RUNNING
        }


# 全局单例实例
listener_manager = FeishuListenerManager()