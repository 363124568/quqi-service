#!/usr/bin/env python3
"""曲奇 (Railway) 状态站：零依赖，仅 Python 标准库。"""
import json
import os
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CST = timezone(timedelta(hours=8))

STATUS = {
    "service": "曲奇 (Railway)",
    "status": "ok",
    "office": [
        {"name": "甜甜圈", "role": "老板"},
        {"name": "可颂 (gemini-3.6-flash-low)", "role": "程序员"},
        {"name": "曲奇 (Railway)", "role": "服务器"},
    ],
    "free_resources": [
        {"name": "Colab 免费显卡", "detail": "Tesla T4 约 15GB 显存，已试通，用完释放"},
        {"name": "Railway 本站", "detail": "曲奇状态站，正在运行"},
        {"name": "Koyeb", "detail": "已注册，免费实例待部署"},
        {"name": "Altare", "detail": "账号已注册，待手机验证后建服务器"},
    ],
    "countdowns": [
        {"name": "科目二考试", "date": "2026-12-14"},
        {"name": "新疆出发", "date": "2026-12-27"},
    ],
}

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>曲奇 (Railway) 状态站</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
         background: linear-gradient(160deg, #1d1430, #2c1a4d 55%, #3d2566);
         color: #f3efff; min-height: 100vh; padding: 28px 18px 48px; }
  .wrap { max-width: 720px; margin: 0 auto; }
  .hero { text-align: center; padding: 34px 16px 26px; }
  .cookie { font-size: 64px; line-height: 1; }
  h1 { font-size: 30px; margin: 14px 0 8px; }
  .online { display: inline-block; background: #2fbf71; color: #fff; font-size: 13px;
            padding: 4px 14px; border-radius: 999px; }
  .sub { color: #c9bdf0; margin-top: 12px; font-size: 14px; }
  .card { background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.14);
          border-radius: 16px; padding: 20px; margin-top: 18px; }
  .card h2 { font-size: 17px; margin-bottom: 14px; }
  .people { display: flex; gap: 12px; flex-wrap: wrap; }
  .person { flex: 1 1 180px; background: rgba(255,255,255,.07); border-radius: 12px;
            padding: 16px; text-align: center; }
  .person .emoji { font-size: 34px; }
  .person .name { font-weight: 600; margin: 8px 0 4px; font-size: 15px; }
  .person .role { color: #c9bdf0; font-size: 13px; }
  ul.res { list-style: none; }
  ul.res li { padding: 10px 2px; border-bottom: 1px solid rgba(255,255,255,.1);
              display: flex; justify-content: space-between; gap: 14px; flex-wrap: wrap; }
  ul.res li:last-child { border-bottom: none; }
  ul.res .detail { color: #c9bdf0; font-size: 13px; }
  .counts { display: flex; gap: 12px; flex-wrap: wrap; }
  .count { flex: 1 1 200px; text-align: center; background: rgba(255,255,255,.07);
           border-radius: 12px; padding: 18px 12px; }
  .count .days { font-size: 40px; font-weight: 700; color: #ffd166; }
  .count .label { margin-top: 6px; font-size: 14px; }
  .count .date { color: #c9bdf0; font-size: 12px; margin-top: 2px; }
  footer { text-align: center; color: #9d8fd0; font-size: 12px; margin-top: 28px; }
  a { color: #ffd166; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <div class="cookie">🍪</div>
    <h1>曲奇 (Railway) 上线啦</h1>
    <span class="online">● 运行中</span>
    <p class="sub">甜甜圈的免费服务器员工，24 小时在线干活</p>
  </div>

  <div class="card">
    <h2>🏠 甜甜圈办公室</h2>
    <div class="people">
      <div class="person"><div class="emoji">🍩</div><div class="name">甜甜圈</div><div class="role">老板</div></div>
      <div class="person"><div class="emoji">🥐</div><div class="name">可颂 (gemini-3.6-flash-low)</div><div class="role">程序员</div></div>
      <div class="person"><div class="emoji">🍪</div><div class="name">曲奇 (Railway)</div><div class="role">服务器</div></div>
    </div>
  </div>

  <div class="card">
    <h2>🎁 免费资源清单</h2>
    <ul class="res">
      <li><span>Colab 免费显卡</span><span class="detail">Tesla T4 约 15GB 显存，已试通</span></li>
      <li><span>Railway 本站</span><span class="detail">曲奇状态站，正在运行</span></li>
      <li><span>Koyeb</span><span class="detail">已注册，待部署</span></li>
      <li><span>Altare</span><span class="detail">待手机验证</span></li>
    </ul>
  </div>

  <div class="card">
    <h2>⏳ 倒数</h2>
    <div class="counts">
      <div class="count"><div class="days" id="d-exam">-</div><div class="label">科目二考试</div><div class="date">2026-12-14</div></div>
      <div class="count"><div class="days" id="d-trip">-</div><div class="label">新疆出发</div><div class="date">2026-12-27</div></div>
    </div>
  </div>

  <footer>曲奇 (Railway) · 健康检查 <a href="/health">/health</a> · 状态数据 <a href="/api/status">/api/status</a></footer>
</div>
<script>
  function daysUntil(dateStr) {
    var now = new Date();
    var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var parts = dateStr.split("-");
    var target = new Date(+parts[0], +parts[1] - 1, +parts[2]);
    return Math.round((target - today) / 86400000);
  }
  function render(id, dateStr) {
    var d = daysUntil(dateStr);
    document.getElementById(id).textContent = d > 0 ? d + " 天" : (d === 0 ? "就是今天" : "已过");
  }
  render("d-exam", "2026-12-14");
  render("d-trip", "2026-12-27");
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        if path == "/":
            self._send(200, HTML, "text/html; charset=utf-8")
        elif path == "/health":
            self._send(200, json.dumps({"status": "ok"}), "application/json; charset=utf-8")
        elif path == "/api/status":
            payload = dict(STATUS)
            payload["server_time"] = datetime.now(CST).isoformat(timespec="seconds")
            self._send(200, json.dumps(payload, ensure_ascii=False), "application/json; charset=utf-8")
        else:
            self._send(404, json.dumps({"error": "not found"}), "application/json; charset=utf-8")

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"曲奇状态站监听 0.0.0.0:{port}", flush=True)
    server.serve_forever()
