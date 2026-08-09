#!/usr/bin/env bash
# =============================================================================
#  P1 全球大数据中心 · 一键部署脚本（在 CVM 上运行）
#  用法：bash deploy/deploy.sh
#  作用：构建前端 → 安装后端依赖 → 灌库 → 注册 systemd → 部署静态
# =============================================================================
set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'
log() { echo -e "${GREEN}[$(date +%H:%M:%S)]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
log "项目目录: $PROJECT_DIR"
cd "$PROJECT_DIR"

# 1. 后端：创建 venv + 装依赖
log "1. 后端 venv 与依赖"
cd "$PROJECT_DIR/code/backend"
if [ ! -d .venv ]; then
    python3.11 -m venv .venv
fi
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

# 2. 灌库（先合并 raw + china → world_dc_points.json，再灌 SQLite）
log "2. 合并数据 + 灌库"
cd "$PROJECT_DIR"
python3 code/merge_world_data.py
python3 code/gen_sources.py
cd code/backend
P1_DB_PATH="$PROJECT_DIR/data/db.sqlite3" .venv/bin/python scripts/import_data.py

# 3. 跑测试
log "3. 后端 API 测试"
P1_DB_PATH="$PROJECT_DIR/data/db.sqlite3" .venv/bin/python -m pytest tests/ -q

# 4. 前端：构建
log "4. 前端构建"
cd "$PROJECT_DIR/frontend"
pnpm install --frozen-lockfile 2>/dev/null || pnpm install
pnpm build

# 5. 部署静态到 /var/www/p1
log "5. 部署前端静态到 /var/www/p1"
sudo mkdir -p /var/www/p1
sudo rm -rf /var/www/p1/*
sudo cp -r dist/* /var/www/p1/
sudo chown -R p1:p1 /var/www/p1

# 6. 注册 systemd 服务
log "6. 注册后端服务"
sudo cp "$PROJECT_DIR/deploy/p1-backend.service" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now p1-backend
sleep 2
sudo systemctl status p1-backend --no-pager | head -5

# 7. 配置 Nginx
log "7. 配置 Nginx"
sudo cp "$PROJECT_DIR/deploy/nginx.conf" /etc/nginx/sites-available/p1
sudo ln -sf /etc/nginx/sites-available/p1 /etc/nginx/sites-enabled/p1
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx

# 8. 验证
log "8. 验证"
sleep 2
echo "后端健康检查："
curl -s http://127.0.0.1:8000/api/health
echo ""
echo "前端 HTTP 状态："
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://127.0.0.1/

log "✅ 部署完成"
echo ""
echo "访问方式："
echo "  - 直接通过 CVM 公网 IP 访问（http://<CVM-IP>）"
echo "  - 绑定域名后改 /etc/nginx/sites-available/p1 中 server_name"
echo ""
echo "运维命令："
echo "  - 查看后端日志：sudo journalctl -u p1-backend -f"
echo "  - 重启后端：sudo systemctl restart p1-backend"
echo "  - 重载 Nginx：sudo systemctl reload nginx"
echo "  - 更新数据：python3 code/merge_world_data.py && P1_DB_PATH=data/db.sqlite3 python3 code/backend/scripts/import_data.py"
