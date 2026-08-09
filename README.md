# P1 · 全球大数据中心分布

> **前后端分离 · Vue 3 + FastAPI + 3D 地球**
> 220+ 个数据中心 · 24 个国家/地区 · 3D 可转动地球 · 点击国家下钻

## 演示效果

- **3D 地球**：可自转、缩放、拖动；国家色块按数据中心数量着色
- **点击国家**：地球自动转动到该国中心并停留，右侧弹出该国统计
- **三级下钻**：地球 → 国家（年份/类型分布 + 列表）→ 单个数据中心详情
- **顶栏跳转**：下拉框快速选择国家
- **数据全部含来源**（参见 `data/sources.md`）

## 目录结构

```
P1-全球大数据中心分布/
├── data/                                # 数据层（公开数据 + 来源）
│   ├── world_dc_points.json             # 全球 220+ 数据中心（统一 schema）
│   ├── country_map.json                 # 国家中英名映射
│   ├── sources.md                       # 来源清单（按国家分组）
│   ├── china_dc_points.json             # 中国 49 点原始数据
│   ├── china_map.geojson                # 真实中国地图（含南海诸岛）
│   ├── db.sqlite3                       # SQLite 数据库（由 import_data 生成）
│   ├── world.geojson                    # 世界地图（echarts 官方）
│   ├── earth.jpg                        # 地球纹理（NASA Blue Marble）
│   ├── lib/echarts.min.js               # ECharts（早期中国版内联用）
│   └── raw/                             # 各区域原始数据（美/欧/印英/亚太）
│
├── code/
│   ├── merge_world_data.py              # 合并 raw + china → world_dc_points.json
│   ├── gen_sources.py                   # 生成 sources.md + country_map.json
│   ├── build_china_map.py               # 中国区静态版（早期交付物）
│   ├── backend/                         # FastAPI 后端
│   │   ├── app/
│   │   │   ├── main.py                  # FastAPI 入口
│   │   │   ├── database.py              # SQLAlchemy 引擎
│   │   │   ├── models.py                # DataCenter ORM
│   │   │   ├── schemas.py               # Pydantic 响应
│   │   │   └── api/
│   │   │       ├── countries.py         # /api/countries
│   │   │       ├── centers.py           # /api/centers
│   │   │       └── stats.py             # /api/countries/{code}/stats
│   │   ├── scripts/import_data.py       # JSON → SQLite 导入
│   │   ├── tests/test_api.py            # 7 个 API 测试
│   │   ├── requirements.txt
│   │   └── .venv/                       # Python 虚拟环境
│   └── frontend/                        # Vue 3 前端
│       ├── src/
│       │   ├── App.vue                  # 主应用
│       │   ├── api.js                   # API 封装
│       │   ├── countryMap.js            # 中英名映射
│       │   └── components/
│       │       ├── GlobeMap.vue         # 3D 地球（echarts-gl）
│       │       └── DetailPanel.vue      # 右侧详情面板
│       ├── public/data/                 # 静态资源（world.geojson / earth.jpg）
│       ├── package.json
│       └── dist/                        # 构建产物（部署到 /var/www/p1）
│
├── deploy/                              # 部署文件
│   ├── cvm-init.sh                      # CVM 一键初始化（Ubuntu 22.04）
│   ├── deploy.sh                        # 一键部署脚本
│   ├── p1-backend.service              # systemd 服务文件
│   └── nginx.conf                       # Nginx 配置
│
├── 交付物/                              # 历史交付物
│   ├── WorkPlan-前后端分离与CVM部署.md
│   ├── 中国大数据中心调研报告.md
│   └── 中国数据中心热力图.html          # 早期中国区静态版
│
└── README.md                            # 本文件
```

## 架构

```
浏览器 (Vue 3 + ECharts-gl 3D 地球)
   │  HTTPS (80/443)
   ▼
Nginx (CVM)
   ├── /            → 前端静态资源（dist/ → /var/www/p1）
   └── /api/*       → 反向代理
                        ▼
              FastAPI + Uvicorn（127.0.0.1:8000，systemd 守护）
                        ▼
                   SQLite（data/db.sqlite3）
```

## 数据字段规范

