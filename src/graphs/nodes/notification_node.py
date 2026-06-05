# 飞书私信通知节点 - 需要飞书私信API集成
import os
import json
import logging
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import NotificationInput, NotificationOutput

# 创建logger
logger = logging.getLogger(__name__)


def notification_node(
    state: NotificationInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> NotificationOutput:
    """
    title: 飞书私信通知
    desc: 通过飞书私信通知用户简历入库结果
    integrations: 飞书私信API
    
    TODO: 需要飞书私信API集成
    当前为占位实现，实际使用时需要:
    1. 调用飞书私信API发送通知
    2. 发送格式化的入库结果通知
    
    需要的飞书API:
    - im.v1.message.create - 发送私信
    
    通知内容格式:
    ✅ 简历已自动入库
    
    创建人：{创建人姓名}
    时间戳文本：{时间戳}
    附件：简历.pdf
    """
    ctx = runtime.context
    
    # 构建通知消息
    if state.success:
        notification_text = f"""✅ 简历已自动入库

创建人：{state.creator_name}
时间戳文本：{state.timestamp_text}
附件：简历.pdf"""
    else:
        notification_text = f"""❌ 简历入库失败

请检查系统日志或联系管理员。"""
    
    logger.info(f"准备发送通知: {notification_text}")
    
    # TODO: 实际实现时需要调用飞书私信API
    # 示例代码结构:
    # try:
    #     from feishu_api import MessageClient
    #     message_client = MessageClient()
    #     
    #     # 发送私信通知
    #     # 需要获取当前用户的open_id
    #     user_open_id = ctx.user_id  # 从context获取用户ID
    #     
    #     result = message_client.send_message(
    #         receive_id_type="open_id",
    #         receive_id=user_open_id,
    #         msg_type="text",
    #         content={"text": notification_text}
    #     )
    #     
    #     return NotificationOutput(notification_sent=True)
    # except Exception as e:
    #     ctx.logger.error(f"发送通知失败: {str(e)}")
    #     # 通知失败不影响主流程，记录错误但继续执行
    #     return NotificationOutput(notification_sent=False)
    
    # 占位返回 - 实际使用时替换为真实API调用
    return NotificationOutput(notification_sent=True)