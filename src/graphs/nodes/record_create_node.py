# 多维表格记录创建节点 - 使用飞书多维表格API
import os
import re
import json
import logging
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import RecordCreateInput, RecordCreateOutput

logger = logging.getLogger(__name__)


def parse_table_url(table_url: str) -> tuple:
    """
    解析多维表格URL，提取app_token和table_id
    
    URL格式：https://xxx.feishu.cn/base/{app_token}?table={table_id}
    """
    # 提取app_token
    app_token_match = re.search(r'/base/([^?]+)', table_url)
    if not app_token_match:
        raise Exception(f"无法从URL解析app_token: {table_url}")
    
    app_token = app_token_match.group(1)
    
    # 提取table_id
    table_id_match = re.search(r'table=([^&]+)', table_url)
    if not table_id_match:
        raise Exception(f"无法从URL解析table_id: {table_url}")
    
    table_id = table_id_match.group(1)
    
    return app_token, table_id


def record_create_node(
    state: RecordCreateInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> RecordCreateOutput:
    """
    title: 多维表格记录创建
    desc: 使用飞书多维表格API创建新记录，写入时间戳文本和创建人
    integrations: 飞书多维表格API
    
    字段要求:
    - 时间戳文本: 东八区北京时间文本字符串
    - 创建人: 固定的创建人姓名
    - 附件: 先留空，后续更新
    - 其他字段: 全部留空
    - 不要填写已有"时间戳"字段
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
        
        # 2. 解析多维表格URL
        app_token, table_id = parse_table_url(state.table_url)
        
        # 3. 调用飞书多维表格API创建记录
        create_url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        # 构建记录字段
        fields = {
            "时间戳文本": state.timestamp_text,
            "创建人": state.creator_name,
            "附件": []  # 先留空，后续更新
        }
        
        request_body = {
            "app_table_record": {
                "fields": fields
            }
        }
        
        create_response = requests.post(
            create_url,
            json=request_body,
            headers=headers
        )
        
        if create_response.status_code != 200:
            raise Exception(f"创建多维表格记录失败: {create_response.text}")
        
        create_data = create_response.json()
        if create_data.get("code") != 0:
            raise Exception(f"创建多维表格记录失败: {create_data.get('msg')}")
        
        # 提取record_id
        record_id = create_data.get("data", {}).get("app_table_record", {}).get("record_id", "")
        
        if not record_id:
            raise Exception("创建记录成功但未获取到record_id")
        
        logger.info(f"多维表格记录创建成功：record_id={record_id}")
        
        return RecordCreateOutput(record_id=record_id)
        
    except Exception as e:
        logger.error(f"创建记录失败: {str(e)}")
        raise Exception(f"创建记录失败: {str(e)}")