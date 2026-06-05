"""
飞书工作流配置读取工具
从 assets/feishu_credentials.json 读取凭证和表格配置
"""

import os
import json
import re
from typing import Optional, Dict, Any, Tuple

def load_workflow_config() -> Dict[str, Any]:
    """读取工作流配置"""
    config_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
        "assets/feishu_credentials.json"
    )
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config_data: Dict[str, Any] = json.load(f)
    
    feishu_config: Dict[str, str] = config_data.get("feishu", {})
    workflow_config: Dict[str, str] = config_data.get("workflow_config", {})
    
    return {
        "app_id": feishu_config.get("app_id"),
        "app_secret": feishu_config.get("app_secret"),
        "table_url": workflow_config.get("table_url")
    }


def get_feishu_credentials() -> tuple:
    """获取飞书应用凭证"""
    config = load_workflow_config()
    app_id: Optional[str] = config.get("app_id")
    app_secret: Optional[str] = config.get("app_secret")
    
    if not app_id or not app_secret:
        raise Exception("缺少飞书应用凭证，请检查 assets/feishu_credentials.json")
    
    return app_id, app_secret


def get_table_url() -> str:
    """获取多维表格URL"""
    config = load_workflow_config()
    table_url: Optional[str] = config.get("table_url")
    
    if not table_url:
        raise Exception("缺少多维表格URL，请在 assets/feishu_credentials.json 中配置 workflow_config.table_url")
    
    return table_url


def parse_table_url(table_url: str) -> Tuple[str, str]:
    """解析多维表格URL，提取app_token和table_id
    
    URL格式：https://xxx.feishu.cn/base/{app_token}?table={table_id}
    
    Returns:
        (app_token, table_id)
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


def get_table_app_token() -> str:
    """获取多维表格的app_token"""
    table_url = get_table_url()
    app_token, _ = parse_table_url(table_url)
    return app_token


def get_table_id() -> str:
    """获取多维表格的table_id"""
    table_url = get_table_url()
    _, table_id = parse_table_url(table_url)
    return table_id


def validate_config() -> bool:
    """验证配置完整性"""
    try:
        config = load_workflow_config()
        
        # 检查必填项
        if not config.get("app_id"):
            print("❌ 缺少 app_id")
            return False
        if not config.get("app_secret"):
            print("❌ 缺少 app_secret")
            return False
        if not config.get("table_url"):
            print("❌ 缺少 table_url（多维表格URL）")
            return False
        
        print("✅ 配置验证通过")
        return True
        
    except Exception as e:
        print(f"❌ 配置验证失败: {e}")
        return False


if __name__ == "__main__":
    # 测试配置读取
    print("=" * 50)
    print("飞书工作流配置验证")
    print("=" * 50)
    
    validate_config()
    
    try:
        config = load_workflow_config()
        print("\n当前配置：")
        print(f"  App ID: {config['app_id'][:10]}...")
        print(f"  多维表格URL: {config['table_url']}")
        print("\n注意：创建人姓名和通知用户ID将从触发用户动态获取")
    except Exception as e:
        print(f"\n错误: {e}")