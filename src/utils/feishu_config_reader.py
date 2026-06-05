"""
飞书工作流配置读取工具
从 assets/feishu_credentials.json 读取凭证和工作流配置
"""

import os
import json
from typing import Optional, Dict, Any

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
        "table_url": workflow_config.get("table_url"),
        "creator_name": workflow_config.get("creator_name"),
        "notification_user_id": workflow_config.get("notification_user_id")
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


def get_creator_name() -> str:
    """获取创建人姓名"""
    config = load_workflow_config()
    creator_name: Optional[str] = config.get("creator_name")
    
    if not creator_name:
        raise Exception("缺少创建人姓名，请在 assets/feishu_credentials.json 中配置 workflow_config.creator_name")
    
    return creator_name


def get_notification_user_id() -> Optional[str]:
    """获取通知接收用户ID"""
    config = load_workflow_config()
    return config.get("notification_user_id")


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
        if not config.get("creator_name"):
            print("❌ 缺少 creator_name（创建人姓名）")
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
        print(f"  创建人: {config['creator_name']}")
        print(f"  通知用户ID: {config['notification_user_id'] or '未配置'}")
    except Exception as e:
        print(f"\n错误: {e}")