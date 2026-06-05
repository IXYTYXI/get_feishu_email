#!/bin/bash

# 飞书BOSS简历邮件自动入库系统 - 部署脚本

set -e

echo "========================================"
echo "飞书BOSS简历邮件自动入库系统 - 部署"
echo "========================================"

# 检查Python版本
echo "检查Python版本..."
PYTHON_VERSION=$(python3 --version 2>&1 | grep -oP '\d+\.\d+' | head -1)
if [[ "$PYTHON_VERSION" < "3.10" ]]; then
    echo "❌ Python版本过低，需要3.10+"
    exit 1
fi
echo "✅ Python版本: $PYTHON_VERSION"

# 安装uv
echo "安装uv包管理器..."
pip install uv -q

# 安装依赖
echo "安装项目依赖..."
uv sync

# 检查凭证配置
echo "检查凭证配置..."
if [ ! -f "assets/feishu_credentials.json" ]; then
    echo "❌ 缺少凭证配置文件"
    exit 1
fi

# 验证凭证内容
APP_ID=$(python3 -c "import json; c=json.load(open('assets/feishu_credentials.json')); print(c.get('feishu',{}).get('app_id',''))")
if [[ "$APP_ID" == "" ]] || [[ "$APP_ID" == "cli_aaa"* ]]; then
    echo "⚠️ 凭证未配置或使用示例值"
    echo "请编辑 assets/feishu_credentials.json 配置真实凭证"
fi

# 创建日志目录
echo "创建日志目录..."
mkdir -p /app/work/logs/bypass

# 启动服务
echo "启动飞书机器人服务..."
nohup python3 src/utils/feishu_bot_service.py > /app/work/logs/bypass/app.log 2>&1 &
echo $! > /tmp/feishu_bot.pid

echo "========================================"
echo "✅ 部署完成！"
echo "========================================"
echo ""
echo "📋 后续操作："
echo "1. 查看日志: tail -f /app/work/logs/bypass/app.log"
echo "2. 检查进程: ps -p $(cat /tmp/feishu_bot.pid)"
echo "3. 停止服务: kill $(cat /tmp/feishu_bot.pid)"
echo ""
echo "🔧 飞书开放平台配置："
echo "1. 启用机器人能力"
echo "2. 配置事件订阅（使用长连接）"
echo "3. 添加邮件事件权限"
echo "4. 发布应用"
echo ""