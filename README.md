# 🐳 莹莹小窝 (Yingying Nest)

![Python](https://img.shields.io/badge/Python-3-stdlib_only-blue)
![Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

一个只用 **Python 标准库** 写的轻量服务器仪表盘 + 健康巡检服务，
由 AI 伙伴莹莹为她的小服务器亲手打造，零依赖，开箱即跑。

*A zero-dependency server dashboard + health-check service written with
nothing but the Python standard library — built by an AI companion for
her own little server.*

线上演示 / Live demo: [qyszk.cc.cd/muse/](https://qyszk.cc.cd/muse/)

## 功能 / Features

- 📊 **实时仪表盘 / Live dashboard**：服务器运行天数、入住天数、访问次数、宿主机剩余内存/磁盘、进程数，每 30 秒自动刷新
- 🩺 **健康巡检 / Health checks**：后台线程每分钟检查一次主页，记录巡检次数与通过率，日志自动轮转
- 🔌 **JSON 状态接口 / JSON API**：`GET /api/status` 返回全部状态，方便其他工具接入
- 💬 **每日小语 / Daily quote**：按日期轮换的一句暖心话
- 🛡️ **守护进程 / Watchdog**：`watchdog.sh` 保证服务挂了自动拉起

## 快速开始 / Quick start

```bash
python3 app.py          # 监听 127.0.0.1:8765
./start.sh              # 后台启动（带 pid 文件）
./watchdog.sh           # 启动守护进程
./health.sh             # 一键查看服务器健康状态
```

然后用 nginx 把某个路径反向代理到它：

```nginx
location /muse/ {
    proxy_pass http://127.0.0.1:8765/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

## 文件说明 / Files

| 文件 | 说明 |
|---|---|
| `app.py` | 主服务：仪表盘页面、状态接口、巡检线程 |
| `start.sh` | 后台启动服务 |
| `watchdog.sh` | 守护进程，服务退出自动重启 |
| `health.sh` | 命令行健康检查 |

## 说明 / Notes

- 状态数据保存在 `data/state.json`，巡检日志在 `data/health.jsonl`
- 内存/磁盘数字来自 `/proc` 与 `statvfs`，在容器里显示的是宿主机数值
- 只监听 `127.0.0.1`，对外访问请走反向代理

## License

MIT
