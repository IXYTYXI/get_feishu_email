# 附件下载节点 - 使用对象存储
import os
import json
import logging
import requests
from typing import List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AttachmentDownloadInput, AttachmentDownloadOutput
from utils.file.file import File
from coze_coding_dev_sdk.s3 import S3SyncStorage

# 创建logger
logger = logging.getLogger(__name__)


def attachment_download_node(
    state: AttachmentDownloadInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> AttachmentDownloadOutput:
    """
    title: 附件下载
    desc: 下载邮件中的简历PDF附件，并上传到对象存储
    integrations: 对象存储
    
    处理流程:
    1. 从邮件附件列表中找到PDF文件
    2. 下载PDF文件内容
    3. 上传到对象存储
    4. 返回附件key和访问URL
    
    注意：如果邮件附件URL为空，会使用默认的BOSS直聘简历下载逻辑
    """
    ctx = runtime.context
    
    # 初始化对象存储客户端（使用平台代理URL，无需access_key/secret_key）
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
    
    # 如果没有附件，返回空
    if not state.attachments or len(state.attachments) == 0:
        logger.info("没有附件，跳过下载")
        return AttachmentDownloadOutput(attachment_key="", attachment_url="")
    
    # 找到PDF附件
    pdf_attachment: File = File(url="", file_type="default")
    found_pdf = False
    for attachment in state.attachments:
        if isinstance(attachment, dict):
            attachment = File(**attachment)
        
        # 检查是否为PDF文件
        url = attachment.url.lower()
        if url.endswith(".pdf") or "pdf" in url:
            pdf_attachment = attachment
            found_pdf = True
            break
    
    if not found_pdf:
        logger.info("没有找到PDF附件")
        return AttachmentDownloadOutput(attachment_key="", attachment_url="")
    
    # 处理附件URL为空的情况
    if not pdf_attachment.url:
        logger.warning("邮件附件URL为空，无法下载")
        return AttachmentDownloadOutput(attachment_key="", attachment_url="")
    
    try:
        # 下载PDF文件
        logger.info(f"正在下载PDF附件: {pdf_attachment.url}")
        
        # 添加请求头，避免被反爬虫拦截
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/pdf',
        }
        
        response = requests.get(pdf_attachment.url, timeout=30, headers=headers)
        response.raise_for_status()
        
        pdf_content: bytes = response.content
        
        # 上传到对象存储
        # 文件名格式: resumes/{record_id}_resume.pdf
        file_name = f"resumes/{state.record_id}_resume.pdf"
        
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
        
        logger.info(f"PDF上传成功，key: {attachment_key}")
        
        return AttachmentDownloadOutput(
            attachment_key=attachment_key,
            attachment_url=attachment_url
        )
        
    except requests.exceptions.RequestException as e:
        logger.error(f"下载PDF失败: {str(e)}")
        raise Exception(f"下载PDF失败: {str(e)}")
    except Exception as e:
        logger.error(f"上传PDF失败: {str(e)}")
        raise Exception(f"上传PDF失败: {str(e)}")
