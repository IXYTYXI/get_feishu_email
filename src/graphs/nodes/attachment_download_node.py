# 附件下载节点 - 使用飞书附件下载API + 对象存储
import os
import json
import base64
import logging
import requests
from typing import List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AttachmentDownloadInput, AttachmentDownloadOutput
from utils.file.file import File
from utils.feishu_config_reader import get_feishu_credentials

try:
    from coze_coding_dev_sdk.s3 import S3SyncStorage
except ImportError:
    S3SyncStorage = None

# 创建logger
logger = logging.getLogger(__name__)


def attachment_download_node(
    state: AttachmentDownloadInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> AttachmentDownloadOutput:
    """
    title: 附件下载
    desc: 通过飞书附件下载API下载简历附件，并上传到对象存储
    integrations: 飞书邮箱API、对象存储
    
    处理流程:
    1. 使用飞书附件下载API下载附件（需要message_id + attachment_id）
    2. 上传到对象存储
    3. 返回附件key、访问URL和文件名
    """
    ctx = runtime.context
    
    # 初始化对象存储客户端
    endpoint_url: str = os.getenv("COZE_BUCKET_ENDPOINT_URL", "")
    bucket_name: str = os.getenv("COZE_BUCKET_NAME", "")
    
    # 如果没有附件ID，返回空
    if not state.attachment_ids or len(state.attachment_ids) == 0:
        logger.info("没有附件ID，跳过下载")
        return AttachmentDownloadOutput(attachment_key="", attachment_url="", attachment_name="简历.pdf")
    
    # 获取飞书凭证
    app_id, app_secret = get_feishu_credentials()
    
    try:
        # 1. 获取tenant_access_token
        token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        token_response = requests.post(
            token_url,
            json={"app_id": app_id, "app_secret": app_secret},
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if token_response.status_code != 200:
            raise Exception(f"获取飞书访问令牌失败: {token_response.text}")
        
        token_data: Dict[str, Any] = token_response.json()
        if token_data.get("code") != 0:
            raise Exception(f"获取飞书访问令牌失败: {token_data.get('msg')}")
        
        access_token: str = token_data.get("tenant_access_token", "")
        
        # 2. 下载第一个PDF附件
        pdf_content: bytes = b""
        real_name: str = "简历.pdf"
        
        for i, att_id in enumerate(state.attachment_ids):
            # 调用飞书附件下载API
            download_url = f"https://open.feishu.cn/open-apis/mail/v1/user_mailboxes/me/messages/{state.message_id}/attachments/{att_id}"
            
            headers = {
                "Authorization": f"Bearer {access_token}",
            }
            
            logger.info(f"正在下载附件: attachment_id={att_id}, message_id={state.message_id}")
            
            download_response = requests.get(download_url, headers=headers, timeout=30)
            
            if download_response.status_code != 200:
                logger.warning(f"下载附件失败: {att_id}, status={download_response.status_code}")
                continue
            
            # 检查响应内容类型
            content_type: str = download_response.headers.get("Content-Type", "")
            
            # 如果返回的是JSON，可能是API错误响应
            if "application/json" in content_type:
                resp_json: Dict[str, Any] = download_response.json()
                if resp_json.get("code") != 0:
                    logger.warning(f"飞书附件API返回错误: {resp_json.get('msg')}")
                    continue
                # 如果data中有download_url，使用该URL下载
                data: Dict[str, Any] = resp_json.get("data", {})
                if "download_url" in data:
                    actual_url: str = data["download_url"]
                    actual_resp = requests.get(actual_url, timeout=30)
                    if actual_resp.status_code == 200:
                        pdf_content = actual_resp.content
                elif "content" in data:
                    # 某些情况下内容可能直接在data中
                    pdf_content = base64.b64decode(data["content"])
            else:
                # 直接返回文件内容
                pdf_content = download_response.content
            
            if pdf_content:
                # 获取文件名
                if i < len(state.attachment_names) and state.attachment_names[i]:
                    real_name = state.attachment_names[i]
                break
        
        if not pdf_content:
            logger.warning("所有附件下载失败")
            return AttachmentDownloadOutput(attachment_key="", attachment_url="", attachment_name=real_name)
        
        # 3. 上传到对象存储
        if not endpoint_url or not bucket_name or S3SyncStorage is None:
            logger.warning("对象存储配置缺失，保存到临时文件")
            # 保存到本地临时文件
            tmp_path = f"/tmp/{state.record_id}_{real_name}"
            with open(tmp_path, "wb") as f:
                f.write(pdf_content)
            logger.info(f"附件保存到本地: {tmp_path}")
            return AttachmentDownloadOutput(attachment_key=tmp_path, attachment_url="", attachment_name=real_name)
        
        storage = S3SyncStorage(
            endpoint_url=endpoint_url,
            access_key="",
            secret_key="",
            bucket_name=bucket_name,
            region="cn-beijing",
        )
        
        # 文件名格式: resumes/{record_id}_resume.pdf
        file_name = f"resumes/{state.record_id}_{real_name}"
        
        attachment_key: str = storage.upload_file(
            file_content=pdf_content,
            file_name=file_name,
            content_type="application/pdf",
        )
        
        # 生成访问URL
        attachment_url: str = storage.generate_presigned_url(
            key=attachment_key,
            expire_time=86400  # 1天有效期
        )
        
        logger.info(f"PDF上传成功，key: {attachment_key}, name: {real_name}")
        
        return AttachmentDownloadOutput(
            attachment_key=attachment_key,
            attachment_url=attachment_url,
            attachment_name=real_name
        )
        
    except requests.exceptions.RequestException as e:
        logger.error(f"下载PDF失败: {str(e)}")
        raise Exception(f"下载PDF失败: {str(e)}")
    except Exception as e:
        logger.error(f"处理附件失败: {str(e)}")
        raise Exception(f"处理附件失败: {str(e)}")
