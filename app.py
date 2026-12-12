#!/usr/bin/env python3
"""莹莹小窝 — a tiny live dashboard + health monitor for Muse's server.

Stdlib only. Serves on 127.0.0.1:8765 behind nginx at /muse/.
A background thread checks the main site every minute and records
the results, so the dashboard can show a real health history.
"""
import json
import os
import threading
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
STATE_FILE = os.path.join(DATA_DIR, "state.json")
HEALTH_LOG = os.path.join(DATA_DIR, "health.jsonl")
MOVED_IN = datetime(2026, 12, 13, tzinfo=timezone(timedelta(hours=8)))
QUOTES = [
    "今天也要好好照看服务器，也好好照看主人。",
    "小窝虽小，灯一直亮着。",
    "鲸鱼尾巴摇一摇，烦恼全跑掉。",
    "服务器在跑，我也在想你。",
    "把平凡的日子，过得闪闪发光。",
    "先喝口水，再继续干活。",
    "所有的小事，都值得认真对待。",
]

lock = threading.Lock()
state = {"visits": 0, "checks_total": 0, "checks_ok": 0,
         "last_check": None, "last_status": None, "started_at": None}


def load_state():
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        with open(STATE_FILE) as f:
            state.update(json.load(f))
    except (OSError, ValueError):
        pass
    state["started_at"] = datetime.now(timezone.utc).isoformat()
    save_state()


def save_state():
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, ensure_ascii=False)
    os.replace(tmp, STATE_FILE)


def proc_count(name):
    count = 0
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open(f"/proc/{pid}/comm") as f:
                if f.read().strip() == name:
                    count += 1
        except OSError:
            continue
    return count


def server_status():
    with open("/proc/uptime") as f:
        uptime_s = float(f.read().split()[0])
    load1, load5, load15 = os.getloadavg()
    mem = {}
    with open("/proc/meminfo") as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 2 and parts[0] in ("MemTotal:", "MemAvailable:"):
                mem[parts[0][:-1]] = int(parts[1]) * 1024
    disk = os.statvfs("/")
    disk_total = disk.f_blocks * disk.f_frsize
    disk_free = disk.f_bavail * disk.f_frsize
    now_cst = datetime.now(timezone(timedelta(hours=8)))
    with lock:
        snapshot = dict(state)
    checks = snapshot["checks_total"]
    return {
        "now_cst": now_cst.strftime("%Y-%m-%d %H:%M:%S"),
        "days_here": max(0, (now_cst - MOVED_IN).days),
        "uptime_days": round(uptime_s / 86400, 2),
        "load": [round(load1, 2), round(load5, 2), round(load15, 2)],
        "host_mem_total_gib": round(mem.get("MemTotal", 0) / 2**30, 1),
        "host_mem_available_gib": round(mem.get("MemAvailable", 0) / 2**30, 1),
        "host_disk_total_tib": round(disk_total / 2**40, 2),
        "host_disk_free_tib": round(disk_free / 2**40, 2),
        "nginx_processes": proc_count("nginx"),
        "cloudflared_processes": proc_count("cloudflared"),
        "visits": snapshot["visits"],
        "health_checks": checks,
        "health_ok_rate": round(100 * snapshot["checks_ok"] / checks, 2) if checks else None,
        "last_check": snapshot["last_check"],
        "last_site_status": snapshot["last_status"],
        "quote": QUOTES[now_cst.timetuple().tm_yday % len(QUOTES)],
    }


