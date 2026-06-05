# 邮件解析节点 - 使用飞书邮箱API
import os
import json
import logging
from typing import List, Any, Dict
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import EmailParseInput, EmailParseOutput
from utils.file.file import File

logger = logging.getLogger(__name__)


def email_parse_node(
    state: EmailParseInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> EmailParseOutput:
    """
    title: 邮件解析
    desc: 使用飞书邮箱API解析邮件内容，提取发件人、主题、正文和附件信息
    integrations: 飞书邮箱API
    """
    ctx = runtime.context
    
    # 使用凭证管理器获取飞书应用凭证
    from utils.feishu_credential_manager import FeishuCredentialManager
    
    manager = FeishuCredentialManager(config_path="assets/feishu_credentials.json")
    try:
        credentials = manager.get_credentials()
        app_id = credentials["app_id"]
        app_secret = credentials["app_secret"]
        logger.info("✅ 成功获取飞书应用凭证")
    except Exception as e:
        logger.error(f"❌ 获取飞书凭证失败: {str(e)}")
        raise Exception(
            "飞书应用凭证配置失败！请检查配置文件 assets/feishu_credentials.json\n"
            f"错误详情: {str(e)}\n"
            "参考文档：docs/feishu_config.md"
        )
    
    try:
        # 使用飞书HTTP API获取邮件详情
        import requests
        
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
            raise Exception(f"获取飞书访问令牌失败: {token_response.text}")
        
        token_data = token_response.json()
        if token_data.get("code") != 0:
            raise Exception(f"获取飞书访问令牌失败: {token_data.get('msg')}")
        
        access_token = token_data.get("tenant_access_token")
        
        # 2. 调用飞书邮箱API获取邮件详情
        # 正确的API路径：user_mailboxes/{user_mailbox_id}/messages/{message_id}
        # user_mailbox_id 可以使用 "me" 代表当前调用接口的用户
        # format 参数：full（获取完整邮件信息，包括标签、文件夹、主题、收发件人、纯文本、HTML等）
        mail_url = f"https://open.feishu.cn/open-apis/mail/v1/user_mailboxes/me/messages/{state.message_id}"
        
        # 添加查询参数 format=full 获取完整邮件信息
        params = {
            "format": "full"
        }
        
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        mail_response = requests.get(mail_url, headers=headers, params=params)
        
        if mail_response.status_code != 200:
            raise Exception(f"获取邮件详情失败: {mail_response.text}")
        
        mail_data = mail_response.json()
        if mail_data.get("code") != 0:
            raise Exception(f"获取邮件详情失败: {mail_data.get('msg')}")
        
        # 3. 解析邮件内容
        message_data = mail_data.get("data", {}).get("message", {})
        
        # 提取发件人信息
        sender_info = message_data.get("sender", {})
        sender_email = sender_info.get("email", "")
        sender_name = sender_info.get("name", "")
        
        # 提取邮件主题和正文
        email_subject = message_data.get("subject", "")
        email_content = ""
        
        # 提取邮件正文（可能是HTML或纯文本）
        if "body" in message_data:
            email_content = message_data.get("body", {}).get("content", "")
        
        # 提取附件信息
        attachments: List[File] = []
        
        if "attachments" in message_data:
            for attachment_data in message_data.get("attachments", []):
                # 获取附件下载URL
                file_url = attachment_data.get("download_url", "")
                if file_url:
                    file = File(
                        url=file_url,
                        file_type="document"
                    )
                    attachments.append(file)
        
        logger.info(f"邮件解析成功：发件人={sender_email}, 主题={email_subject}, 附件数量={len(attachments)}")
        
        return EmailParseOutput(
            sender_email=sender_email,
            sender_name=sender_name,
            email_subject=email_subject,
            email_content=email_content,
            attachments=attachments
        )
        
    except Exception as e:
        logger.error(f"邮件解析失败: {str(e)}")
        raise Exception(f"邮件解析失败: {str(e)}")