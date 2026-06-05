# 用户信息获取节点 - 从飞书API获取触发用户的姓名
import os
import json
import logging
import requests
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from pydantic import BaseModel, Field
from utils.feishu_config_reader import get_feishu_credentials

logger = logging.getLogger(__name__)


class UserInfoInput(BaseModel):
    """用户信息获取节点的输入"""
    user_id: str = Field(..., description="触发工作流的飞书用户ID")


class UserInfoOutput(BaseModel):
    """用户信息获取节点的输出"""
    creator_name: str = Field(..., description="用户姓名（作为创建人）")


def get_user_info_node(
    state: UserInfoInput, 
    config: RunnableConfig, 
    runtime: Runtime[Context]
) -> UserInfoOutput:
    """
    title: 用户信息获取
    desc: 通过飞书API获取触发用户的姓名，用于作为多维表格记录的创建人
    integrations: 飞书用户API
    
    流程:
    1. 获取 tenant_access_token
    2. 调用飞书用户信息API获取用户姓名
    3. 返回用户姓名作为创建人
    """
    ctx = runtime.context
    
    # 从配置文件读取飞书凭证
    app_id, app_secret = get_feishu_credentials()
    
    logger.info(f"获取用户信息：user_id={state.user_id}")
    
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
        
        # 2. 获取用户信息
        user_url = f"https://open.feishu.cn/open-apis/user/v3/users/{state.user_id}"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        user_response = requests.get(
            user_url,
            headers=headers,
            timeout=10
        )
        
        if user_response.status_code != 200:
            logger.warning(f"获取用户信息失败: {user_response.text}")
            # 如果获取失败，使用用户ID作为创建人姓名
            return UserInfoOutput(creator_name=state.user_id)
        
        user_data: Dict[str, Any] = user_response.json()
        if user_data.get("code") != 0:
            logger.warning(f"获取用户信息失败: {user_data.get('msg')}")
            return UserInfoOutput(creator_name=state.user_id)
        
        # 3. 提取用户姓名
        user_info: Dict[str, Any] = user_data.get("data", {}).get("user", {})
        creator_name: str = user_info.get("name", state.user_id)
        
        logger.info(f"✅ 获取用户姓名成功：{creator_name}")
        
        return UserInfoOutput(creator_name=creator_name)
        
    except Exception as e:
        logger.error(f"获取用户信息失败: {str(e)}")
        # 获取失败时，使用用户ID作为创建人姓名
        return UserInfoOutput(creator_name=state.user_id)