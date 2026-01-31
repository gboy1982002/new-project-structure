# 系统服务和端口使用情况

**更新时间**: 2026-01-30

## 重要系统运行目录（禁止删除和修改）

以下目录是系统运行必需的，请勿删除或修改：

| 目录名 | 用途 | 备注 |
|--------|------|------|
| ~/agents | Agent运行目录 | 存放各种Agent组件 |
| ~/clawd | Clawdbot核心目录 | Clawdbot运行所需 |
| ~/node_modules | Node.js依赖模块 | 系统运行必需的npm包 |

## 当前运行的 Docker 容器及端口映射

| 服务名称 | 容器名 | 主机端口 | 容器端口 | 用途 |
|---------|--------|----------|----------|------|
| Admin Web | admin_web | 8088 | 80 | 管理后台网站 |
| Automation API | automation_api | 8000 | 8000 | 自动化API服务 |
| Auth Server | auth_server | 8001 | 8000 | 认证服务器 |
| Automation PostgreSQL | automation_postgres | 5433 | 5432 | 自动化服务数据库 |
| Automation Redis | automation_redis | 6380 | 6379 | 自动化服务缓存 |
| Game Backend API | game_backend_api | 3001 | 3001 | 游戏后端API |
| New API | new-api | 3003 | 3000 | 新API服务 |
| Game PostgreSQL | game_backend_postgres | 5432 | 5432 | 游戏后端数据库 |
| Game Redis | game_backend_redis | 6379 | 6379 | 游戏后端缓存 |
| Nginx Proxy Manager | npm-app-1 | 80,81,443 | 80,81,443 | 反向代理 |

## 已占用的主机端口

### 系统服务
- HTTP: 80, 81
- HTTPS: 443
- SSH: 22
- DNS: 53, 5355

### 应用服务
- API服务: 3001, 3003, 8000, 8001, 8088
- 数据库: 5432, 5433
- 缓存: 6379, 6380
- Clawdbot内部: 18789, 18791, 18792

## 推荐的新项目可用端口

### API服务
- 8080, 8081, 8082, 8089, 8090
- 9000-9010

### Web应用
- 3000, 3002, 3004-3010
- 8083-8087

### 数据库
- 5434-5440

### 其他服务
- 7000-7999
- 9001-9999

## 注意事项
- 避免使用已被Docker容器映射的端口
- 检查ss命令显示的所有LISTEN状态端口，避免冲突
- 新项目应使用上述推荐的未占用端口范围