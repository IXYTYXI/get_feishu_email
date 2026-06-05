"""
飞书长连接客户端
用于建立飞书WebSocket长连接，接收邮件事件推送
"""

import os
import json
import logging
from typing import Optional
from lark_oapi import Client, WebSocketClient
from lark_oapi.event import EventDispatcher

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeishuLongConnection:
    """飞书长连接管理器"""
    
    def __init__(self):
        """初始化飞书长连接客户端"""
        self.client: Optional[Client] = None
        self.ws_client: Optional[WebSocketClient] = None
        self.event_dispatcher: Optional[EventDispatcher] = None
        
        # 获取飞书凭证
        self.app_id = os.getenv("FEISHU_APP_ID")
        self.app_secret = os.getenv("FEISHU_APP_SECRET")
        
        # 如果环境变量没有配置，尝试从配置文件读取
        if not self.app_id or not self.app_secret:
            config_path = os.path.join(
                os.getenv("COZE_WORKSPACE_PATH", ""),
                "assets/feishu_credentials.json"
            )
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    feishu_config = config.get("feishu", {})
                    self.app_id = feishu_config.get("app_id")
                    self.app_secret = feishu_config.get("app_secret")
        
        if not self.app_id or not self.app_secret:
            raise ValueError("飞书应用凭证未配置！请设置环境变量或配置文件")
    
    def create_client(self) -> Client:
        """创建飞书客户端"""
        logger.info(f"创建飞书客户端，App ID: {self.app_id[:10]}...")
        
        self.client = Client.builder() \
            .app_id(self.app_id) \
            .app_secret(self.app_secret) \
            .log_level(logging.INFO) \
            .build()
        
        logger.info("飞书客户端创建成功")
        return self.client
    
    def create_event_dispatcher(self) -> EventDispatcher:
        """创建事件分发器"""
        logger.info("创建事件分发器")
        
        # 创建事件分发器
        self.event_dispatcher = EventDispatcher.builder() \
            .register_handler(self.handle_mail_event) \
            .build()
        
        logger.info("事件分发器创建成功")
        return self.event_dispatcher
    
    def handle_mail_event(self, event):
        """
        处理邮件收信事件
        
        Args:
            event: 飞书推送的事件对象
        """
        logger.info(f"收到邮件事件: {event.header.event_type}")
        logger.info(f"事件ID: {event.header.event_id}")
        
        # 解析事件内容
        event_data = json.loads(event.event)
        message_id = event_data.get("message", {}).get("message_id")
        
        logger.info(f"邮件Message ID: {message_id}")
        
        # TODO: 这里可以触发工作流处理邮件
        # 例如：调用 graphs.graph.main_graph.invoke({"message_id": message_id})
        
        return True
    
    def start_websocket_connection(self):
        """启动WebSocket长连接"""
        logger.info("启动飞书WebSocket长连接")
        
        # 创建客户端
        self.create_client()
        
        # 创建事件分发器
        self.create_event_dispatcher()
        
        # 创建WebSocket客户端
        self.ws_client = WebSocketClient.builder() \
            .app_id(self.app_id) \
            .app_secret(self.app_secret) \
            .event_handler(self.event_dispatcher) \
            .build()
        
        logger.info("WebSocket客户端创建成功")
        logger.info("正在建立连接...")
        
        # 启动连接（阻塞模式）
        self.ws_client.start()
    
    def verify_connection_status(self) -> bool:
        """
        验证连接状态
        
        Returns:
            bool: 连接是否成功
        """
        if not self.ws_client:
            logger.warning("WebSocket客户端未创建")
            return False
        
        # 检查连接状态
        is_connected = self.ws_client.is_connected()
        
        if is_connected:
            logger.info("✅ 飞书长连接状态：已连接")
        else:
            logger.warning("❌ 飞书长连接状态：未连接")
        
        return is_connected
    
    def stop_connection(self):
        """停止WebSocket连接"""
        if self.ws_client:
            logger.info("停止飞书WebSocket长连接")
            self.ws_client.stop()
            logger.info("连接已停止")


def main():
    """主函数：启动飞书长连接"""
    try:
        # 创建长连接管理器
        connection_manager = FeishuLongConnection()
        
        # 启动WebSocket长连接
        logger.info("=" * 60)
        logger.info("飞书长连接客户端启动")
        logger.info("=" * 60)
        
        connection_manager.start_websocket_connection()
        
        # 连接成功后，验证状态
        is_connected = connection_manager.verify_connection_status()
        
        if is_connected:
            logger.info("✅ 长连接验证成功！现在可以在飞书开放平台点击验证按钮")
        else:
            logger.error("❌ 长连接验证失败！请检查凭证配置")
        
        # 保持连接运行（阻塞）
        logger.info("长连接保持运行，等待飞书邮件事件...")
        
    except Exception as e:
        logger.error(f"飞书长连接启动失败: {str(e)}")
        raise


if __name__ == "__main__":
    main()