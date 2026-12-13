# 曲奇 (Railway) 状态站

零依赖 Python 标准库 HTTP 小服务，给甜甜圈的免费服务器员工「曲奇 (Railway)」派的第一个活：
一个中文状态页，展示办公室三人、免费资源清单和科目二/新疆倒数。

## 路径

- `/` 中文状态页（倒数由前端 JS 动态计算）
- `/health` 返回 JSON `{"status":"ok"}`
- `/api/status` 返回 JSON 状态数据（办公室、免费资源、倒数日期、服务器时间）

## 本地运行

```bash
cd quqi-service
python3 server.py            # 默认端口 8000
PORT=9000 python3 server.py  # 指定端口
```

然后访问 http://localhost:8000/

## 部署到 Railway

服务监听环境变量 `PORT`（默认 8000），Railway 会自动注入 `PORT`，无需改代码。
`Procfile` 已写好启动命令：`web: python3 server.py`。

任选一种方式：

1. **GitHub 部署**：把本目录推到一个 GitHub 仓库，在 Railway 控制台
   New Project → Deploy from GitHub repo 选中仓库，Railway 自动识别 Procfile 部署；
   部署后在 Settings → Networking 里 Generate Domain 拿到公开网址。
2. **Railway CLI**：在装有 Railway CLI 的机器上登录后，在本目录执行 `railway up`。
3. **空项目上传**：Railway 控制台 New Project → Empty Project，再按提示上传/连接代码。

注意：只用免费额度，不绑卡、不点付费升级；生成域名后把网址记下来，
用 `/health` 确认服务活着。

## 说明

- 只用 Python 3 标准库（`http.server`），无第三方依赖、无需 `requirements.txt`。
- 无数据库、无状态，重启不丢数据（页面内容写死在 `server.py` 里，改内容改代码重新部署）。
