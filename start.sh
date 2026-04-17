#!/bin/sh

set -e

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "未检测到 python3，请先安装 Python 3.9 或更高版本。"
  exit 1
fi

if [ ! -f ".env" ]; then
  echo "未找到 .env，正在从 .env.example 创建模板文件。"
  cp .env.example .env
  echo "请先打开 .env，填入自己的 GAODING_AUTH 和 GAODING_COOKIE，再重新运行。"
  exit 1
fi

echo "正在检查依赖..."
if ! python3 - <<'PY'
missing = []
for mod in ("flask", "flask_cors", "requests", "dotenv", "jinja2"):
    try:
        __import__(mod)
    except Exception:
        missing.append(mod)
if missing:
    raise SystemExit(",".join(missing))
PY
then
  echo "正在安装依赖..."
  python3 -m pip install -r requirements.txt
fi

echo "本地服务启动中..."
echo "浏览器访问: http://127.0.0.1:5001/"
python3 app.py
