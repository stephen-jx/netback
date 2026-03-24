# NetBack 部署指南

## 目录

- [环境要求](#环境要求)
- [快速部署 (Docker)](#快速部署-docker)
- [手动部署](#手动部署)
- [生产环境部署](#生产环境部署)
- [配置说明](#配置说明)
- [常见问题](#常见问题)

---

## 环境要求

### Docker 部署
- Docker 20.10+
- Docker Compose 2.0+

### 手动部署
- Python 3.10+
- Node.js 18+
- PostgreSQL 15+ (生产环境)

---

## 快速部署 (Docker)

### 1. 克隆项目

```bash
git clone https://github.com/your-username/netback.git
cd netback
```

### 2. 配置环境变量

```bash
cp backend/.env.example backend/.env
```

编辑 `.env` 文件，修改以下配置：

```env
# 数据库
DATABASE_URL=postgresql+asyncpg://netback:your-password@postgres:5432/netback

# 安全密钥 (生成方式: openssl rand -hex 32)
SECRET_KEY=your-secret-key-here

# 备份存储路径
BACKUP_ROOT_PATH=/data/backups
```

### 3. 启动服务

```bash
docker-compose up -d
```

### 4. 访问服务

- 前端: http://localhost:3000
- API: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 5. 创建管理员账户

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "your-password"}'
```

---

## 手动部署

### 后端部署

#### 1. 安装依赖

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

#### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 配置数据库连接等
```

#### 3. 初始化数据库

如果使用 PostgreSQL，先创建数据库：

```sql
CREATE DATABASE netback;
CREATE USER netback WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE netback TO netback;
```

#### 4. 启动服务

```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 前端部署

#### 1. 安装依赖

```bash
cd frontend
npm install
```

#### 2. 开发模式

```bash
npm run dev
```

#### 3. 生产构建

```bash
npm run build
```

构建产物在 `dist/` 目录，可部署到任何静态文件服务器。

#### 4. Nginx 配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    root /var/www/netback/dist;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_cache_bypass $http_upgrade;
    }
}
```

---

## 生产环境部署

### Systemd 服务配置

创建 `/etc/systemd/system/netback.service`:

```ini
[Unit]
Description=NetBack API Server
After=network.target postgresql.service

[Service]
Type=simple
User=netback
Group=netback
WorkingDirectory=/opt/netback/backend
Environment="PATH=/opt/netback/backend/venv/bin"
ExecStart=/opt/netback/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable netback
sudo systemctl start netback
```

### 使用 Supervisor

创建 `/etc/supervisor/conf.d/netback.conf`:

```ini
[program:netback]
directory=/opt/netback/backend
command=/opt/netback/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
user=netback
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/netback/access.log
stderr_logfile=/var/log/netback/error.log
```

---

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DATABASE_URL` | 数据库连接串 | `sqlite+aiosqlite:///./netback.db` |
| `SECRET_KEY` | JWT 密钥 | - |
| `DEBUG` | 调试模式 | `false` |
| `BACKUP_ROOT_PATH` | 备份存储路径 | `/data/backups` |
| `MAX_BACKUP_HISTORY` | 保留备份数量 | `100` |
| `SCHEDULER_ENABLED` | 启用定时任务 | `true` |
| `DEFAULT_BACKUP_SCHEDULE` | 默认备份时间 | `0 2 * * *` |
| `SSH_TIMEOUT` | SSH 连接超时(秒) | `30` |

### 备份计划 (Cron 表达式)

```
┌───────────── 分钟 (0 - 59)
│ ┌───────────── 小时 (0 - 23)
│ │ ┌───────────── 日 (1 - 31)
│ │ │ ┌───────────── 月 (1 - 12)
│ │ │ │ ┌───────────── 星期 (0 - 6, 0=周日)
│ │ │ │ │
* * * * *
```

示例：
- `0 2 * * *` - 每天凌晨 2 点
- `0 */6 * * *` - 每 6 小时
- `30 1 * * 1` - 每周一凌晨 1:30

---

## 支持的设备

| 厂商 | 设备类型 | 连接方式 |
|------|----------|----------|
| 华为 (Huawei) | 交换机/路由器/防火墙 | SSH/Telnet |
| 华三 (H3C) | 交换机/路由器 | SSH/Telnet |
| 飞塔 (Fortinet) | 防火墙 | SSH |

---

## 常见问题

### 1. 数据库连接失败

检查 PostgreSQL 是否运行：
```bash
sudo systemctl status postgresql
```

检查连接配置：
```bash
psql -h localhost -U netback -d netback
```

### 2. 备份失败

常见原因：
- 设备 IP 不可达
- SSH 端口被防火墙阻止
- 用户名/密码错误
- 设备厂商/类型配置错误

### 3. 前端无法访问 API

检查 CORS 配置，确保后端允许前端域名。

### 4. 定时任务不执行

检查调度器状态：
```bash
curl http://localhost:8000/api/v1/scheduler/jobs
```

---

## 技术支持

- 项目地址: https://github.com/your-username/netback
- 问题反馈: https://github.com/your-username/netback/issues