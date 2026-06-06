#!/bin/bash
# 飞书BOSS简历邮件自动入库 - 一键部署脚本

set -e

echo "=========================================="
echo "🚀 飞书BOSS简历邮件自动入库 - 部署脚本"
echo "=========================================="

# 配置变量
APP_NAME="feishu-bot"
INSTALL_DIR="/opt/feishu_bot"
REPO_URL="https://github.com/IXYTYXI/get_feishu_email.git"
SERVICE_FILE="/etc/systemd/system/${APP_NAME}.service"

# 步骤1：安装基础依赖
echo ""
echo "📦 步骤1：安装基础依赖..."
apt update -y
apt install -y python3 python3-pip python3-venv git

# 步骤2：安装uv
echo ""
echo "📦 步骤2：安装uv包管理器..."
if ! command -v uv &> /dev/null; then
    pip install uv
    echo "✅ uv安装成功"
else
    echo "✅ uv已安装"
fi

# 步骤3：克隆代码
echo ""
echo "📦 步骤3：克隆代码..."
if [ -d "${INSTALL_DIR}" ]; then
    echo "⚠️ 目录已存在，拉取最新代码..."
    cd "${INSTALL_DIR}" && git pull
else
    git clone "${REPO_URL}" "${INSTALL_DIR}"
fi
cd "${INSTALL_DIR}"

# 步骤4：安装Python依赖
echo ""
echo "📦 步骤4：安装Python依赖..."
uv sync

# 步骤5：配置凭证检查
echo ""
echo "📋 步骤5：检查配置凭证..."
if [ ! -f "assets/feishu_credentials.json" ]; then
    echo "❌ 未找到配置文件 assets/feishu_credentials.json"
    echo "请先配置飞书凭证，参考 docs/deployment_guide.md"
    exit 1
fi

# 检查是否配置了真实的凭证
if grep -q "cli_aaa" assets/feishu_credentials.json; then
    echo "⚠️ 检测到示例凭证，请修改为真实凭证："
    echo "   vi assets/feishu_credentials.json"
    echo ""
    echo "需要配置："
    echo "  - feishu.app_id: 飞书应用App ID"
    echo "  - feishu.app_secret: 飞书应用App Secret"
    echo "  - workflow_config.table_url: 多维表格URL"
    echo ""
    echo "配置完成后，运行以下命令启动服务："
    echo "  sudo systemctl start ${APP_NAME}"
    exit 1
fi

echo "✅ 凭证文件已配置"

# 步骤6：创建日志目录
echo ""
echo "📦 步骤6：创建日志目录..."
mkdir -p logs

# 步骤7：创建systemd服务
echo ""
echo "📦 步骤7：创建systemd服务..."
cat > "${SERVICE_FILE}" << EOF
[Unit]
Description=Feishu BOSS Email Bot Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=${INSTALL_DIR}
Environment=PYTHONPATH=${INSTALL_DIR}/src:${INSTALL_DIR}
ExecStart=$(which python3) src/utils/feishu_bot_service.py
Restart=always
RestartSec=10
StandardOutput=append:${INSTALL_DIR}/logs/bot.log
StandardError=append:${INSTALL_DIR}/logs/bot_error.log

[Install]
WantedBy=multi-user.target
EOF

# 步骤8：启动服务
echo ""
echo "📦 步骤8：启动服务..."
systemctl daemon-reload
systemctl enable "${APP_NAME}"
systemctl start "${APP_NAME}"

# 步骤9：验证
echo ""
echo "📦 步骤9：验证服务状态..."
sleep 3
if systemctl is-active --quiet "${APP_NAME}"; then
    echo "✅ 服务启动成功！"
else
    echo "❌ 服务启动失败，请查看日志："
    echo "   journalctl -u ${APP_NAME} -n 50"
    exit 1
fi

echo ""
echo "=========================================="
echo "🎉 部署完成！"
echo "=========================================="
echo ""
echo "📋 常用命令："
echo "  查看状态: sudo systemctl status ${APP_NAME}"
echo "  查看日志: tail -f ${INSTALL_DIR}/logs/bot.log"
echo "  停止服务: sudo systemctl stop ${APP_NAME}"
echo "  重启服务: sudo systemctl restart ${APP_NAME}"
echo ""
echo "📱 用户使用："
echo "  在飞书中给机器人发送 '启动监听' 即可开始使用"
echo ""
