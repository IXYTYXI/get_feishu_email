# BOSS简历邮件自动入库工作流主图编排
import os
import json
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    EmailParseInput,
    EmailParseOutput,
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
    ShouldProcessResumeInput
)

# 导入节点函数
from graphs.nodes.email_parse_node import email_parse_node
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
    - "处理简历": 是BOSS邮件，继续处理
    - "结束": 不是BOSS邮件，结束流程
    """
    if state.is_boss_email:
        return "处理简历"
    else:
        return "结束"


# 创建主图（简化输入：只需要message_id，其他参数从配置文件读取）
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点
builder.add_node("email_parse", email_parse_node)
builder.add_node("boss_email_check", boss_email_check_node)
builder.add_node("timestamp_generate", timestamp_generate_node)
builder.add_node("record_create", record_create_node)
builder.add_node("attachment_download", attachment_download_node)
builder.add_node("attachment_update", attachment_update_node)
builder.add_node("notification", notification_node)

# 设置入口点
builder.set_entry_point("email_parse")

# 添加边和条件分支

# 邮件解析 -> BOSS邮件判断
builder.add_edge("email_parse", "boss_email_check")

# BOSS邮件判断 -> 条件分支
builder.add_conditional_edges(
    source="boss_email_check",
    path=should_process_resume,
    path_map={
        "处理简历": "timestamp_generate",
        "结束": END
    }
)

# 时间戳生成 -> 记录创建
builder.add_edge("timestamp_generate", "record_create")

# 记录创建 -> 附件下载
builder.add_edge("record_create", "attachment_download")

# 附件下载 -> 附件更新
builder.add_edge("attachment_download", "attachment_update")

# 附件更新 -> 通知
builder.add_edge("attachment_update", "notification")

# 通知 -> 结束
builder.add_edge("notification", END)

# 编译图
main_graph = builder.compile()