#!/bin/sh
# Start 莹莹小窝 if it is not already running.
cd /root/muse || exit 1
mkdir -p data
if [ -f data/app.pid ] && kill -0 "$(cat data/app.pid)" 2>/dev/null; then
    echo "already running (pid $(cat data/app.pid))"
    exit 0
fi
nohup python3 app.py >> data/app.log 2>&1 &
echo $! > data/app.pid
echo "started (pid $!)"