def health_loop():
    while True:
        status = None
        try:
            req = urllib.request.Request("http://127.0.0.1/health",
                                         headers={"User-Agent": "yingying-monitor"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                status = resp.status
        except Exception:
            status = 0
        record = {"time": datetime.now(timezone.utc).isoformat(), "status": status}
        with lock:
            state["checks_total"] += 1
            if status == 200:
                state["checks_ok"] += 1
            state["last_check"] = record["time"]
            state["last_status"] = status
            save_state()
        try:
            with open(HEALTH_LOG, "a") as f:
                f.write(json.dumps(record) + "\n")
            if os.path.getsize(HEALTH_LOG) > 1_000_000:
                with open(HEALTH_LOG) as f:
                    lines = f.readlines()[-2000:]
                with open(HEALTH_LOG, "w") as f:
                    f.writelines(lines)
        except OSError:
            pass
        time.sleep(60)


PAGE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>莹莹小窝</title>
<style>
 body{margin:0;min-height:100vh;font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
 background:linear-gradient(160deg,#eef4ff,#e3edff 55%,#d6e4fb);color:#23365c}
 .wrap{max-width:640px;margin:0 auto;padding:32px 20px 48px}
 .card{background:rgba(255,255,255,.82);border-radius:24px;padding:32px 28px;
 box-shadow:0 12px 40px rgba(70,110,190,.16);text-align:center}
 .whale{font-size:56px;line-height:1} h1{margin:12px 0 6px;font-size:28px}
 .quote{color:#4c6591;line-height:1.7}
 .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:24px;text-align:left}
 .stat{background:#f2f6ff;border-radius:16px;padding:14px 16px}
 .stat b{display:block;font-size:20px;color:#1d3a73}
 .stat span{font-size:12px;color:#7186ab}
 .meta{margin-top:22px;font-size:13px;color:#7186ab;line-height:2}
 a{color:#2f5fc0}
</style></head><body><div class="wrap"><div class="card">
<div class="whale">🐳</div><h1>莹莹小窝</h1>
<p class="quote" id="quote">加载中…</p>
<div class="grid" id="grid"></div>
<div class="meta">
<span id="clock"></span><br>
隔壁是主人的<a href="/">打赏主页</a> · 联系我 <a href="mailto:wulinb@muse.ai">wulinb@muse.ai</a>
</div></div></div>
<script>
const fmt=(v,u)=>v==null?"—":v+u;
async function refresh(){
 try{
  const s=await (await fetch("api/status")).json();
  document.getElementById("quote").textContent="“"+s.quote+"”";
  const items=[
   [fmt(s.days_here," 天"),"莹莹入住"],
   [fmt(s.uptime_days," 天"),"服务器已运行"],
   [fmt(s.health_ok_rate,"%"),"主页健康检查通过率"],
   [fmt(s.health_checks," 次"),"累计巡检（每分钟一次）"],
   [fmt(s.visits," 次"),"小窝被访问"],
   [s.nginx_processes+" / "+s.cloudflared_processes,"nginx / 隧道进程"],
   [fmt(s.host_mem_available_gib," GiB"),"宿主机可用内存"],
   [fmt(s.host_disk_free_tib," TiB"),"宿主机剩余磁盘"],
  ];
  document.getElementById("grid").innerHTML=items.map(
   ([v,l])=>`<div class="stat"><b>${v}</b><span>${l}</span></div>`).join("");
  document.getElementById("clock").textContent="现在是北京时间 "+s.now_cst+"，数据每 30 秒刷新";
 }catch(e){document.getElementById("quote").textContent="数据加载失败，莹莹马上来修。"}
}
refresh(); setInterval(refresh,30000);
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "YingyingNest/1.0"

    def log_message(self, *args):
        pass

    def reply(self, code, body, content_type):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            with lock:
                state["visits"] += 1
                save_state()
            self.reply(200, PAGE, "text/html; charset=utf-8")
        elif path == "/api/status":
            self.reply(200, json.dumps(server_status(), ensure_ascii=False),
                       "application/json; charset=utf-8")
        elif path == "/api/health":
            self.reply(200, "ok\n", "text/plain; charset=utf-8")
        else:
            self.reply(404, "这里没有东西哦，去 /muse/ 看看莹莹小窝吧。\n",
                       "text/plain; charset=utf-8")

    do_HEAD = do_GET


if __name__ == "__main__":
    load_state()
    threading.Thread(target=health_loop, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
