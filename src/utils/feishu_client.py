# 飞书客户端初始化
import os
import logging
from lark_oapi import Client, LogLevel

logger = logging.getLogger(__name__)

def get_feishu_client() -> Client:
    """
    初始化飞书客户端
    
    需要在环境变量中配置：
    - FEISHU_APP_ID: 应用ID
    - FEISHU_APP_SECRET: 应用密钥
    
    Returns:
        Client: 飞书客户端实例
    """
    app_id = os.getenv("FEISHU_APP_ID")
    app_secret = os.getenv("FEISHU_APP_SECRET")
    
    if not app_id or not app_secret:
        raise ValueError("缺少飞书应用配置：FEISHU_APP_ID 或 FEISHU_APP_SECRET")
    
    # 创建飞书客户端
    client = Client.builder() \
        .app_id(app_id) \
        .app_secret(app_secret) \
        .log_level(LogLevel.ERROR) \
        .build()
    
    logger.info(f"飞书客户端初始化成功，App ID: {app_id}")
    
    return client


def parse_table_url(table_url: str) -> tuple[str, str]:
    """
    解析多维表格URL，提取app_token和table_id
    
    URL格式示例：
    https://xxx.feishu.cn/base/xxx?table=xxx
    
    Args:
        table_url: 多维表格URL
    
    Returns:
        tuple: (app_token, table_id)
    """
    # 解析URL
    # 示例：https://xxx.feishu.cn/base/bascnXXXXXX?table=tblXXXXXX
    import re
    
    # 提取app_token (base后面的部分)
    app_token_match = re.search(r'/base/([^?]+)', table_url)
    if not app_token_match:
        raise ValueError(f"无法从URL中提取app_token: {table_url}")
    
    app_token = app_token_match.group(1)
    
    # 提取table_id (table=后面的部分)
    table_id_match = re.search(r'table=([^&]+)', table_url)
    if not table_id_match:
        raise ValueError(f"无法从URL中提取table_id: {table_url}")
    
    table_id = table_id_match.group(1)
    
    logger.info(f"解析表格URL成功：app_token={app_token}, table_id={table_id}")
    
    return app_token, table_id