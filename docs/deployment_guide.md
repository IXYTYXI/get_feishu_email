# 部署指南

## 📋 部署概述

本文档提供飞书BOSS简历邮件自动入库系统的完整部署指南。

---

## 🔧 部署架构

```
┌─────────────────────────────────────────────────────────────┐
│                     部署架构图                               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   用户 ─────────> 飞书机器人                                │
│   (发送指令)      │                                         │
│                  ↓                                         │
│          长连接客户端 (持续运行)                             │
│                  │                                         │
│                  ↓                                         │
│          飞书邮件事件推送                                    │
│                  │                                         │
│                  ↓                                         │
│          工作流处理 (LangGraph)                             │
│                  │                                         │
│                  ↓                                         │
│          多维表格 + 私信通知                                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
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

### 步骤2：安装依赖

```bash
# 更新系统
apt update && apt upgrade -y

# 安装Python 3.12
apt install python3.12 python3.12-venv -y

# 安装Git
apt install git -y
```

---

### 步骤3：克隆代码

```bash
# 克隆仓库
git clone https://github.com/IXYTYXI/get_feishu_email.git
cd get_feishu_email
```

---

### 步骤4：配置凭证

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

**获取凭证**：
1. 飞书开放平台 → 您的应用 → 应用信息 → 获取 App ID 和 App Secret
2. 飞书多维表格 → 复制表格URL

---

### 步骤5：安装Python依赖

```bash
# 使用uv安装依赖
pip install uv
uv sync
```

---

### 步骤6：启动服务

**方式一：直接启动**
```bash
# 启动机器人服务
python src/utils/feishu_bot_service.py
```

**方式二：使用systemd（推荐）**
```bash
# 创建systemd服务
sudo nano /etc/systemd/system/feishu-bot.service
```

写入以下内容：
```ini
[Unit]
Description=Feishu BOSS Email Bot Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/get_feishu_email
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
sudo systemctl status feishu-bot
```

---

### 步骤7：验证部署

```bash
# 查看日志
tail -f /app/work/logs/bypass/app.log

# 或查看systemd日志
journalctl -u feishu-bot -f
```

---

## 🔧 飞书开放平台配置

### 1. 启用机器人能力

飞书开放平台 → 您的应用 → 应用能力 → 添加机器人

### 2. 配置事件订阅

飞书开放平台 → 您的应用 → 事件订阅：
- 订阅方式：使用长连接接收事件
- 添加事件：`mail.user_mailbox.event.message_received_v1`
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
- `启动监听` - 开始监听BOSS简历邮件
- `停止监听` - 停止监听
- `状态` - 查询当前状态
- `帮助` - 显示使用说明

---

## 🐛 常见问题

### 1. 长连接连接失败

**检查**：
- 凭证是否正确
- 飞书开放平台事件订阅是否已发布
- 权限是否已开通

### 2. 邮件事件未触发

**检查**：
- 长连接客户端是否运行
- 飞书邮箱是否收到邮件
- 事件订阅是否配置正确

### 3. 多维表格写入失败

**检查**：
- 表格URL是否正确
- 表格字段是否匹配
- 权限是否已开通

---

## 🔐 安全建议

1. **凭证安全**：不要将真实凭证提交到公开仓库
2. **日志管理**：定期清理日志，避免敏感信息泄露
3. **权限控制**：只授予必要的权限
4. **访问控制**：限制服务器的访问权限

---

## 📞 技术支持

如有问题，请查看日志或联系技术支持。