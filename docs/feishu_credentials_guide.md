# 飞书凭证配置指南

## 📍 凭证维护位置

飞书应用凭证可以在以下位置维护，请根据您的使用场景选择最适合的方式：

---

## 🔐 方式一：环境变量（推荐用于生产环境）

### 适用场景
- 生产环境部署
- Docker容器部署
- Kubernetes部署
- CI/CD流程

### 配置方法

#### 临时设置（用于测试）
```bash
export FEISHU_APP_ID="cli_xxxxxxxxxxxxxxxx"
export FEISHU_APP_SECRET="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

#### 永久设置（写入shell配置文件）
```bash
# 编辑 ~/.bashrc 或 ~/.zshrc
echo 'export FEISHU_APP_ID="cli_xxxxxxxxxxxxxxxx"' >> ~/.bashrc
echo 'export FEISHU_APP_SECRET="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"' >> ~/.bashrc

# 使配置生效
source ~/.bashrc
```

#### Docker环境
```dockerfile
# 在Dockerfile中
ENV FEISHU_APP_ID="cli_xxxxxxxxxxxxxxxx"
ENV FEISHU_APP_SECRET="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

#### Kubernetes环境
```yaml
# 在Deployment配置中
env:
  - name: FEISHU_APP_ID
    value: "cli_xxxxxxxxxxxxxxxx"
  - name: FEISHU_APP_SECRET
    valueFrom:
      secretKeyRef:
        name: feishu-credentials
        key: app-secret
```

---

## 🔐 方式二：配置文件（推荐用于开发环境）

### 适用场景
- 本地开发环境
- 团队协作开发
- 凭证需要频繁修改

### 配置方法

#### 1. 编辑配置文件
```bash
# 编辑配置文件
vi config/feishu_credentials.json
```

#### 2. 替换凭证内容
```json
{
  "feishu": {
    "app_id": "cli_您的真实AppID",
    "app_secret": "您的真实AppSecret",
    "description": "飞书应用凭证配置"
  }
}
```

#### 3. 使用凭证管理器
```python
from utils.feishu_credential_manager import FeishuCredentialManager

manager = FeishuCredentialManager()
credentials = manager.get_credentials()

app_id = credentials["app_id"]
app_secret = credentials["app_secret"]
```

---

## 🔐 方式三：集成平台配置（推荐用于平台部署）

### 适用场景
- Supabase集成
- 其他集成平台
- 多环境管理

### 配置方法（Supabase）

#### 1. 创建飞书凭证表
```sql
-- 在Supabase数据库中创建表
CREATE TABLE feishu_credentials (
    id SERIAL PRIMARY KEY,
    app_id TEXT NOT NULL,
    app_secret TEXT NOT NULL,
    environment TEXT DEFAULT 'production',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 插入凭证数据
INSERT INTO feishu_credentials (app_id, app_secret, environment)
VALUES ('cli_xxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'production');
```

#### 2. 在代码中获取凭证
```python
from supabase import create_client

supabase = create_client(
    supabase_url="https://xxxxx.supabase.co",
    supabase_key="xxxxx"
)

# 从数据库获取飞书凭证
response = supabase.table('feishu_credentials').select('*').eq('environment', 'production').execute()

if response.data:
    credentials = response.data[0]
    app_id = credentials['app_id']
    app_secret = credentials['app_secret']
```

---

## 🔐 方式四：飞书凭证管理器（推荐用于灵活管理）

### 适用场景
- 多环境切换
- 凭证验证
- 凭证更新

### 使用方法

#### 1. 初始化管理器
```python
from utils.feishu_credential_manager import FeishuCredentialManager

manager = FeishuCredentialManager()
```

#### 2. 获取凭证（自动从环境变量或配置文件获取）
```python
credentials = manager.get_credentials()
```

#### 3. 设置环境变量（临时测试）
```python
manager.set_environment_variables("cli_xxxxx", "xxxxx")
```

#### 4. 保存到配置文件
```python
manager.save_to_config_file("cli_xxxxx", "xxxxx")
```

