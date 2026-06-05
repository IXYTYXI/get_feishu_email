# 飞书私信通知节点 - 使用飞书私信API
import os
import json
import logging
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import NotificationInput, NotificationOutput

logger = logging.getLogger(__name__)


def notification_node(
    state: NotificationInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> NotificationOutput:
    """
    title: 飞书私信通知
    desc: 使用飞书私信API向用户发送简历入库结果通知
    integrations: 飞书私信API
    
    通知内容格式:
    ✅ 简历已自动入库
    
    创建人：{创建人姓名}
    时间戳文本：{时间戳}
    附件：简历.pdf
    """
    ctx = runtime.context
    
    # 检查飞书应用凭证
    app_id = os.getenv("FEISHU_APP_ID")
    app_secret = os.getenv("FEISHU_APP_SECRET")
    
    if not app_id or not app_secret:
        raise Exception(
            "缺少飞书应用凭证！请配置环境变量：\n"
            "FEISHU_APP_ID=your_app_id\n"
            "FEISHU_APP_SECRET=your_app_secret\n"
            "参考文档：docs/feishu_config.md"
        )
    
    try:
        # 构建通知消息
        if state.success:
            notification_text = f"""✅ 简历已自动入库

创建人：{state.creator_name}
时间戳文本：{state.timestamp_text}
附件：简历.pdf"""
        else:
            notification_text = f"""❌ 简历入库失败

请检查系统日志或联系管理员。"""
        
        logger.info(f"准备发送通知: {notification_text}")
        
        # 获取用户ID（从context中获取当前用户）
        user_id = ctx.user_id
        
        if not user_id:
            logger.warning("未获取到用户ID，跳过通知")
            return NotificationOutput(notification_sent=False)
        
        # 1. 获取tenant_access_token
        token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        token_response = requests.post(
            token_url,
            json={
                "app_id": app_id,
                "app_secret": app_secret
            },
            headers={"Content-Type": "application/json"}
        )
        
        if token_response.status_code != 200:
            logger.error(f"获取飞书访问令牌失败: {token_response.text}")
            return NotificationOutput(notification_sent=False)
        
        token_data = token_response.json()
        if token_data.get("code") != 0:
            logger.error(f"获取飞书访问令牌失败: {token_data.get('msg')}")
            return NotificationOutput(notification_sent=False)
        
        access_token = token_data.get("tenant_access_token")
        
        # 2. 调用飞书私信API发送通知
        message_url = "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        request_body = {
            "receive_id": user_id,
            "msg_type": "text",
            "content": json.dumps({"text": notification_text})
        }
        
        message_response = requests.post(
            message_url,
            json=request_body,
            headers=headers
        )
        
        if message_response.status_code != 200:
            logger.error(f"发送通知失败: {message_response.text}")
            return NotificationOutput(notification_sent=False)
        
        message_data = message_response.json()
        if message_data.get("code") != 0:
            logger.error(f"发送通知失败: {message_data.get('msg')}")
            return NotificationOutput(notification_sent=False)
        
        logger.info(f"通知发送成功：用户ID={user_id}")
        
        return NotificationOutput(notification_sent=True)
        
    except Exception as e:
        logger.error(f"发送通知失败: {str(e)}")
        # 通知失败不影响主流程，记录错误但继续执行
        return NotificationOutput(notification_sent=False)