#!/bin/bash
# ========================================
# CalorieTracker 阿里云一键部署脚本
# ========================================
set -e

echo "=========================================="
echo "  CalorieTracker 服务器部署"
echo "=========================================="

# ---------- 1. 检查 Docker ----------
echo ""
echo "[1/5] 检查 Docker..."
if ! command -v docker &> /dev/null; then
    echo "  安装 Docker..."
    curl -fsSL https://get.docker.com | sh
    systemctl enable docker && systemctl start docker
fi
echo "  ✓ Docker 就绪"

if ! docker compose version &> /dev/null; then
    apt-get update -qq && apt-get install -y -qq docker-compose-plugin
fi
echo "  ✓ Docker Compose 就绪"

# ---------- 2. 配置域名 ----------
echo ""
echo "[2/5] 配置域名..."
read -p "  输入你的域名（如 api.example.com）: " DOMAIN
if [ -z "$DOMAIN" ]; then
    echo "  ⚠ 域名不能为空"
    exit 1
fi

# 替换两个 nginx 配置文件中的域名
sed -i "s/YOUR_DOMAIN/$DOMAIN/g" nginx-http.conf
sed -i "s/YOUR_DOMAIN/$DOMAIN/g" nginx-https.conf
echo "  ✓ 已配置域名: $DOMAIN"

# ---------- 3. 配置环境变量 ----------
echo ""
echo "[3/5] 配置环境变量..."
if [ ! -f .env ]; then
    cp .env.prod .env
fi

echo "  现在编辑 .env 文件："
echo "    - JWT_SECRET       （运行 openssl rand -hex 32 生成）"
echo "    - WECHAT_APPID     （你的小程序 AppID）"
echo "    - WECHAT_SECRET    （你的小程序 AppSecret）"
echo "    - DB_PASSWORD      （设置强密码）"
echo ""
read -p "  按回车继续编辑..."

# 尝试用 nano/vi 编辑
${EDITOR:-nano} .env

# ---------- 4. 获取 SSL 证书 ----------
echo ""
echo "[4/5] 获取 SSL 证书..."

# 确保 .env 中 DB_ROOT_PASSWORD 存在
if ! grep -q "DB_ROOT_PASSWORD" .env 2>/dev/null; then
    echo "DB_ROOT_PASSWORD=root123" >> .env
fi

# 加载环境变量
set -a; source .env; set +a

# 创建目录
mkdir -p certbot/www certbot/conf

# 先用 HTTP 配置启动 Nginx
cp nginx-http.conf nginx.prod.conf
docker compose -f docker-compose.prod.yml up -d nginx
sleep 3

# 获取证书
echo "  获取 Let's Encrypt SSL 证书..."
docker run --rm \
    -v $(pwd)/certbot/www:/var/www/certbot \
    -v $(pwd)/certbot/conf:/etc/letsencrypt \
    certbot/certbot certonly \
    --webroot -w /var/www/certbot \
    -d $DOMAIN \
    --email admin@$DOMAIN \
    --agree-tos --non-interactive 2>&1 || {
    echo "  ⚠ SSL 证书获取失败"
    echo "  请确认域名 $DOMAIN 已解析到本服务器 IP：$(curl -s ifconfig.me)"
    echo "  可稍后手动执行：docker compose -f docker-compose.prod.yml up -d certbot"
}

if [ -d "certbot/conf/live/$DOMAIN" ]; then
    echo "  ✓ SSL 证书获取成功"
    # 切换到 HTTPS 配置
    cp nginx-https.conf nginx.prod.conf
    docker compose -f docker-compose.prod.yml restart nginx
else
    echo "  继续使用 HTTP 模式，获取证书后再切换"
fi

# ---------- 5. 启动所有服务 ----------
echo ""
echo "[5/5] 启动所有服务..."
docker compose -f docker-compose.prod.yml build api
docker compose -f docker-compose.prod.yml up -d db redis
echo "  等待 MySQL 就绪..."
sleep 15
docker compose -f docker-compose.prod.yml up -d api
sleep 3
docker compose -f docker-compose.prod.yml restart nginx

echo ""
echo "=========================================="
echo "  部署完成！"
echo ""
echo "  验证："
echo "  curl http://localhost:8000/health"
if [ -d "certbot/conf/live/$DOMAIN" ]; then
    echo "  curl https://$DOMAIN/health"
    echo "  API 文档：https://$DOMAIN/docs"
fi
echo ""
echo "  ⚠️ 别忘了在微信公众平台配置服务器域名白名单："
echo "     https://$DOMAIN"
echo "=========================================="
