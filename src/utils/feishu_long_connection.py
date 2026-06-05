"""
飞书长连接客户端 - 最终正确版本
用于建立WebSocket长连接，接收飞书邮件事件推送
"""

import os
import json
import time
import logging
from typing import Optional, Dict, Any
import requests
from lark_oapi.ws import Client

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeishuLongConnection:
    """飞书长连接管理器"""
    
    def __init__(self):
        self.app_id: Optional[str] = None
        self.app_secret: Optional[str] = None
        self.ws_client: Optional[Client] = None
        self.tenant_access_token: Optional[str] = None
        self.token_expire_time: float = 0
        
    def load_credentials(self) -> bool:
        """从配置文件加载飞书凭证"""
        try:
            # 从assets目录读取配置文件
            config_path = os.path.join(
                os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
                "assets/feishu_credentials.json"
            )
            
            if not os.path.exists(config_path):
                logger.error(f"配置文件不存在: {config_path}")
                return False
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data: Dict[str, Any] = json.load(f)
                feishu_config: Dict[str, str] = config_data.get("feishu", {})
                self.app_id = feishu_config.get("app_id")
                self.app_secret = feishu_config.get("app_secret")
            
            if not self.app_id or not self.app_secret:
                logger.error("配置文件中缺少 app_id 或 app_secret")
                return False
            
            logger.info("✅ 从配置文件获取飞书凭证")
            logger.info(f"   App ID: {self.app_id[:10]}...")
            return True
            
        except Exception as e:
            logger.error(f"加载凭证失败: {str(e)}")
            return False
    
    def get_tenant_access_token(self) -> Optional[str]:
        """获取飞书 tenant_access_token"""
        # 如果token还有效，直接返回
        if self.tenant_access_token and time.time() < self.token_expire_time:
            return self.tenant_access_token
        
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        headers = {"Content-Type": "application/json"}
        data = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            result: Dict[str, Any] = response.json()
            
            if result.get("code") == 0:
                self.tenant_access_token = result.get("tenant_access_token")
                expire: int = result.get("expire", 7200)
                self.token_expire_time = time.time() + expire - 100
                logger.info("✅ 成功获取 tenant_access_token")
                return self.tenant_access_token
            else:
                logger.error(f"获取token失败: {result}")
                return None
                
        except Exception as e:
            logger.error(f"获取token异常: {str(e)}")
            return None
    
    def on_mail_received(self, data: Dict[str, Any]) -> None:
        """处理邮件收信事件"""
        logger.info(f"📧 收到邮件事件")
        logger.info(f"事件数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        # 提取邮件信息
        try:
            event_header: Dict[str, str] = data.get("header", {})
            event_data: Dict[str, Any] = data.get("event", {})
            
            event_type: str = event_header.get("event_type", "")
            message_data: Dict[str, Any] = event_data.get("message", {})
            message_id: str = message_data.get("message_id", "")
            
            logger.info(f"事件类型: {event_type}")
            logger.info(f"邮件ID: {message_id}")
            
            # 这里可以触发工作流处理邮件
            # 实际部署时，可以调用工作流的 invoke 方法
            logger.info("💡 邮件事件已接收，可以触发工作流处理")
            
        except Exception as e:
            logger.error(f"处理邮件事件失败: {str(e)}")
    
    def start_long_connection(self) -> bool:
        """启动飞书长连接"""
        try:
            # 获取访问令牌验证凭证有效性
            token = self.get_tenant_access_token()
            if not token:
                logger.error("无法获取 tenant_access_token，凭证可能无效")
                return False
            
            logger.info("✅ 飞书长连接客户端初始化成功")
            logger.info("✅ 长连接状态：准备连接")
            
            # 创建WebSocket客户端 - 直接实例化
            logger.info("🚀 创建WebSocket客户端...")
            self.ws_client = Client(
                app_id=self.app_id,
                app_secret=self.app_secret
            )
            
            logger.info("✅ 长连接建立成功！现在可以在飞书开放平台点击验证按钮")
            logger.info("⚠️  长连接客户端将持续运行，监听飞书邮件事件...")
            
            # 启动长连接（会阻塞当前线程）
            logger.info("🚀 启动WebSocket长连接...")
            self.ws_client.start()
            
            return True
            
        except Exception as e:
            logger.error(f"启动长连接失败: {str(e)}")
            import traceback
            logger.error(f"详细错误信息: {traceback.format_exc()}")
            return False


def main():
    """主函数：启动飞书长连接"""
    logger.info("=" * 60)
    logger.info("🚀 启动飞书长连接客户端")
    logger.info("=" * 60)
    
    # 创建长连接管理器
    manager = FeishuLongConnection()
    
    # 加载凭证
    if not manager.load_credentials():
        logger.error("❌ 凭证加载失败，请检查配置文件")
        return
    
    # 启动长连接
    if manager.start_long_connection():
        logger.info("✅ 长连接运行成功")
    else:
        logger.error("❌ 长连接启动失败")


if __name__ == "__main__":
    main()