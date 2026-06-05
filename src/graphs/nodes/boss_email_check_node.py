# BOSS邮件判断节点
import os
import json
import logging
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import BossEmailCheckInput, BossEmailCheckOutput

# 创建logger
logger = logging.getLogger(__name__)


def boss_email_check_node(
    state: BossEmailCheckInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> BossEmailCheckOutput:
    """
    title: BOSS邮件判断
    desc: 判断邮件是否为BOSS直聘发来的简历通知邮件
    integrations: 无
    
    判断规则:
    - 发件人包含 cv@service.bosszhipin.com
    - 或发件人域名包含 bosszhipin.com
    """
    ctx = runtime.context
    
    # 判断是否为BOSS直聘邮件
    sender_email = state.sender_email.lower()
    is_boss_email = False
    
    # 检查发件人邮箱
    if "cv@service.bosszhipin.com" in sender_email:
        is_boss_email = True
    elif "bosszhipin.com" in sender_email:
        is_boss_email = True
    
    logger.info(f"邮件发件人: {sender_email}, 是否为BOSS邮件: {is_boss_email}")
    
    return BossEmailCheckOutput(is_boss_email=is_boss_email)