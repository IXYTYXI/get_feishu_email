# 附件更新节点 - 使用飞书多维表格API和飞书文件存储API
import os
import re
import json
import logging
import requests
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AttachmentUpdateInput, AttachmentUpdateOutput
from utils.feishu_config_reader import get_feishu_credentials, get_table_url
from coze_coding_dev_sdk.s3 import S3SyncStorage

logger = logging.getLogger(__name__)


def _parse_table_url(table_url: str):
    """解析多维表格URL，提取app_token和table_id"""
    app_token_match = re.search(r'/base/([^?]+)', table_url)
    if not app_token_match:
        raise Exception(f"无法从URL解析app_token: {table_url}")
    app_token = app_token_match.group(1)
    table_id_match = re.search(r'table=([^&]+)', table_url)
    if not table_id_match:
        raise Exception(f"无法从URL解析table_id: {table_url}")
    table_id = table_id_match.group(1)
    return app_token, table_id


def attachment_update_node(
    state: AttachmentUpdateInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> AttachmentUpdateOutput:
    """
    title: 附件更新
    desc: 使用飞书多维表格API更新记录的附件字段，先上传到飞书文件存储（表格URL从配置文件读取）
    integrations: 飞书多维表格API, 飞书文件存储API
    
    注意：飞书多维表格的附件需要先上传到飞书文件存储，获取file_token
    """
    ctx = runtime.context
    
    # 如果没有附件key，跳过更新
    if not state.attachment_key:
        logger.info("没有附件需要更新")
        return AttachmentUpdateOutput(updated=False, success=True)
    
    # 从配置文件读取飞书凭证和表格URL
    app_id, app_secret = get_feishu_credentials()
    table_url = get_table_url()
    
    logger.info(f"读取配置：表格URL={table_url}")
    
    try:
        # 1. 获取tenant_access_token
        token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        token_response = requests.post(
            token_url,
            json={
                "app_id": app_id,
                "app_secret": app_secret
            },
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if token_response.status_code != 200:
            raise Exception(f"获取飞书访问令牌失败: {token_response.text}")
        
        token_data: Dict[str, Any] = token_response.json()
        if token_data.get("code") != 0:
            raise Exception(f"获取飞书访问令牌失败: {token_data.get('msg')}")
        
        access_token: str = token_data.get("tenant_access_token", "")
        
        # 2. 从对象存储下载附件内容
        endpoint_url = os.getenv("COZE_BUCKET_ENDPOINT_URL")
        bucket_name = os.getenv("COZE_BUCKET_NAME")
        
        if not endpoint_url or not bucket_name:
            raise Exception("对象存储配置缺失，请检查环境变量 COZE_BUCKET_ENDPOINT_URL 和 COZE_BUCKET_NAME")
        
        storage = S3SyncStorage(
            endpoint_url=endpoint_url,
            access_key="",
            secret_key="",
            bucket_name=bucket_name,
            region="cn-beijing",
        )
        
        attachment_content: bytes = storage.read_file(file_key=state.attachment_key)
        
        # 3. 上传附件到飞书文件存储
        upload_url = "https://open.feishu.cn/open-apis/drive/v1/files/upload_all"
        headers_upload = {
            "Authorization": f"Bearer {access_token}"
        }
        
        app_token, table_id = _parse_table_url(table_url)
        
        # 构建上传请求（需要multipart/form-data）
        upload_response = requests.post(
            upload_url,
            headers=headers_upload,
            data={
                "file_name": "简历.pdf",
                "parent_type": "bitable_file",  # 多维表格文件
                "parent_id": app_token,
            },
            files={
                "file": ("简历.pdf", attachment_content, "application/pdf")
            },
            timeout=30
        )
        
        if upload_response.status_code != 200:
            logger.error(f"上传附件到飞书失败: {upload_response.text}")
            # 附件上传失败不影响主流程
            return AttachmentUpdateOutput(updated=False, success=True)
        
        upload_data: Dict[str, Any] = upload_response.json()
        if upload_data.get("code") != 0:
            logger.error(f"上传附件到飞书失败: {upload_data.get('msg')}")
            return AttachmentUpdateOutput(updated=False, success=True)
        
        # 提取file_token
        feishu_file_token: str = upload_data.get("data", {}).get("file_token", "")
        
        if not feishu_file_token:
            logger.error("上传附件成功但未获取到file_token")
            return AttachmentUpdateOutput(updated=False, success=True)
        
        # 4. 更新多维表格记录的附件字段
        update_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records/{state.record_id}"
        headers_update = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        # 构建附件字段
        attachment_field: List[Dict[str, str]] = [{
            "file_token": feishu_file_token,
            "name": "简历.pdf",
            "type": "file"
        }]
        
        request_body: Dict[str, Any] = {
            "fields": {
                "附件": attachment_field
            }
        }
        
        update_response = requests.put(
            update_url,
            json=request_body,
            headers=headers_update,
            timeout=10
        )
        
        if update_response.status_code != 200:
            logger.error(f"更新附件字段失败: {update_response.text}")
            return AttachmentUpdateOutput(updated=False, success=True)
        
        update_data: Dict[str, Any] = update_response.json()
        if update_data.get("code") != 0:
            logger.error(f"更新附件字段失败: {update_data.get('msg')}")
            return AttachmentUpdateOutput(updated=False, success=True)
        
        logger.info(f"✅ 附件更新成功：record_id={state.record_id}, file_token={feishu_file_token}")
        
        return AttachmentUpdateOutput(updated=True, success=True)
        
    except Exception as e:
        logger.error(f"附件更新失败: {str(e)}")
        # 附件更新失败不影响主流程
        return AttachmentUpdateOutput(updated=False, success=True)
