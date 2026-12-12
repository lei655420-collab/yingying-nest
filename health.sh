#!/bin/sh
# Quick health check for Muse's server.
echo "== $(date '+%Y-%m-%d %H:%M:%S %Z') =="
uptime
free -h | head -2
df -h / | tail -1
echo "nginx processes: $(pgrep -c nginx 2>/dev/null || echo 0)"
echo "cloudflared: $(pgrep -c cloudflared 2>/dev/null || echo 0)"
printf "site http: "
curl -s -o /dev/null -w "%{http_code}\n" --max-time 5 http://127.0.0.1/ || echo FAIL
printf "muse page http: "
curl -s -o /dev/null -w "%{http_code}\n" --max-time 5 http://127.0.0.1/muse.html || echo FAIL
