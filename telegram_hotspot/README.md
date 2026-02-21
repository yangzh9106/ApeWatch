# Telegram 财经频道采集后台（脚手架）

这是一个可直接启动的最小版本，包含：

- `collector.py`：通过 Telethon 监听你订阅的频道消息并入库
- `api.py`：FastAPI 提供最近消息与统计接口
- SQLite 默认存储（可切换 PostgreSQL）
- 基于关键词的简单标签告警

## 1. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r telegram_hotspot/requirements.txt
```

## 2. 配置环境变量

```bash
cp telegram_hotspot/.env.example .env
# 编辑 .env 填写 TG_API_ID / TG_API_HASH
set -a && source .env && set +a
```

> `TG_CHANNELS` 为空时会监听你当前账号可访问的全部会话；建议生产环境始终设置白名单。

## 3. 启动采集服务

```bash
set -a && source .env && set +a
python -m telegram_hotspot.collector
```

首次运行会提示输入手机号和验证码，生成本地 session 文件。

## 4. 启动查询 API

```bash
set -a && source .env && set +a
uvicorn telegram_hotspot.api:app --host 0.0.0.0 --port 8000
```

## 5. 关键接口

- `GET /health`：健康检查
- `GET /messages?limit=50`：查看最新消息
- `GET /stats`：查看总消息量、命中标签量

## PostgreSQL 切换示例

把 `DATABASE_URL` 改为：

```env
DATABASE_URL=postgresql+psycopg://user:password@127.0.0.1:5432/finance_feed
```

然后额外安装驱动：

```bash
pip install psycopg[binary]
```
