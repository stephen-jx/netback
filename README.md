# NetBack - 网络设备配置备份系统

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)

一个现代化的网络设备配置备份管理系统，支持国产主流网络设备。

## ✨ 功能特性

- 🔧 **多厂商支持**: 华为、华三(H3C)、飞塔(Fortinet)、深信服、锐捷等
- 📦 **多种设备类型**: 交换机、路由器、防火墙
- ⏰ **自动备份调度**: 支持 Cron 表达式定时备份
- 📊 **配置对比**: 直观的配置变更对比功能
- 🖥️ **Web 管理界面**: 基于 React + Ant Design 的现代化界面
- 🐳 **Docker 部署**: 一键部署，开箱即用
- 🔐 **安全认证**: JWT Token 认证

## 📸 界面预览

| 仪表盘 | 设备管理 |
|--------|----------|
| 统计概览、最近备份 | 设备列表、CRUD 操作 |
| 备份记录 | 设备分组 |
| 备份历史、状态追踪 | 分组管理、批量操作 |

## 🚀 快速开始

### Docker 部署 (推荐)

```bash
# 克隆项目
git clone https://github.com/your-username/netback.git
cd netback

# 启动服务
docker-compose up -d

# 访问
# 前端: http://localhost:3000
# API 文档: http://localhost:8000/docs
```

### 手动部署

```bash
# 后端
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 前端
cd frontend
npm install
npm run dev
```

📖 详细部署说明请查看 [部署指南](docs/DEPLOYMENT.md)

## 📁 项目结构

```
netback/
├── backend/                    # 后端服务 (Python + FastAPI)
│   ├── app/
│   │   ├── api/v1/            # API 路由
│   │   ├── core/              # 核心配置
│   │   ├── drivers/           # 设备驱动
│   │   │   ├── huawei.py      # 华为驱动
│   │   │   ├── h3c.py         # 华三驱动
│   │   │   └── fortinet.py    # 飞塔驱动
│   │   ├── models/            # 数据库模型
│   │   ├── schemas/           # Pydantic 模型
│   │   ├── services/          # 业务逻辑
│   │   └── main.py            # 应用入口
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # 前端应用 (React + Ant Design)
│   ├── src/
│   │   ├── pages/             # 页面组件
│   │   ├── services/          # API 客户端
│   │   └── types/             # TypeScript 类型
│   ├── package.json
│   └── Dockerfile
├── docs/                       # 文档
│   └── DEPLOYMENT.md          # 部署指南
├── docker-compose.yml          # Docker Compose 配置
└── README.md
```

## 🔌 支持的设备

| 厂商 | 设备类型 | 连接方式 | 状态 |
|------|----------|----------|------|
| 华为 (Huawei) | 交换机/路由器/防火墙 | SSH/Telnet | ✅ |
| 华三 (H3C) | 交换机/路由器 | SSH/Telnet | ✅ |
| 飞塔 (Fortinet) | 防火墙 | SSH | ✅ |
| 深信服 (Sangfor) | 防火墙 | SSH | 🔜 |
| 锐捷 (Ruijie) | 交换机/路由器 | SSH/Telnet | 🔜 |
| Cisco | 交换机/路由器 | SSH/Telnet | 🔜 |

## 📖 API 文档

启动服务后访问 `/docs` 查看 Swagger API 文档。

主要 API 端点：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/v1/auth/login` | POST | 用户登录 |
| `/api/v1/devices` | GET/POST | 设备列表/创建 |
| `/api/v1/devices/{id}/backup` | POST | 触发备份 |
| `/api/v1/backups` | GET | 备份记录列表 |
| `/api/v1/groups` | GET/POST | 分组管理 |
| `/api/v1/stats` | GET | 系统统计 |

## ⚙️ 配置说明

主要配置项（环境变量）：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DATABASE_URL` | 数据库连接串 | SQLite |
| `SECRET_KEY` | JWT 密钥 | - |
| `BACKUP_ROOT_PATH` | 备份存储路径 | `/data/backups` |
| `MAX_BACKUP_HISTORY` | 保留备份数量 | `100` |
| `SCHEDULER_ENABLED` | 启用定时任务 | `true` |
| `DEFAULT_BACKUP_SCHEDULE` | 默认备份时间 | `0 2 * * *` |

## 🛠️ 开发

### 添加新设备驱动

1. 在 `backend/app/drivers/` 创建驱动文件
2. 继承 `BaseDriver` 或 `NetmikoDriver`
3. 实现 `get_config()` 和 `get_device_info()` 方法
4. 在 `factory.py` 中注册驱动

### 运行测试

```bash
cd backend
pytest
```

## 📝 更新日志

### v1.0.0 (2026-03-24)

- ✅ 初始版本发布
- ✅ 支持华为、华三、飞塔设备
- ✅ 自动定时备份
- ✅ 配置对比功能
- ✅ Web 管理界面
- ✅ Docker 部署支持

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

[MIT License](LICENSE)