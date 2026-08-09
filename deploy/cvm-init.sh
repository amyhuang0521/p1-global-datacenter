#!/usr/bin/env bash
# =============================================================================
#  CVM 一键初始化脚本（Ubuntu 22.04 LTS）
#  用法：sudo bash cvm-init.sh
#  作用：安装 Python 3.11/Node 20/Nginx/SQLite 工具，开放防火墙端口
# =============================================================================
set -e

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'
log() { echo -e "${GREEN}[$(date +%H:%M:%S)]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }

if [ "$EUID" -ne 0 ]; then
  warn "请用 sudo 运行此脚本"
  exit 1
fi

log "1. 更新 apt 源"
apt update -y
apt upgrade -y

log "2. 安装基础包（curl/wget/git/vim/ufw/sqllite3）"
apt install -y curl wget git vim ufw sqlite3 software-properties-common

log "3. 安装 Python 3.11 + venv"
add-apt-repository -y ppa:deadsnakes/ppa
apt update -y
apt install -y python3.11 python3.11-venv python3.11-dev python3-pip

log "4. 安装 Node.js 20.x"
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt install -y nodejs

log "5. 安装 Nginx"
apt install -y nginx
systemctl enable nginx

log "6. 配置防火墙（仅开 80/443，22 限自己 IP）"
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
# ufw allow from <你的IP> to any port 22
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

log "7. 创建部署用户与目录"
mkdir -p /opt/p1
mkdir -p /var/www/p1
mkdir -p /var/log/p1
useradd -r -s /bin/false p1 2>/dev/null || true
chown -R p1:p1 /opt/p1 /var/log/p1

log "8. 验证"
python3.11 --version
node --version
nginx -v
sqlite3 --version
ufw status

log "✅ CVM 初始化完成"
echo ""
echo "下一步："
echo "  1. 上传项目到 /opt/p1（scp/rsync/git）"
echo "  2. cd /opt/p1 && bash deploy/deploy.sh"
echo "  3. 浏览器访问 http://<CVM-IP>"
