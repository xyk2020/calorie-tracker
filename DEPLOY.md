# CalorieTracker 部署指南

## 架构概览

```
微信小程序 ──HTTPS──▶ 阿里云服务器
                      ├── Nginx (443端口, SSL终止)
                      ├── FastAPI (8000端口, 业务逻辑)
                      ├── MySQL 8.0 (3306端口, 数据库)
                      └── Redis 7 (6379端口, 缓存)
```

---

## 一、前置准备

### 1.1 需要准备的东西

| 序号 | 事项 | 说明 |
|------|------|------|
| 1 | 阿里云服务器 | 2核4G 起步，安装 Ubuntu 20.04/22.04 |
| 2 | 域名 | 已备案的域名（微信小程序要求） |
| 3 | 微信小程序 AppID | 在微信公众平台注册 |
| 4 | SSL 证书 | Let's Encrypt 免费（脚本自动获取） |

### 1.2 域名解析

在域名 DNS 管理中添加一条 A 记录：
```
类型：A
主机记录：api（或你的子域名）
记录值：你的服务器公网 IP
```

### 1.3 服务器安全组

在阿里云控制台 → 安全组 → 添加入方向规则：

| 端口 | 协议 | 来源 | 说明 |
|------|------|------|------|
| 22 | TCP | 你的IP | SSH 登录 |
| 80 | TCP | 0.0.0.0/0 | HTTP |
| 443 | TCP | 0.0.0.0/0 | HTTPS |

---

## 二、部署步骤

### 2.1 上传代码到服务器

```bash
# 在你的本地电脑上执行
cd /Users/xyk/Downloads/项目/miniprogram-1
scp -r server/ root@你的服务器IP:/opt/calorie-tracker/
```

### 2.2 SSH 登录服务器

```bash
ssh root@你的服务器IP
cd /opt/calorie-tracker/server
```

### 2.3 修改配置文件

```bash
# 编辑生产环境配置
cp .env.prod .env
nano .env
```

**必须修改的 4 项：**
```
DB_PASSWORD=设置一个强密码
JWT_SECRET=运行 openssl rand -hex 32 生成
WECHAT_APPID=你的小程序AppID
WECHAT_SECRET=你的小程序AppSecret
```

### 2.4 一键部署

```bash
chmod +x setup-server.sh
./setup-server.sh
```

脚本会自动完成：
1. 安装 Docker + Docker Compose
2. 配置 Nginx + 域名
3. 获取 Let's Encrypt SSL 证书
4. 启动所有服务
5. 导入食物/运动预置数据

### 2.5 手动部署（如果脚本报错）

```bash
# 1. 安装 Docker
curl -fsSL https://get.docker.com | sh

# 2. 启动服务（先用 HTTP 测试）
docker compose -f docker-compose.prod.yml up -d db redis
sleep 15  # 等 MySQL 就绪
docker compose -f docker-compose.prod.yml up -d api nginx

# 3. 验证 API
curl http://localhost:8000/health
# 返回 {"status":"ok"}
```

---

## 三、微信小程序配置

### 3.1 配置服务器域名白名单

登录微信公众平台 → 开发管理 → 开发设置 → 服务器域名：

| 类型 | 域名 |
|------|------|
| request合法域名 | `https://你的域名` |
| socket合法域名 | `wss://你的域名`（如果需要） |

> ⚠️ 域名必须 HTTPS + 已ICP备案，一个月只能修改 5 次

### 3.2 修改前端 API 地址

编辑 `utils/request.js`，将 `PROD_BASE_URL` 改为你的域名：

```javascript
const PROD_BASE_URL = 'https://你的域名'  // ← 改这里
```

### 3.3 编译小程序

1. 用 **HBuilderX** 打开项目目录
2. 菜单：发行 → 小程序-微信
3. 填写小程序 AppID
4. 编译完成后，用 **微信开发者工具** 打开 `dist/build/mp-weixin/`
5. 点击上传

---

## 四、验证部署

```bash
# 健康检查
curl https://你的域名/health

# API 文档
https://你的域名/docs

# 测试登录（开发模式）
curl -X POST https://你的域名/api/auth/dev-login
```

> 生产环境记得关闭 dev-login 接口：在 `.env` 中设 `DEBUG=false`

---

## 五、常用运维命令

```bash
# 查看所有服务状态
docker compose -f docker-compose.prod.yml ps

# 查看 API 日志
docker logs calorie-api --tail 100 -f

# 重启某个服务
docker compose -f docker-compose.prod.yml restart api

# 更新代码后重新部署
git pull  # 或重新 scp 代码
docker compose -f docker-compose.prod.yml up -d --build api

# 数据库备份
docker exec calorie-mysql mysqldump -u calorie -p calorie_tracker > backup.sql

# SSL 证书续期（自动的，也可以手动触发）
docker exec calorie-certbot certbot renew
```

---

## 六、检查清单

部署完成后逐项确认：

- [ ] 服务器能 SSH 登录
- [ ] Docker 服务正常运行（`docker ps`）
- [ ] `https://你的域名/health` 返回 `{"status":"ok"}`
- [ ] `https://你的域名/docs` 能看到 Swagger 文档
- [ ] 微信公众平台已配置 request 合法域名
- [ ] 前端 `utils/request.js` 中 `PROD_BASE_URL` 已修改
- [ ] HBuilderX 编译成功
- [ ] 微信开发者工具中能正常打开小程序
- [ ] 小程序能登录并获取数据
