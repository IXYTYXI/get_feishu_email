# 飞书凭证配置助手
import os
import json
from typing import Optional, Dict

class FeishuCredentialManager:
    """
    飞书应用凭证管理器
    
    支持三种配置方式：
    1. 环境变量（推荐用于生产环境）
    2. 配置文件（推荐用于开发环境）
    3. 集成配置（推荐用于平台集成）
    """
    
    def __init__(self, config_path: str = "config/feishu_credentials.json"):
        self.config_path = config_path
    
    def get_credentials(self) -> Dict[str, str]:
        """
        获取飞书应用凭证
        
        优先级：
        1. 环境变量（FEISHU_APP_ID, FEISHU_APP_SECRET）
        2. 配置文件（config/feishu_credentials.json）
        3. 集成配置（从Supabase等平台获取）
        
        Returns:
            {"app_id": "...", "app_secret": "..."}
        
        Raises:
            Exception: 如果凭证未配置
        """
        # 方式1：从环境变量获取（推荐用于生产环境）
        app_id = os.getenv("FEISHU_APP_ID")
        app_secret = os.getenv("FEISHU_APP_SECRET")
        
        if app_id and app_secret:
            print("✅ 从环境变量获取飞书凭证")
            return {
                "app_id": app_id,
                "app_secret": app_secret
            }
        
        # 方式2：从配置文件获取（推荐用于开发环境）
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                feishu_config = config_data.get("feishu", {})
                app_id = feishu_config.get("app_id")
                app_secret = feishu_config.get("app_secret")
                
                if app_id and app_secret and app_id != "cli_xxxxxxxxxxxxxxxx":
                    print("✅ 从配置文件获取飞书凭证")
                    return {
                        "app_id": app_id,
                        "app_secret": app_secret
                    }
            except Exception as e:
                print(f"❌ 读取配置文件失败: {str(e)}")
        
        # 方式3：从集成配置获取（推荐用于平台集成）
        # TODO: 如果使用Supabase或其他集成平台，可以在这里添加从数据库获取凭证的逻辑
        
        # 如果所有方式都没有获取到凭证，抛出异常
        raise Exception(
            "飞书应用凭证未配置！请选择以下任一方式配置：\n\n"
            "方式1：配置环境变量（推荐用于生产环境）\n"
            "export FEISHU_APP_ID='cli_xxxxxxxxxxxxxxxx'\n"
            "export FEISHU_APP_SECRET='xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'\n\n"
            "方式2：编辑配置文件（推荐用于开发环境）\n"
            "config/feishu_credentials.json\n\n"
            "方式3：集成平台配置\n"
            "在Supabase或其他集成平台的配置中心添加飞书凭证\n\n"
            "参考文档：docs/feishu_config.md"
        )
    
    def set_environment_variables(self, app_id: str, app_secret: str) -> None:
        """
        设置环境变量（用于临时测试）
        
        Args:
            app_id: 飞书应用ID
            app_secret: 飞书应用密钥
        """
        os.environ["FEISHU_APP_ID"] = app_id
        os.environ["FEISHU_APP_SECRET"] = app_secret
        print(f"✅ 已设置环境变量：FEISHU_APP_ID={app_id}")
    
    def save_to_config_file(self, app_id: str, app_secret: str) -> None:
        """
        保存凭证到配置文件
        
        Args:
            app_id: 飞书应用ID
            app_secret: 飞书应用密钥
        """
        config_data = {
            "feishu": {
                "app_id": app_id,
                "app_secret": app_secret,
                "description": "飞书应用凭证配置",
                "note": "请勿将此文件提交到版本控制系统"
            },
            "environment": "development",
            "created_at": "2026-06-05",
            "last_updated": "2026-06-05"
        }
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 已保存凭证到配置文件：{self.config_path}")
    
    def validate_credentials(self, app_id: str, app_secret: str) -> bool:
        """
        验证飞书应用凭证是否有效
        
        Args:
            app_id: 飞书应用ID
            app_secret: 飞书应用密钥
        
        Returns:
            bool: 凭证是否有效
        """
        import requests
        
        try:
            # 尝试获取tenant_access_token来验证凭证
            token_url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
            response = requests.post(
                token_url,
                json={
                    "app_id": app_id,
                    "app_secret": app_secret
                },
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("code") == 0:
                    print("✅ 飞书应用凭证验证成功")
                    return True
                else:
                    print(f"❌ 飞书应用凭证验证失败: {data.get('msg')}")
                    return False
            else:
                print(f"❌ 验证请求失败: HTTP {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 验证过程出错: {str(e)}")
            return False


# 使用示例
if __name__ == "__main__":
    manager = FeishuCredentialManager()
    
    # 示例1：从配置文件获取凭证
    try:
        credentials = manager.get_credentials()
        print(f"获取到的凭证：{credentials['app_id']}")
    except Exception as e:
        print(str(e))
    
    # 示例2：设置环境变量（临时测试）
    # manager.set_environment_variables("cli_xxxxx", "xxxxx")
    
    # 示例3：保存到配置文件
    # manager.save_to_config_file("cli_xxxxx", "xxxxx")
    
    # 示例4：验证凭证
    # is_valid = manager.validate_credentials("cli_xxxxx", "xxxxx")