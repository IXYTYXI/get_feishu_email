"""
飞书长连接客户端 - 简化版本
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
    
    def start_long_connection(self) -> bool:
        """启动飞书长连接"""
        try:
            # 获取访问令牌验证凭证有效性
            token = self.get_tenant_access_token()
            if not token:
                logger.error("无法获取 tenant_access_token，凭证可能无效")
                return False
            
            logger.info("✅ 飞书长连接客户端初始化成功")
            logger.info("=" * 60)
            logger.info("🚀 现在启动WebSocket长连接...")
            logger.info("=" * 60)
            logger.info("")
            logger.info("⚠️ 重要提示：")
            logger.info("   1. 长连接客户端启动后，请在飞书开放平台点击【验证】按钮")
            logger.info("   2. 验证成功后，点击【保存】按钮")
            logger.info("   3. 然后点击【创建版本】发布应用")
            logger.info("")
            
            # 创建WebSocket客户端（不提供event_handler，长连接方式不需要）
            self.ws_client = Client(
                app_id=self.app_id,
                app_secret=self.app_secret,
                auto_reconnect=True  # 自动重连
            )
            
            logger.info("✅ WebSocket客户端创建成功")
            logger.info("🚀 启动长连接（将持续运行，监听飞书事件）...")
            logger.info("")
            
            # 启动长连接（会阻塞当前线程）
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
    logger.info("🚀 飞书长连接客户端启动程序")
    logger.info("=" * 60)
    logger.info("")
    logger.info("📋 使用说明：")
    logger.info("   1. 本程序启动WebSocket长连接")
    logger.info("   2. 启动后，请在飞书开放平台点击【验证】按钮")
    logger.info("   3. 验证成功后，保存配置并发布应用")
    logger.info("   4. 长连接将持续运行，自动接收飞书邮件事件")
    logger.info("")
    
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