| 字段 | 说明 |
|---|---|
| `name` | 数据中心/园区名称 |
| `country` | 国家（中文） |
| `country_code` | ISO 3166 alpha-2（如 `US`/`CN`） |
| `city` | 所在城市（中文） |
| `lon`/`lat` | 经纬度（数值） |
| `year` | 建成年份（可空，年份未核实时填 null） |
| `operator` | 运营方 |
| `operator_type` | 互联网云厂商 / 第三方IDC / 电信运营商 / AI算力公司 / 国家科研机构 / 本地企业 / 政企共建 |
| `scale` | 规模（机架/MW/服务器数） |
| `features` | 特点标签数组 |
| `source` | 数据来源（含网址/媒体出处） |

## API 文档（启动后端后访问 `/docs`）

| 端点 | 说明 |
|---|---|
| `GET /api/health` | 健康检查 |
| `GET /api/countries` | 国家列表（聚合：count、year_min/max、中心坐标、类型集合） |
| `GET /api/countries/{code}/stats` | 国家统计：年份/类型分布 + 列表 |
| `GET /api/centers?country=US&operator_type=...` | 数据中心列表（按国家/类型/年份筛选） |
| `GET /api/centers/{id}` | 单点详情（详情卡片数据） |

## 本地开发

### 后端
```bash
cd code/backend
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/import_data.py   # 灌库
.venv/bin/uvicorn app.main:app --reload --port 8000
# 测试：.venv/bin/pytest tests/ -v
```

### 前端
```bash
cd code/frontend
pnpm install
pnpm dev    # http://localhost:5173
```

## CVM 部署

### 1. 初始化 CVM（首次）
```bash
scp -r P1-全球大数据中心分布 user@<CVM-IP>:/opt/p1
ssh user@<CVM-IP>
cd /opt/p1 && sudo bash deploy/cvm-init.sh
```

### 2. 一键部署
```bash
cd /opt/p1
bash deploy/deploy.sh
```

部署脚本自动完成：
- 后端 venv 依赖安装
- 数据合并 + 灌库
- 后端测试通过
- 前端构建
- 静态部署到 `/var/www/p1`
- systemd 注册后端
- Nginx 配置 + reload

### 3. 运维命令
```bash
# 后端日志
sudo journalctl -u p1-backend -f

# 重启后端
sudo systemctl restart p1-backend

# 更新数据
python3 code/merge_world_data.py
P1_DB_PATH=/opt/p1/data/db.sqlite3 \
  python3 /opt/p1/code/backend/scripts/import_data.py
sudo systemctl restart p1-backend
```

## 数据来源策略

- **官方优先**：各厂商官网、AWS/Azure/GCP 全球基础设施页、政府数据公开
- **权威媒体**：Reuters、CNBC、DCD（DCDaily）、datacenterknowledge 等
- **第三方聚合**：Baxtel、PeeringDB、DataCenterMap 等
- **每个数据点**均标注 `source`，无法确认的字段标"待核实"（如某些园区精确启用年份）

完整来源清单见 `data/sources.md`（按 24 个国家分组）。

## 地图合规

- **世界地图**：echarts 官方 `world.json`，217 国/地区要素；中国要素含台湾（不单列），符合"中国香港/中国台湾/中国澳门"表述
- **中国区地图**：阿里云 DataV 标准 GeoJSON（含南海诸岛·九段线）
- **地球纹理**：NASA Blue Marble 公开地球贴图
- **数据中心点**：仅落在各国陆地范围内，不涉及主权敏感区域

## 已收录数据（截至 2026-08）

| 国家/地区 | 数量 |
|---|---|
| 中国 | 49 |
| 美国 | 41 |
| 印度 | 22 |
| 英国 | 20 |
| 澳大利亚 | 13 |
| 加拿大 | 12 |
| 日本 | 8 |
| 德国 / 韩国 / 荷兰 / 法国 / 新加坡 | 各 5–7 |
| 其他（瑞典、瑞士、意大利、西班牙、俄罗斯、波兰、印尼、马来西亚、芬兰、奥地利、泰国、爱尔兰） | 各 1–4 |
| **合计** | **220** |

## 技术栈

- **后端**：Python 3.11 · FastAPI 0.115 · SQLAlchemy 2.0 · Pydantic 2.9 · SQLite
- **前端**：Vue 3.5 · Vite 8 · ECharts 5.5.1 · echarts-gl 2.1（3D 地球）
- **部署**：Ubuntu 22.04 · Nginx 1.18 · systemd · Let's Encrypt（可选）
