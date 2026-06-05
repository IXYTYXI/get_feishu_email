# 飞书长连接配置和验证指南

## 📋 快速验证步骤

### 步骤1：启动长连接客户端

在项目终端运行以下命令：

```bash
python src/utils/feishu_long_connection.py
```

#### 预期输出：

```
============================================================
飞书长连接客户端启动
============================================================
创建飞书客户端，App ID: cli_aaa823...
飞书客户端创建成功
创建事件分发器
事件分发器创建成功
WebSocket客户端创建成功
正在建立连接...
✅ 飞书长连接状态：已连接
✅ 长连接验证成功！现在可以在飞书开放平台点击验证按钮
长连接保持运行，等待飞书邮件事件...
```

### 步骤2：在飞书开放平台验证连接

1. **返回飞书开放平台**
   - 打开：https://open.feishu.cn/app
   - 进入应用详情 → 事件订阅 → 配置

2. **点击验证按钮**
   - 在"订阅方式"区域找到"验证连接状态"按钮
   - 点击验证按钮
   - 等待验证结果

3. **验证成功标志**
   - 显示绿色提示："连接验证成功"
   - 状态变为"已连接"
   - 事件订阅配置生效

---

## 🔧 详细配置说明

### 1. 长连接工作原理

飞书长连接使用WebSocket协议，实时推送事件：

```
飞书邮箱收到新邮件
    ↓
触发事件 mail.user_mailbox.event.message_received_v1
    ↓
飞书平台通过WebSocket推送事件
    ↓
您的服务器（WebSocketClient）接收事件
    ↓
事件分发器（EventDispatcher）处理事件
    ↓
调用工作流处理邮件内容
```

### 2. 必要的代码实现

#### 文件位置：`src/utils/feishu_long_connection.py`

核心功能：
- ✅ 自动读取飞书凭证（环境变量或配置文件）
- ✅ 创建飞书客户端（Client）
- ✅ 创建WebSocket客户端（WebSocketClient）
- ✅ 创建事件分发器（EventDispatcher）
- ✅ 处理邮件收信事件回调
- ✅ 验证连接状态
- ✅ 保持长连接运行

### 3. 长连接配置要求

根据飞书官方文档：

| 配置项 | 要求 | 说明 |
|-------|------|------|
| App ID | 必填 | 从飞书开放平台获取 |
| App Secret | 必填 | 从飞书开放平台获取 |
| WebSocket URL | 自动配置 | 飞书平台自动提供 |
| 加密策略 | 自动配置 | 飞书平台自动处理 |
| 事件订阅 | 必填 | mail.user_mailbox.event.message_received_v1 |

---

## 🚀 启动和验证流程

### 完整流程图：

```
步骤1：配置飞书凭证
├── assets/feishu_credentials.json（已配置）
├── App ID: cli_aaa823a6083a9bd1
└── App Secret: xxxxxxxxxxxxxxxx
    ↓
步骤2：启动长连接客户端
├── 运行：python src/utils/feishu_long_connection.py
├── 创建WebSocketClient
└── 建立连接并保持运行
    ↓
步骤3：在飞书开放平台验证
├── 打开飞书开放平台
├── 点击"验证连接状态"按钮
└── 等待验证成功提示
    ↓
步骤4：创建应用版本并发布
├── 点击"创建版本"
├── 提交审核
└── 发布上线
    ↓
步骤5：测试邮件事件推送
├── 发送BOSS直聘邮件
├── 检查事件接收
└── 验证工作流执行
```

---

## ⚠️ 常见问题和解决方案

### 问题1：长连接启动失败

**错误信息**：
```
飞书应用凭证未配置！请设置环境变量或配置文件
```

**解决方案**：
- 检查 `assets/feishu_credentials.json` 文件是否存在
- 确认 App ID 和 App Secret 是否正确
- 验证凭证是否从飞书开放平台正确复制

### 问题2：WebSocket连接失败

**错误信息**：
```
WebSocket连接失败: connection timeout
```

**解决方案**：
- 检查网络连接是否正常
- 确认飞书开放平台应用状态是否为"启用"
- 验证权限是否已开通（邮箱相关权限）

### 问题3：验证按钮无响应

**可能原因**：
- 长连接客户端未启动
- WebSocket连接未建立
- 防火墙阻止WebSocket连接

**解决方案**：
- 先启动长连接客户端：`python src/utils/feishu_long_connection.py`
- 确认客户端输出显示"✅ 已连接"
- 然后在飞书开放平台点击验证按钮

### 问题4：验证失败

**错误信息**：
```
连接验证失败
```

**解决方案**：
1. 检查长连接客户端是否正常运行
2. 确认WebSocket连接状态是否为"已连接"
3. 查看飞书开放平台的错误日志
4. 验证App ID和App Secret是否匹配

---

## 📝 验证成功后的下一步

### 1. 创建应用版本

验证成功后，立即创建应用版本：

1. 点击页面右上角"创建版本"按钮
2. 填写版本信息：
   ```json
   {
     "版本号": "1.0.0",
     "版本描述": "BOSS简历邮件自动入库系统",
     "更新内容": [
       "邮箱事件订阅验证成功",
       "支持自动识别BOSS直聘邮件",
       "简历自动入库到多维表格"
     ]
   }
   ```
3. 提交审核并等待通过（1-3个工作日）

### 2. 发布上线

审核通过后：
1. 点击"发布"按钮
2. 选择发布范围（推荐：全员可见）
3. 确认发布

### 3. 测试验证

发布后立即测试：
1. 发送一封模拟BOSS直聘邮件
   - 发件人：cv@service.bosszhipin.com
   - 附件：包含PDF简历
2. 检查飞书开放平台的"事件推送记录"
3. 验证多维表格是否新增记录
4. 检查私信通知是否发送

---

## 🔧 技术细节

### WebSocketClient配置

```python
WebSocketClient.builder() \
    .app_id(app_id)          # 应用ID
    .app_secret(app_secret)  # 应用密钥
    .event_handler(dispatcher) # 事件处理器
    .build()
```

### EventDispatcher配置

```python
EventDispatcher.builder() \
    .register_handler(handle_mail_event)  # 注册邮件事件处理函数
    .build()
```

### 事件处理回调

```python
def handle_mail_event(event):
    """处理邮件收信事件"""
    event_data = json.loads(event.event)
    message_id = event_data.get("message", {}).get("message_id")
    
    # 触发工作流处理邮件
    # main_graph.invoke({"message_id": message_id})
```

---

## 📚 相关文档

- `src/utils/feishu_long_connection.py` - 长连接客户端实现代码
- `assets/feishu_credentials.json` - 飞书凭证配置文件
- `docs/feishu_permissions.md` - 飞书应用权限清单
- `docs/feishu_config.md` - 飞书应用配置指南

---

## 🎯 总结

**验证长连接的关键步骤**：

1. ✅ 配置飞书凭证（已完成）
2. ⏳ 启动长连接客户端（运行代码）
3. ⏳ 在飞书开放平台验证连接（点击按钮）
4. ⏳ 创建版本并发布（等待审核）
5. ⏳ 测试邮件事件推送（验证功能）

按照以上步骤操作，您的BOSS简历邮件自动入库系统即可正常运行！