#### 5. 验证凭证有效性
```python
is_valid = manager.validate_credentials("cli_xxxxx", "xxxxx")
print(f"凭证是否有效: {is_valid}")
```

---

## ⚠️ 安全注意事项

### 🔒 不要将凭证提交到版本控制系统

#### 1. 使用.gitignore排除配置文件
```bash
# 在项目根目录的.gitignore中添加
config/feishu_credentials.json
.env
.env.local
```

#### 2. 使用环境变量而非硬编码
```python
# ❌ 不要这样做（硬编码）
app_id = "cli_xxxxxxxxxxxxxxxx"
app_secret = "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# ✅ 应该这样做（从环境变量获取）
app_id = os.getenv("FEISHU_APP_ID")
app_secret = os.getenv("FEISHU_APP_SECRET")
```

#### 3. 定期更新凭证
```bash
# 飞书应用密钥可以定期更换
# 建议每3-6个月更换一次
```

---

## 📊 多用户配置管理

### 适用场景
- 多个HR用户使用同一应用
- 每个用户有不同的配置参数

### 配置方法

#### 1. 创建用户配置表
```sql
CREATE TABLE user_config (
    user_id TEXT PRIMARY KEY,
    creator_name TEXT NOT NULL,
    table_url TEXT NOT NULL,
    feishu_credentials_id INTEGER REFERENCES feishu_credentials(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### 2. 在工作流中使用用户配置
```python
# 根据用户ID获取各自的配置
user_config = supabase.table('user_config').select('*').eq('user_id', user_id).execute()

if user_config.data:
    config = user_config.data[0]
    creator_name = config['creator_name']
    table_url = config['table_url']
```

---

## 🚀 推荐配置方案

根据您的使用场景，推荐以下配置方案：

| 使用场景 | 推荐方式 | 说明 |
|---------|---------|------|
| 本地开发 | 配置文件 | 方便修改和调试 |
| 生产部署 | 环境变量 | 安全且符合最佳实践 |
| 多环境管理 | 集成平台 | 统一管理所有环境配置 |
| 临时测试 | 凭证管理器 | 快速设置环境变量 |

---

## 📝 快速配置步骤

### 步骤1：获取飞书应用凭证
1. 登录飞书开放平台：https://open.feishu.cn/app
2. 进入应用详情
3. 复制 App ID 和 App Secret

### 步骤2：选择配置方式
- **开发环境**：编辑 `config/feishu_credentials.json`
- **生产环境**：设置环境变量 `FEISHU_APP_ID` 和 `FEISHU_APP_SECRET`

### 步骤3：验证配置
```python
from utils.feishu_credential_manager import FeishuCredentialManager

manager = FeishuCredentialManager()
try:
    credentials = manager.get_credentials()
    is_valid = manager.validate_credentials(credentials['app_id'], credentials['app_secret'])
    print(f"✅ 配置成功，凭证有效: {is_valid}")
except Exception as e:
    print(f"❌ 配置失败: {str(e)}")
```

---

## 🆘 常见问题

### Q1: 凭证配置后仍然报错？
**解决方案**：
1. 检查凭证是否正确复制（没有多余空格）
2. 使用凭证管理器验证凭证有效性
3. 检查飞书应用是否审核通过

### Q2: 如何在不同环境使用不同凭证？
**解决方案**：
- 使用集成平台（Supabase）管理多环境配置
- 在配置文件中使用不同的环境标识

### Q3: 凭证泄露了怎么办？
**解决方案**：
1. 立即在飞书开放平台更换App Secret
2. 更新配置文件或环境变量
3. 检查是否有泄露到版本控制系统

---

## 📚 相关文档

- `docs/feishu_permissions.md` - 飞书应用权限清单
- `docs/feishu_api_examples.md` - 飞书API调用示例
- `config/feishu_credentials.json` - 飞书凭证配置文件
- `src/utils/feishu_credential_manager.py` - 飞书凭证管理器