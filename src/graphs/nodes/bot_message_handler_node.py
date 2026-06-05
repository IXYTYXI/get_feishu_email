# 飞书机器人消息处理节点 - 处理用户指令
import os
import json
import logging
import re
from typing import Dict, Any
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from pydantic import BaseModel, Field
from utils.feishu_listener_manager import listener_manager
from utils.feishu_config_reader import get_feishu_credentials

logger = logging.getLogger(__name__)


class BotMessageInput(BaseModel):
    """机器人消息处理节点的输入"""
    message_type: str = Field(..., description="消息类型：text/card")
    message_content: str = Field(..., description="消息内容")
    user_id: str = Field(..., description="发送消息的用户ID")
    open_id: str = Field(default="", description="用户的open_id")


class BotMessageOutput(BaseModel):
    """机器人消息处理节点的输出"""
    reply_message: str = Field(..., description="回复给用户的消息")
    action_taken: str = Field(default="", description="执行的动作")
    success: bool = Field(default=True, description="是否处理成功")


def bot_message_handler_node(
    state: BotMessageInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> BotMessageOutput:
    """
    title: 飞书机器人消息处理
    desc: 处理用户发送给飞书机器人的消息，支持启动/停止监听和状态查询
    integrations: 飞书私信API
    
    支持的指令：
    - 启动监听 / 开始监听 / start：启动BOSS简历邮件监听
    - 停止监听 / 停止 / stop：停止监听
    - 状态 / status：查询当前监听状态
    - 帮助 / help：获取使用帮助
    """
    ctx = runtime.context
    
    message_content = state.message_content.strip().lower()
    user_id = state.user_id
    
    logger.info(f"收到机器人消息：用户={user_id}, 内容={message_content}")
    
    # 解析用户指令
    try:
        # 启动监听指令
        if message_content in ["启动监听", "开始监听", "start", "启动", "开始"]:
            result = listener_manager.start_listener()
            return BotMessageOutput(
                reply_message=result["message"],
                action_taken="start_listener",
                success=result["success"]
            )
        
        # 停止监听指令
        elif message_content in ["停止监听", "停止", "stop", "结束"]:
            result = listener_manager.stop_listener()
            return BotMessageOutput(
                reply_message=result["message"],
                action_taken="stop_listener",
                success=result["success"]
            )
        
        # 状态查询指令
        elif message_content in ["状态", "status", "查询状态", "当前状态"]:
            result = listener_manager.get_status()
            return BotMessageOutput(
                reply_message=result["message"],
                action_taken="get_status",
                success=result["success"]
            )
        
        # 帮助指令
        elif message_content in ["帮助", "help", "使用说明", "说明"]:
            help_text = """📖 BOSS简历邮件自动入库 - 使用说明

📌 可用指令：
• 启动监听 / start - 开始监听BOSS简历邮件
• 停止监听 / stop - 停止监听
• 状态 / status - 查询当前状态
• 帮助 / help - 显示使用说明

💡 使用流程：
1. 发送"启动监听"开始监听
2. 系统自动处理BOSS简历邮件
3. 处理完成后收到私信通知

🔗 多维表格：查看处理结果"""
            return BotMessageOutput(
                reply_message=help_text,
                action_taken="show_help",
                success=True
            )
        
        # 未知指令
        else:
            return BotMessageOutput(
                reply_message=f"收到消息：{state.message_content}\n\n发送'帮助'获取使用说明",
                action_taken="unknown",
                success=True
            )
            
    except Exception as e:
        logger.error(f"处理消息失败: {e}")
        return BotMessageOutput(
            reply_message=f"处理失败：{str(e)}\n请发送'帮助'获取使用说明",
            action_taken="error",
            success=False
        )