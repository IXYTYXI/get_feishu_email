# 部署指南

## 📋 部署概述

飞书BOSS简历邮件自动入库系统的完整部署指南。

---

## 🔧 部署架构

```
用户 ──> 飞书机器人 ──> 长连接客户端(持续运行) ──> 飞书邮件事件推送
                                                        ↓
                              飞书私信通知 <── 工作流处理(LangGraph) ──> 多维表格入库
```

---

## 📝 部署步骤

### 步骤1：准备服务器

**推荐配置**：
- CPU: 1核+
- 内存: 1GB+
- 存储: 10GB+
- 系统: Ubuntu 20.04+ / CentOS 7+

---

### 步骤2：安装基础环境

```bash
# 更新系统
apt update && apt upgrade -y

# 安装Python 3.12
apt install python3.12 python3.12-venv -y

# 安装Git
apt install git -y

# 安装uv包管理器
pip install uv
```

---

### 步骤3：克隆代码

```bash
git clone https://github.com/IXYTYXI/get_feishu_email.git
cd get_feishu_email
```

---

### 步骤4：安装依赖

```bash
uv sync
```

---

### 步骤5：配置凭证

编辑 `assets/feishu_credentials.json`：

```json
{
  "feishu": {
    "app_id": "您的飞书应用App ID",
    "app_secret": "您的飞书应用App Secret"
  },
  "workflow_config": {
    "table_url": "您的多维表格URL",
    "creator_name": null,
    "notification_user_id": null
  }
}
```

**说明**：
- `app_id` / `app_secret`：飞书开放平台 → 您的应用 → 应用信息
- `table_url`：飞书多维表格的浏览器URL
- `creator_name` / `notification_user_id`：设为 null，系统会根据触发用户动态获取

---

### 步骤6：启动服务

#### 方式一：直接启动（测试用）

```bash
PYTHONPATH=src:. python3 src/utils/feishu_bot_service.py
```

#### 方式二：后台启动

```bash
nohup env PYTHONPATH=src:. python3 src/utils/feishu_bot_service.py > logs/bot.log 2>&1 &
echo $! > /tmp/feishu_bot.pid

# 查看日志
tail -f logs/bot.log

# 停止服务
kill $(cat /tmp/feishu_bot.pid)
```

#### 方式三：systemd 服务（推荐生产环境）

```bash
sudo nano /etc/systemd/system/feishu-bot.service
```

写入以下内容（注意替换路径）：

```ini
[Unit]
Description=Feishu BOSS Email Bot Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/get_feishu_email
Environment=PYTHONPATH=/root/get_feishu_email/src:/root/get_feishu_email
ExecStart=/usr/bin/python3 src/utils/feishu_bot_service.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable feishu-bot
sudo systemctl start feishu-bot

# 查看状态
sudo systemctl status feishu-bot

# 查看日志
journalctl -u feishu-bot -f
```

---

### 步骤7：验证部署

1. **查看启动日志**，确认显示：
   ```
   ✅ 凭证加载成功
   ✅ 已开始监听BOSS简历邮件
   ```

2. **在飞书中给机器人发消息**："状态"
   - 机器人应回复："当前状态：正在监听"

3. **在飞书开放平台** 点击"验证连接状态"
   - 应显示"连接成功"

---

## 🔧 飞书开放平台配置

### 1. 启用机器人能力

飞书开放平台 → 您的应用 → 应用能力 → 添加机器人

### 2. 配置事件订阅

飞书开放平台 → 您的应用 → 事件订阅：
- 订阅方式：使用长连接接收事件（推荐）
- 添加事件：`mail.user_mailbox.event.message_received_v1`（收信通知 v2.0）
- 权限：订阅邮箱相关事件

### 3. 配置权限

需要的权限：
- `contact:user.base:readonly` - 获取用户基本信息
- `mail:user_mailbox:readonly` - 读取邮件
- `bitable:record:write` - 写入多维表格
- `drive:file:upload` - 上传文件
- `im:message:send_as_bot` - 发送私信

### 4. 发布应用

飞书开放平台 → 应用发布 → 创建版本 → 发布

---

## 📱 用户使用

### 分享应用给用户

1. 飞书开放平台 → 应用发布 → 获取应用链接
2. 分享链接给用户
3. 用户点击链接 → 授权安装

### 用户发送指令

用户发送消息给飞书机器人：
- `启动监听` / `start` - 开始监听BOSS简历邮件
- `停止监听` / `stop` - 停止监听
- `状态` / `status` - 查询当前状态
- `帮助` / `help` - 显示使用说明

---

## 🔧 多维表格字段要求

表格需要包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 时间戳文本 | 文本 | 北京时间（精确到毫秒） |
| 创建人 | 文本 | 触发用户的姓名 |
| 附件 | 附件 | 简历PDF文件 |

---

## ❓ 常见问题

### Q: 启动失败，显示"启动失败，请检查日志"
A: 检查 `assets/feishu_credentials.json` 中的 `app_id` 和 `app_secret` 是否正确。

### Q: 飞书开放平台验证连接失败
A: 确保服务已启动并保持运行，长连接客户端必须在线才能验证通过。

### Q: 收到邮件但不处理
A: 检查事件订阅是否添加了 `mail.user_mailbox.event.message_received_v1`，权限是否已开通。

### Q: 多维表格写入失败
A: 检查 `table_url` 是否正确，应用是否有多维表格写入权限。
