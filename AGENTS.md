## 项目概述
- **名称**: BOSS简历邮件自动入库工作流
- **功能**: 当飞书邮箱收到 BOSS直聘简历通知邮件时,自动下载简历 PDF 并写入多维表格,记录时间戳文本和创建人,并发送私信通知

**✅ 已完成飞书SDK集成，支持多用户使用**

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| email_parse | `nodes/email_parse_node.py` | task | 使用飞书邮箱API解析邮件内容,提取发件人、主题、正文和附件 | - | - |
| boss_email_check | `nodes/boss_email_check_node.py` | task | 判断邮件是否为BOSS直聘简历通知 | - | - |
| should_process_resume | `graph.py` | condition | 根据是否为BOSS邮件决定后续流程 | "处理简历"→timestamp_generate, "结束"→END | - |
| timestamp_generate | `nodes/timestamp_generate_node.py` | task | 生成东八区北京时间,精确到毫秒 | - | - |
| record_create | `nodes/record_create_node.py` | task | 使用飞书多维表格API创建记录,写入时间戳文本和创建人 | - | - |
| attachment_download | `nodes/attachment_download_node.py` | task | 下载邮件附件并上传到对象存储 | - | - |
| attachment_update | `nodes/attachment_update_node.py` | task | 使用飞书多维表格API更新附件字段 | - | - |
| notification | `nodes/notification_node.py` | task | 使用飞书私信API发送通知 | - | - |
| time_calibration | `nodes/time_calibration_node.py` | task | 每日08:00校准北京时间显示规则 | - | - |

**类型说明**: task(任务节点) / condition(条件分支)

## 工作流结构

### 主工作流 (获取入库)
```
入口 → 邮件解析 → BOSS邮件判断 → 条件分支
                                    ├─ 处理简历 → 时间戳生成 → 记录创建 → 附件下载 → 附件更新 → 通知 → 结束
                                    └─ 结束
```

### 定时任务工作流 (时间校准)
```
每日08:00触发 → 时间校准节点 → 结束
```

## 技能使用
- **飞书SDK集成**: 使用 `lark-oapi` 官方SDK
  - 邮箱API: `mail.v1.mail.read_with_path` - 获取邮件详情
  - 多维表格API: `bitable.v1.app_table_record.create` / `update` - 创建/更新记录
  - 私信API: `im.v1.message.create` - 发送私信通知
- **对象存储**: 使用 `coze-coding-dev-sdk.s3.S3SyncStorage` 上传PDF附件
- **多用户支持**: 通过 `Runtime[Context]` 获取用户ID，支持多用户并发使用

## 配置说明

### 环境变量配置（必需）

在运行工作流前，需要配置以下环境变量：

```bash
# 飞书应用配置
FEISHU_APP_ID=cli_xxxxxxxxxxxx       # 飞书应用的App ID
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxxxx  # 飞书应用的App Secret

# 对象存储配置
COZE_BUCKET_ENDPOINT_URL=https://oss-cn-beijing.aliyuncs.com
COZE_BUCKET_NAME=your-bucket-name
```

详细配置说明：`docs/feishu_config.md`

### 飞书应用权限（必需）

创建飞书应用时需要申请以下权限，详见：`docs/feishu_permissions.md`

**邮箱权限**：
- `mail:mail:read` - 读取邮件内容
- `mail:mailbox:read` - 读取邮箱信息
- `mail:user_mailbox:event:message_received_v1` - 订阅邮箱收件事件

**多维表格权限**：
- `bitable:app:read` / `bitable:app:write` - 读写多维表格
- `bitable:record:read` / `bitable:record:write` - 读写记录

**私信权限**：
- `im:message:send_as_bot` / `im:message:write` - 发送私信

**用户信息权限**：
- `contact:user.base:read` - 获取用户姓名
- `contact:user.id:read` - 获取用户ID

### 多维表格字段要求
| 字段名 | 类型 | 说明 |
|--------|------|------|
| 时间戳 | 原有字段 | 保留现有字段,不修改 |
| 时间戳文本 | 文本 | 新增字段,记录东八区北京时间字符串,精确到毫秒 |
| 附件 | 附件 | 简历PDF |
| 创建人 | 文本 | 首次获取后固定复用的飞书姓名 |

### 时间戳格式
- 格式: `YYYY-MM-DD HH:mm:ss.SSS GMT+08:00`
- 示例: `2026-06-03 08:00:00.123 GMT+08:00`
- 作为文本字符串写入,不使用13位毫秒时间戳

## 多用户支持

### 工作流多用户机制

1. **管理员配置飞书应用**（一次）：
   - 创建飞书应用并申请权限
   - 配置事件订阅（Webhook URL）
   - 授权应用给所有需要的用户

2. **用户使用流程**（各自）：
   - 被授权后自动接收邮件事件
   - 配置个人参数：
     - 创建人姓名：个人飞书姓名
     - 多维表格URL：各自的表格地址

3. **技术实现**：
   - 飞书事件推送包含用户 `open_id` 或 `user_id`
   - 工作流通过 `Runtime[Context]` 获取用户ID
   - 支持多用户并发使用，自动区分不同用户

### 飞书SDK多用户处理

```python
# 从Runtime Context获取用户ID
ctx = runtime.context
user_id = ctx.user_id  # 当前触发用户的ID

# 发送私信给当前用户
client.im.v1.message.create(
    receive_id_type="open_id",
    receive_id=user_id,  # 多用户支持
    msg_type="text",
    content={"text": "通知内容"}
)
```

## 部署流程

### 1. 创建飞书应用
- 访问：https://open.feishu.cn/app
- 创建企业自建应用："BOSS简历自动入库"
- 申请所需权限（参考 `docs/feishu_permissions.md`）

### 2. 配置环境变量
- 设置 `FEISHU_APP_ID` 和 `FEISHU_APP_SECRET`
- 设置对象存储相关环境变量
- 参考 `docs/feishu_config.md`

### 3. 配置事件订阅
- 在飞书应用中配置Webhook URL
- 订阅事件：`mail.user_mailbox.event.message_received_v1`

### 4. 授权用户
- 应用审核通过后发布
- 在"可用范围"中添加HR部门或相关用户

### 5. 创建多维表格
- 创建包含所需字段的飞书多维表格
- 获取表格URL，配置到工作流参数

### 6. 运行测试
- 发送测试邮件验证工作流
- 检查多维表格记录是否正确创建

## 相关文档

- **飞书权限清单**: `docs/feishu_permissions.md`
- **飞书配置说明**: `docs/feishu_config.md`
- **飞书开放平台**: https://open.feishu.cn/app
- **飞书SDK文档**: https://open.feishu.cn/document/server-docs/sdk-documents/python-sdk

## 更新日志

### v2.0 (当前版本)
- ✅ 完成飞书SDK集成（邮箱、多维表格、私信）
- ✅ 支持多用户使用
- ✅ 添加飞书客户端初始化和URL解析工具
- ✅ 补充详细配置文档和权限清单

### v1.0 (初始版本)
- ✅ 工作流框架搭建
- ✅ 对象存储上传实现
- ✅ 北京时间生成实现
- ⚠️ 飞书API占位实现（标记为TODO）