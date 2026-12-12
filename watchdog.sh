#!/bin/sh
# Keep 莹莹小窝 alive: restart it if it ever exits.
cd /root/muse || exit 1
mkdir -p data
if [ -f data/watchdog.pid ] && kill -0 "$(cat data/watchdog.pid)" 2>/dev/null; then
    echo "watchdog already running (pid $(cat data/watchdog.pid))"
    exit 0
fi
nohup sh -c 'while true; do ./start.sh >/dev/null 2>&1; sleep 30; done' >> data/watchdog.log 2>&1 &
echo $! > data/watchdog.pid
echo "watchdog started (pid $!)"
