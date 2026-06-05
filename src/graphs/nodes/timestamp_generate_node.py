# 北京时间生成节点 - 精确到毫秒
import os
import json
import logging
from datetime import datetime, timezone, timedelta
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import TimestampGenerateInput, TimestampGenerateOutput

# 创建logger
logger = logging.getLogger(__name__)


def timestamp_generate_node(
    state: TimestampGenerateInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> TimestampGenerateOutput:
    """
    title: 北京时间生成
    desc: 生成当前东八区北京时间，精确到毫秒，格式为 YYYY-MM-DD HH:mm:ss.SSS GMT+08:00
    integrations: 无
    
    时间格式要求:
    - 使用东八区北京时间(UTC+8)
    - 精确到毫秒(.SSS)
    - 格式: YYYY-MM-DD HH:mm:ss.SSS GMT+08:00
    - 作为文本字符串，不使用13位毫秒时间戳
    """
    ctx = runtime.context
    
    # 获取当前UTC时间
    utc_now = datetime.now(timezone.utc)
    
    # 转换为东八区时间(UTC+8)
    beijing_timezone = timezone(timedelta(hours=8))
    beijing_now = utc_now.astimezone(beijing_timezone)
    
    # 格式化为字符串，精确到毫秒
    # 格式: YYYY-MM-DD HH:mm:ss.SSS GMT+08:00
    timestamp_text = beijing_now.strftime("%Y-%m-%d %H:%M:%S.") + \
                     f"{beijing_now.microsecond // 1000:03d} GMT+08:00"
    
    logger.info(f"生成北京时间: {timestamp_text}")
    
    return TimestampGenerateOutput(timestamp_text=timestamp_text)