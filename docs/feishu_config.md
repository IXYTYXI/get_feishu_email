# 飞书应用配置示例

## 环境变量配置

在使用BOSS简历自动入库工作流之前，需要在环境变量中配置飞书应用的凭证：

### 必需的环境变量

```bash
# 飞书应用配置
FEISHU_APP_ID=cli_xxxxxxxxxxxx       # 飞书应用的App ID
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxxxx  # 飞书应用的App Secret

# 对象存储配置（用于存储简历附件）
COZE_BUCKET_ENDPOINT_URL=https://oss-cn-beijing.aliyuncs.com  # 对象存储端点
COZE_BUCKET_NAME=your-bucket-name                              # 存储桶名称
```

### 如何获取App ID和App Secret

1. 访问飞书开放平台：https://open.feishu.cn/app
2. 进入您的应用详情页面
3. 在"凭证与基础信息"页面可以找到：
   - **App ID**：应用的唯一标识（格式：cli_xxxxxxxxxxxx）
   - **App Secret**：应用的密钥（点击"查看"按钮获取）

### 配置方式

#### 方式一：直接设置环境变量（临时使用）

```bash
# Linux/MacOS
export FEISHU_APP_ID="cli_xxxxxxxxxxxx"
export FEISHU_APP_SECRET="xxxxxxxxxxxxxxxxxx"

# Windows
set FEISHU_APP_ID="cli_xxxxxxxxxxxx"
set FEISHU_APP_SECRET="xxxxxxxxxxxxxxxxxx"
```

#### 方式二：使用.env文件（推荐）

在项目根目录创建`.env`文件：

```env
FEISHU_APP_ID=cli_xxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxxxx
COZE_BUCKET_ENDPOINT_URL=https://oss-cn-beijing.aliyuncs.com
COZE_BUCKET_NAME=your-bucket-name
```

### 安全提示

⚠️ **重要安全提示**：

1. **不要将App Secret泄露**：
   - 不要在代码中硬编码App Secret
   - 不要将.env文件提交到Git仓库
   - 使用环境变量或配置文件管理凭证

2. **定期更换密钥**：
   - 如果App Secret泄露，立即在飞书开放平台重新生成
   - 建议定期更换App Secret（如每季度）

3. **权限最小化**：
   - 只申请必要的权限
   - 不要申请多余的敏感权限

## 验证配置

配置完成后，可以运行以下测试验证配置是否正确：

```bash
# 测试飞书客户端初始化
python -c "from utils.feishu_client import get_feishu_client; client = get_feishu_client(); print('飞书客户端初始化成功')"
```

如果输出"飞书客户端初始化成功"，说明配置正确。

## 常见问题

### 1. 环境变量未设置

错误信息：
```
缺少飞书应用配置：FEISHU_APP_ID 或 FEISHU_APP_SECRET
```

解决方法：
检查环境变量是否正确设置，参考上述配置方式。

### 2. App ID格式错误

错误信息：
```
飞书客户端初始化失败
```

解决方法：
检查App ID格式是否正确（应以"cli_"开头）。

### 3. 权限不足

错误信息：
```
获取邮件详情失败: 99991663 - contact:user.base:read permission not found
```

解决方法：
在飞书开放平台申请对应的权限，参考 `docs/feishu_permissions.md`。

## 下一步

配置完成后：

1. 在飞书开放平台配置事件订阅（Webhook URL）
2. 授权应用给需要使用的用户
3. 创建飞书多维表格
4. 运行工作流测试