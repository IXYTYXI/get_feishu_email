## 项目概述
- **名称**: BOSS简历邮件自动入库工作流
- **功能**: 当飞书邮箱收到 BOSS直聘简历通知邮件时,自动下载简历 PDF 并写入多维表格,记录时间戳文本和创建人,并发送私信通知

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| email_parse | `nodes/email_parse_node.py` | task | 解析飞书邮箱邮件内容,提取发件人、主题、正文和附件 | - | - |
| boss_email_check | `nodes/boss_email_check_node.py` | task | 判断邮件是否为BOSS直聘简历通知 | - | - |
| should_process_resume | `graph.py` | condition | 根据是否为BOSS邮件决定后续流程 | "处理简历"→timestamp_generate, "结束"→END | - |
| timestamp_generate | `nodes/timestamp_generate_node.py` | task | 生成东八区北京时间,精确到毫秒 | - | - |
| record_create | `nodes/record_create_node.py` | task | 在多维表格创建记录,写入时间戳文本和创建人 | - | - |
| attachment_download | `nodes/attachment_download_node.py` | task | 下载邮件附件并上传到对象存储 | - | - |
| attachment_update | `nodes/attachment_update_node.py` | task | 更新多维表格记录的附件字段 | - | - |
| notification | `nodes/notification_node.py` | task | 发送飞书私信通知用户入库结果 | - | - |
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
- **attachment_download节点**: 使用对象存储技能(S3SyncStorage)上传PDF附件
- **其他节点**: 当前为占位实现,需要飞书邮箱、多维表格、私信API集成

## 集成需求

### 需要的飞书API集成
1. **飞书邮箱API** (`email_parse节点`):
   - `mail.v1.mail.get` - 获取邮件详情
   
2. **飞书多维表格API** (`record_create`, `attachment_update节点`):
   - `bitable.v1.appTableRecord.create` - 创建记录
   - `bitable.v1.appTableRecord.update` - 更新记录
   
3. **飞书私信API** (`notification节点`):
   - `im.v1.message.create` - 发送私信

### 对象存储集成
- 已使用 `coze-coding-dev-sdk.s3.S3SyncStorage` 实现附件上传
- 环境变量: `COZE_BUCKET_ENDPOINT_URL`, `COZE_BUCKET_NAME`

## 配置说明

### 多维表格字段要求
| 字段名 | 类型 | 说明 |
|--------|------|------|
| 时间戳 | 原有字段 | 保留现有字段,不修改 |
| 时间戳文本 | 文本 | 新增字段,用于记录东八区北京时间字符串,精确到毫秒 |
| 附件 | 附件 | 简历PDF |
| 创建人 | 文本 | 首次获取后固定复用的飞书姓名 |

### 时间戳格式
- 格式: `YYYY-MM-DD HH:mm:ss.SSS GMT+08:00`
- 示例: `2026-06-03 08:00:00.123 GMT+08:00`
- 作为文本字符串写入,不使用13位毫秒时间戳

## 待办事项

### 需要完善的功能
1. ✅ 工作流框架搭建完成
2. ⚠️ 需要飞书API集成:
   - 邮箱邮件获取
   - 多维表格操作
   - 私信通知发送
3. ✅ 对象存储上传已实现
4. ✅ 北京时间生成已实现
5. ⚠️ 定时任务触发机制需要配置

### 使用说明
1. 在飞书开放平台配置事件订阅: `mail.user_mailbox.event.message_received_v1`
2. 创建飞书多维表格,包含所需字段
3. 配置创建人固定姓名
4. 配置定时任务: 每日08:00执行时间校准