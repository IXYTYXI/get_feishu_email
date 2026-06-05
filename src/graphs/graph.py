# 飞书机器人消息处理工作流
import os
import json
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from graphs.state import (
    GlobalState,
    BotMessageInput,
    BotMessageOutput
)

# 导入节点函数
from graphs.nodes.bot_message_handler_node import bot_message_handler_node


# 创建机器人消息处理工作流
# 输入：用户发送给机器人的消息
# 输出：回复消息
bot_builder = StateGraph(GlobalState, input_schema=BotMessageInput, output_schema=BotMessageOutput)

# 添加节点
bot_builder.add_node("message_handler", bot_message_handler_node)

# 设置入口点
bot_builder.set_entry_point("message_handler")

# 直接结束
bot_builder.add_edge("message_handler", END)

# 编译机器人工作流
bot_graph = bot_builder.compile()


# ============================================
# 主工作流：BOSS简历邮件自动入库
# ============================================

from graphs.state import (
    EmailParseInput,
    EmailParseOutput,
    UserInfoInput,
    UserInfoOutput,
    BossEmailCheckInput,
    BossEmailCheckOutput,
    TimestampGenerateInput,
    TimestampGenerateOutput,
    RecordCreateInput,
    RecordCreateOutput,
    AttachmentDownloadInput,
    AttachmentDownloadOutput,
    AttachmentUpdateInput,
    AttachmentUpdateOutput,
    NotificationInput,
    NotificationOutput,
    ShouldProcessResumeInput,
    GraphInput,
    GraphOutput
)

# 导入节点函数
from graphs.nodes.email_parse_node import email_parse_node
from graphs.nodes.get_user_info_node import get_user_info_node
from graphs.nodes.boss_email_check_node import boss_email_check_node
from graphs.nodes.timestamp_generate_node import timestamp_generate_node
from graphs.nodes.record_create_node import record_create_node
from graphs.nodes.attachment_download_node import attachment_download_node
from graphs.nodes.attachment_update_node import attachment_update_node
from graphs.nodes.notification_node import notification_node


# 条件分支函数: 判断是否为BOSS邮件
def should_process_resume(state: ShouldProcessResumeInput) -> str:
    """
    title: 是否处理简历
    desc: 根据邮件是否为BOSS直聘简历通知决定后续流程
    
    返回值:
    - "处理简历": 是BOSS邮件，继续处理（获取用户信息）
    - "结束": 不是BOSS邮件，结束流程
    """
    if state.is_boss_email:
        return "处理简历"
    else:
        return "结束"


# 创建主工作流
# 输入：message_id（邮件ID） + user_id（触发用户ID）
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点
builder.add_node("email_parse", email_parse_node)
builder.add_node("get_user_info", get_user_info_node)
builder.add_node("boss_email_check", boss_email_check_node)
builder.add_node("timestamp_generate", timestamp_generate_node)
builder.add_node("record_create", record_create_node)
builder.add_node("attachment_download", attachment_download_node)
builder.add_node("attachment_update", attachment_update_node)
builder.add_node("notification", notification_node)

# 设置入口点
builder.set_entry_point("email_parse")

# 流程设计：
# 1. 邮件解析 -> BOSS邮件判断
# 2. BOSS邮件判断（条件分支）：
#    - "处理简历" -> 获取用户信息 -> 生成时间戳 -> 创建记录 -> ...
#    - "结束" -> END

builder.add_edge("email_parse", "boss_email_check")

builder.add_conditional_edges(
    source="boss_email_check",
    path=should_process_resume,
    path_map={
        "处理简历": "get_user_info",
        "结束": END
    }
)

builder.add_edge("get_user_info", "timestamp_generate")
builder.add_edge("timestamp_generate", "record_create")
builder.add_edge("record_create", "attachment_download")
builder.add_edge("attachment_download", "attachment_update")
builder.add_edge("attachment_update", "notification")
builder.add_edge("notification", END)

# 编译主工作流
main_graph = builder.compile()