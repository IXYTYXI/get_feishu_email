"""
飞书机器人服务 - 统一入口
整合机器人消息处理和邮件事件监听
"""

import os
import json
import logging
import threading
from typing import Dict, Any, Optional
import requests
from lark_oapi.ws import Client

# 导入工作流
from graphs.graph import bot_graph, main_graph
from utils.feishu_listener_manager import listener_manager, ListenerStatus
from utils.feishu_config_reader import get_feishu_credentials, get_table_url

logger = logging.getLogger(__name__)


class FeishuBotService:
    """飞书机器人服务 - 统一管理"""
    
    def __init__(self):
        self.app_id: Optional[str] = None
        self.app_secret: Optional[str] = None
        self.ws_client: Optional[Client] = None
        self.listener_manager = listener_manager
        
    def load_credentials(self) -> bool:
        """加载飞书凭证"""
        try:
            self.app_id, self.app_secret = get_feishu_credentials()
            return True
        except Exception as e:
            logger.error(f"加载凭证失败: {e}")
            return False
    
    def handle_bot_message(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理机器人消息事件"""
        try:
            # 解析消息内容
            event: Dict[str, Any] = event_data.get("event", {})
            message: Dict[str, Any] = event.get("message", {})
            
            message_type: str = message.get("message_type", "text")
            content: str = message.get("content", "")
            
            # 解析用户信息
            sender: Dict[str, Any] = event.get("sender", {})
            sender_id: Dict[str, Any] = sender.get("sender_id", {})
            user_id: str = sender_id.get("user_id", "")
            open_id: str = sender_id.get("open_id", "")
            
            logger.info(f"收到机器人消息：用户={user_id}, 类型={message_type}")
            
            # 解析消息内容（如果是JSON格式）
            if message_type == "text":
                try:
                    content_json: Dict[str, Any] = json.loads(content)
                    message_content: str = content_json.get("text", "")
                except json.JSONDecodeError:
                    message_content = content
            else:
                message_content = content
            
            # 触发机器人工作流处理消息
            bot_input = {
                "message_type": message_type,
                "message_content": message_content,
                "user_id": user_id,
                "open_id": open_id
            }
            
            result = bot_graph.invoke(bot_input)
            
            # 发送回复消息
            reply_message: str = result.get("reply_message", "")
            if reply_message:
                self.send_reply_message(open_id, reply_message)
            
            return {
                "success": True,
                "action": result.get("action_taken", ""),
                "reply": reply_message
            }
            
        except Exception as e:
            logger.error(f"处理机器人消息失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def handle_mail_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理邮件事件"""
        try:
            # 解析邮件信息
            event: Dict[str, Any] = event_data.get("event", {})
            message: Dict[str, Any] = event.get("message", {})
            message_id: str = message.get("message_id", "")
            
            # 解析用户信息
            sender: Dict[str, Any] = event.get("sender", {})
            sender_id: Dict[str, Any] = sender.get("sender_id", {})
            user_id: str = sender_id.get("user_id", "")
            
            logger.info(f"收到邮件事件：邮件ID={message_id}, 用户={user_id}")
            
            # 触发主工作流处理邮件
            main_input = {
                "message_id": message_id,
                "user_id": user_id
            }
            
            result = main_graph.invoke(main_input)
            
            return {
                "success": result.get("success", False),
                "record_id": result.get("record_id", ""),
                "timestamp": result.get("timestamp_text", "")
            }
            
        except Exception as e:
            logger.error(f"处理邮件事件失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_reply_message(self, receive_id: str, message: str) -> bool:
        """发送回复消息"""
        try:
            # 获取access token
            token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
            token_response = requests.post(
                token_url,
                json={
                    "app_id": self.app_id,
                    "app_secret": self.app_secret
                },
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            token_data: Dict[str, Any] = token_response.json()
            access_token: str = token_data.get("tenant_access_token", "")
            
            # 发送消息
            message_url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id"
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            request_body: Dict[str, Any] = {
                "receive_id": receive_id,
                "msg_type": "text",
                "content": json.dumps({"text": message})
            }
            
            response = requests.post(
                message_url,
                json=request_body,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"✅ 消息发送成功")
                return True
            else:
                logger.error(f"消息发送失败: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"发送消息异常: {e}")
            return False
    
    def start(self):
        """启动飞书机器人服务"""
        logger.info("=" * 60)
        logger.info("🚀 启动飞书机器人服务")
        logger.info("=" * 60)
        
        if not self.load_credentials():
            logger.error("❌ 凭证加载失败，无法启动")
            return
        
        logger.info("✅ 凭证加载成功")
        logger.info("📋 支持的指令：启动监听、停止监听、状态、帮助")
        logger.info("=" * 60)
        
        # 启动监听管理器
        result = self.listener_manager.start_listener()
        logger.info(f"监听启动结果: {result['message']}")
        
        if result["success"]:
            logger.info("")
            logger.info("🎯 用户可以通过飞书机器人发送指令：")
            logger.info("   • 发送 '启动监听' 开始监听BOSS简历邮件")
            logger.info("   • 发送 '状态' 查询当前监听状态")
            logger.info("   • 发送 '帮助' 获取使用说明")
            logger.info("")
            logger.info("✅ 飞书机器人服务已启动，等待用户交互...")


def main():
    """主函数：启动飞书机器人服务"""
    service = FeishuBotService()
    service.start()


if __name__ == "__main__":
    main()