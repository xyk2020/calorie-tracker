#!/bin/bash
# ========================================
# 快速更新脚本 — 本地改完代码一键部署
#
# 用法：
#   chmod +x update.sh
#   ./update.sh
# ========================================

SERVER="root@106.15.47.106"
DIR="/opt/calorie-tracker/server"

echo "  上传代码..."
scp -r server/*.py "$SERVER:$DIR/"
scp -r server/models/ "$SERVER:$DIR/"
scp -r server/schemas/ "$SERVER:$DIR/"
scp -r server/routers/ "$SERVER:$DIR/"
scp -r server/services/ "$SERVER:$DIR/"
scp -r server/middleware/ "$SERVER:$DIR/"
scp -r server/seed_data/ "$SERVER:$DIR/"
scp server/Dockerfile "$SERVER:$DIR/"
scp server/requirements.txt "$SERVER:$DIR/"

echo "  重启服务..."
ssh "$SERVER" "cd $DIR && docker compose -f docker-compose.prod.yml up -d --build api && sleep 3 && docker logs calorie-api --tail 3"

echo "  完成！验证：curl https://calorie.iconvibe.asia/health"
curl -s https://calorie.iconvibe.asia/health | python3 -m json.tool 2>/dev/null
