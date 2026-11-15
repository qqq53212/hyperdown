import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TZ_CN = timezone(timedelta(hours=8))

def run_checkin():
    now_str = datetime.now(TZ_CN).strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now_str}] 开始执行 Hyperdown 签到任务...", flush=True)
    try:
        subprocess.run([sys.executable, "-u", "checkin.py"], check=False)
    except Exception as e:
        print(f"[{now_str}] 执行签到脚本异常: {e}", flush=True)

def scheduler_loop():
    # 容器启动后立即执行一次（原脚本幂等，今日已签会自动跳过）
    run_checkin()
    last_run_date = datetime.now(TZ_CN).date()
    while True:
        now = datetime.now(TZ_CN)
        # 每天北京时间 08:05 自动执行
        if now.date() != last_run_date and now.hour == 8 and now.minute >= 5:
            run_checkin()
            last_run_date = now.date()
        time.sleep(30)

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"OK - Hyperdown Check-in Service Running")

    def log_message(self, format, *args):
        # 屏蔽平台的健康检查访问日志，保持日志清爽
        pass

if __name__ == "__main__":
    threading.Thread(target=scheduler_loop, daemon=True).start()
    port = int(os.environ.get("PORT", 5000))
    print(f"启动保活 HTTP 服务，监听 0.0.0.0:{port}", flush=True)
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()
