# 飞书API配置文档 - BOSS简历自动入库工作流

## 📋 需要申请的权限清单

创建飞书应用时，需要在"权限管理"中申请以下权限：

### 1️⃣ 邮箱相关权限（核心功能）

| 权限名称 | 权限说明 | 开通原因 |
|---------|---------|---------|
| `mail:mail:read` | 读取邮件内容 | 获取邮件详情，解析邮件正文和附件 |
| `mail:mailbox:read` | 读取邮箱信息 | 获取用户的邮箱基本信息 |
| `mail:user_mailbox:event:message_received_v1` | 订阅邮箱收件事件 | 监听用户收到新邮件事件，触发工作流 |

### 2️⃣ 多维表格相关权限（核心功能）

| 权限名称 | 权限说明 | 开通原因 |
|---------|---------|---------|
| `bitable:app:read` | 读取多维表格应用 | 获取多维表格应用信息和结构 |
| `bitable:app:write` | 写入多维表格应用 | 在多维表格中创建新记录 |
| `bitable:record:read` | 读取多维表格记录 | 查询已有的记录（用于更新附件） |
| `bitable:record:write` | 写入多维表格记录 | 创建记录并更新附件字段 |
| `bitable:app_table:read` | 读取数据表 | 获取数据表信息 |
| `bitable:app_table_record:read` | 读取记录 | 读取记录详情 |
| `bitable:app_table_record:write` | 写入记录 | 创建和更新记录 |

### 3️⃣ 私信相关权限（通知功能）

| 权限名称 | 权限说明 | 开通原因 |
|---------|---------|---------|
| `im:message:send_as_bot` | 以应用身份发消息 | 以应用身份发送私信通知 |
| `im:message:write` | 发送消息 | 发送私信给用户 |
| `im:chat:read` | 读取会话信息 | 获取用户的会话信息（用于发送私信） |

### 4️⃣ 用户信息权限（获取创建人）

| 权限名称 | 权限说明 | 开通原因 |
|---------|---------|---------|
| `contact:user.base:read` | 读取用户基本信息 | 获取用户的飞书姓名（创建人） |
| `contact:user.id:read` | 读取用户ID信息 | 获取用户ID用于发送私信 |

### 5️⃣ 事件订阅权限（触发机制）

| 事件名称 | 事件说明 | 开通原因 |
|---------|---------|---------|
| `mail.user_mailbox.event.message_received_v1` | 收到邮件事件 | 监听用户收到新邮件，触发工作流 |

---

## 🔧 配置步骤详解

### 第一步：创建飞书应用

1. 访问：https://open.feishu.cn/app
2. 点击"创建企业自建应用"
3. 填写应用信息：
   - 应用名称：`BOSS简历自动入库`
   - 应用描述：`自动处理BOSS直聘简历邮件并入库到多维表格`
   - 应用图标：自定义上传

### 第二步：申请权限

在应用详情页面 → 权限管理 → 申请权限，逐个添加上述权限：

**邮箱权限组**：
```
mail:mail:read
mail:mailbox:read
mail:user_mailbox:event:message_received_v1
```

**多维表格权限组**：
```
bitable:app:read
bitable:app:write
bitable:record:read
bitable:record:write
bitable:app_table:read
bitable:app_table_record:read
bitable:app_table_record:write
```

**私信权限组**：
```
im:message:send_as_bot
im:message:write
im:chat:read
```

**用户信息权限组**：
```
contact:user.base:read
contact:user.id:read
```

### 第三步：配置事件订阅

在应用详情页面 → 事件订阅，配置：

1. **事件订阅地址**（Webhook URL）：
   - 需要提供一个HTTP接口接收飞书推送的事件
   - 格式：`https://your-domain.com/webhook/feishu`

2. **订阅事件**：
   - 添加事件：`mail.user_mailbox.event.message_received_v1`

3. **配置验证**：
   - Token：自定义字符串（用于验证请求来源）
   - EncryptKey：加密密钥（可选，用于加密事件数据）

### 第四步：获取应用凭证

配置完成后，在应用详情页面获取：

- **App ID**：应用的唯一标识
- **App Secret**：应用的密钥（用于获取访问令牌）

### 第五步：应用发布和授权

1. 提交应用审核
2. 审核通过后发布应用
3. 在"可用范围"中添加需要使用的用户或部门
4. 用户同意授权后即可使用

---

## 📝 权限申请理由示例

在申请权限时，需要填写申请理由，以下是示例模板：

### 邮箱权限申请理由：
```
本应用用于自动处理BOSS直聘简历邮件。需要读取邮件内容以判断是否为简历通知，
并提取附件信息。需要订阅邮箱收件事件以实现实时自动化处理。
```

### 多维表格权限申请理由：
```
本应用需要将简历信息自动写入多维表格，包括时间戳文本、创建人和附件字段。
需要创建记录和更新附件字段的权限。
```

### 私信权限申请理由：
```
本应用需要通过飞书私信向用户发送简历入库结果通知，告知处理成功或失败。
```

### 用户信息权限申请理由：
```
本应用需要获取用户的飞书姓名作为"创建人"字段写入多维表格，
并获取用户ID用于发送私信通知。
```

---

## 🚀 多用户授权机制

应用发布后，管理员可以将应用授权给多个用户：

1. **管理员操作**：
   - 在应用详情 → 可用范围 → 添加成员
   - 可以选择"全员可用"或"指定成员可用"
   - 推荐选择HR部门或相关成员

2. **用户授权**：
   - 用户收到授权通知后，点击"同意授权"
   - 授权后，用户的邮箱事件会自动推送到应用

3. **多用户处理**：
   - 飞书会在事件中包含用户的 `open_id` 或 `user_id`
   - 工作流根据用户ID区分不同用户，处理各自的邮件

---

## ⚠️ 权限风险提示

- **邮箱权限**：可读取用户邮件内容，属于敏感权限
- **多维表格权限**：可读写多维表格，需要管理员确认
- **私信权限**：可向用户发送消息，需避免滥用
- **用户信息权限**：可读取用户基本信息，属于敏感权限

建议：
1. 只申请必要的权限，避免申请多余权限
2. 在应用描述中清晰说明权限用途
3. 审核通过后立即发布，避免权限申请过期

---

## 🔗 相关文档链接

- 邮箱API文档：https://open.feishu.cn/document/server-docs/mail-v1/mail/read
- 多维表格API文档：https://open.feishu.cn/document/server-docs/bitable-v1/bitable-overview
- 私信API文档：https://open.feishu.cn/document/server-docs/im-v1/message/create
- 事件订阅文档：https://open.feishu.cn/document/server-docs/mail-v1/mail/events/message_received_v1
- 权限管理文档：https://open.feishu.cn/document/home/introduction-to-feishu-open-platform/ability-to-manage-app-permissions