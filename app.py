import json
import html
import hashlib
import time
from pathlib import Path
from uuid import uuid4
from urllib.parse import quote

import requests
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from generate_insight import (
    GAODING_AUTH,
    GAODING_COOKIE,
    fetch_data_by_dimensions,
    generate_global_report,
)

app = Flask(__name__)
CACHE_DIR = Path(__file__).resolve().parent / "generated_galleries"
CACHE_DIR.mkdir(exist_ok=True)
IMAGE_CACHE_DIR = Path(__file__).resolve().parent / "cache_images"
IMAGE_CACHE_DIR.mkdir(exist_ok=True)
IMAGE_CACHE_TTL_SECONDS = 3 * 24 * 60 * 60
IMAGE_CACHE_MAX_BYTES = 3 * 1024 * 1024 * 1024
IMAGE_CLEANUP_INTERVAL_SECONDS = 10 * 60
_last_image_cache_cleanup_at = 0.0
# 允许跨域，方便 HTML 文件直接调用
CORS(app)

def build_proxy_preview_url(raw_url):
    raw_url = str(raw_url or "").strip()
    if not raw_url:
        return ""
    return f"/image-cache?url={quote(raw_url, safe='')}"

def resolve_display_preview_url(preview_url, original_preview_url=""):
    preview_url = str(preview_url or "").strip()
    original_preview_url = str(original_preview_url or "").strip()
    remote_url = original_preview_url or (preview_url if preview_url.startswith(("http://", "https://")) else "")
    if remote_url:
        return build_proxy_preview_url(remote_url)
    return preview_url

def get_image_cache_paths(cache_key):
    return IMAGE_CACHE_DIR / f"{cache_key}.bin", IMAGE_CACHE_DIR / f"{cache_key}.json"

def read_image_cache_meta(meta_path):
    if not meta_path.exists():
        return {}
    try:
        return json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        return {}

def write_image_cache_meta(meta_path, payload):
    meta_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

def get_proxy_request_headers():
    auth_token = GAODING_AUTH.replace("Bearer ", "").strip() if GAODING_AUTH else ""
    headers = {
        "Origin": "https://market.gaoding.com",
        "Referer": "https://market.gaoding.com/",
        "accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "accept-language": "zh-CN,zh;q=0.9",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    }
    if auth_token:
        headers["Authorization"] = auth_token
    if GAODING_COOKIE:
        headers["Cookie"] = GAODING_COOKIE
    return headers

def maybe_cleanup_image_cache(force=False):
    global _last_image_cache_cleanup_at
    now = time.time()
    if not force and now - _last_image_cache_cleanup_at < IMAGE_CLEANUP_INTERVAL_SECONDS:
        return
    _last_image_cache_cleanup_at = now

    entries = []
    total_size = 0
    for data_path in IMAGE_CACHE_DIR.glob("*.bin"):
        meta_path = data_path.with_suffix(".json")
        if not meta_path.exists():
            data_path.unlink(missing_ok=True)
            continue
        try:
            stat = data_path.stat()
        except FileNotFoundError:
            continue
        if now - stat.st_mtime > IMAGE_CACHE_TTL_SECONDS:
            data_path.unlink(missing_ok=True)
            meta_path.unlink(missing_ok=True)
            continue
        total_size += stat.st_size
        entries.append((stat.st_mtime, stat.st_size, data_path, meta_path))

    if total_size <= IMAGE_CACHE_MAX_BYTES:
        return

    entries.sort(key=lambda item: item[0])
    for _, size, data_path, meta_path in entries:
        data_path.unlink(missing_ok=True)
        meta_path.unlink(missing_ok=True)
        total_size -= size
        if total_size <= IMAGE_CACHE_MAX_BYTES:
            break

def localize_preview_items(items):
    localized_items = []
    for item in items:
        if not isinstance(item, dict):
            localized_items.append(item)
            continue
        raw_url = str(item.get("original_preview_url") or item.get("preview_url") or "").strip()
        localized_item = dict(item)
        localized_item["original_preview_url"] = raw_url
        localized_item["preview_url"] = resolve_display_preview_url(
            preview_url=item.get("preview_url", ""),
            original_preview_url=raw_url,
        )
        localized_items.append(localized_item)
    return localized_items

def normalize_gallery_items(raw_items):
    items = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        original_preview_url = str(item.get("original_preview_url") or "").strip()
        preview_url = resolve_display_preview_url(
            preview_url=item.get("preview_url", ""),
            original_preview_url=original_preview_url,
        )
        if not preview_url:
            continue
        items.append({
            "preview_url": preview_url,
            "original_preview_url": original_preview_url,
            "title": str(item.get('title', '未命名作品')).strip() or "未命名作品",
            "id": str(item.get('id', '')).strip(),
            "source_id": str(item.get('source_id', '')).strip()
        })
    return items

def build_gallery_html(items, title="用户作图分享画廊", desc_prefix="共"):
    cards_html = "".join(
        f'''
        <div class="card">
            <img src="{html.escape(resolve_display_preview_url(item.get("preview_url", ""), item.get("original_preview_url", "")), quote=True)}" alt="{html.escape(item.get("title", "未命名作品"), quote=True)}" loading="lazy">
            <div class="meta">
                <div>{html.escape(item.get("title", "未命名作品"))}</div>
                <div>ID: {html.escape(item.get("id", ""))}</div>
                <div>内容ID: {html.escape(item.get("source_id", ""))}</div>
            </div>
        </div>
        '''
        for item in items
    )
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <style>
        body {{
            margin: 0;
            padding: 24px;
            background: #f5f7fb;
            font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
        }}
        .header {{
            max-width: 1400px;
            margin: 0 auto 20px;
        }}
        .title {{
            font-size: 28px;
            font-weight: 700;
            color: #111827;
            margin-bottom: 8px;
        }}
        .desc {{
            color: #4b5563;
            font-size: 14px;
        }}
        .grid {{
            max-width: 1400px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
            gap: 16px;
        }}
        .card {{
            background: #fff;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
        }}
        .card img {{
            display: block;
            width: 100%;
            aspect-ratio: 2 / 3;
            object-fit: cover;
            background: #e5e7eb;
        }}
        .meta {{
            padding: 12px;
            font-size: 12px;
            color: #374151;
            line-height: 1.6;
            word-break: break-all;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div class="title">{html.escape(title)}</div>
        <div class="desc">{html.escape(desc_prefix)} {len(items)} 张图片，可直接作为可访问链接读取。</div>
    </div>
    <div class="grid">{cards_html}</div>
</body>
</html>'''

@app.route('/')
def index():
    """提供前端页面的访问入口"""
    return send_file('insight_report.html')

@app.route('/api/fetch', methods=['GET'])
def api_fetch():
    """
    供前端 HTML 看板调用的本地代理接口。
    接收前端参数，调用 generate_insight 中的逻辑去稿定拉取数据。
    """
    source_id = request.args.get('source_id', '')
    start_time = request.args.get('start_time', '')
    end_time = request.args.get('end_time', '')
    channel = request.args.get('channel', '')
    download_status = request.args.get('download_status', '')
    fetch_limit = request.args.get('fetch_limit', '100')
    result_mode = request.args.get('result_mode', 'dedupe')
    
    if not source_id:
        return jsonify({"success": False, "error": "查询失败: 内容ID为必填参数"}), 400
        
    try:
        # 复用我们已经写好的提取与分类核心逻辑
        fetched_items, dimensions = fetch_data_by_dimensions(
            source_id_str=source_id,
            start_time=start_time,
            end_time=end_time,
            channel=channel,
            download_status=download_status,
            fetch_limit=int(fetch_limit),
            result_mode=result_mode
        )
        
        fetched_items = localize_preview_items(fetched_items)

        # 动态生成新的报告
        global_report = generate_global_report(fetched_items)
        
        return jsonify({
            "success": True,
            "data": fetched_items,
            "report": global_report,
            "meta": dimensions
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/image-cache')
def image_cache():
    raw_url = str(request.args.get("url", "")).strip()
    if not raw_url:
        return "缺少图片地址", 400

    maybe_cleanup_image_cache()

    cache_key = hashlib.sha256(raw_url.encode("utf-8")).hexdigest()
    data_path, meta_path = get_image_cache_paths(cache_key)
    meta = read_image_cache_meta(meta_path)

    if data_path.exists():
        try:
            if time.time() - data_path.stat().st_mtime <= IMAGE_CACHE_TTL_SECONDS:
                data_path.touch()
                return send_file(
                    data_path,
                    mimetype=meta.get("content_type", "application/octet-stream"),
                    conditional=True,
                    max_age=IMAGE_CACHE_TTL_SECONDS,
                )
        except FileNotFoundError:
            pass

    temp_path = data_path.with_suffix(".tmp")
    try:
        with requests.get(raw_url, headers=get_proxy_request_headers(), stream=True, timeout=(10, 60)) as response:
            response.raise_for_status()
            with temp_path.open("wb") as temp_file:
                for chunk in response.iter_content(chunk_size=64 * 1024):
                    if chunk:
                        temp_file.write(chunk)
            temp_path.replace(data_path)
            meta = {
                "source_url": raw_url,
                "content_type": response.headers.get("Content-Type", "application/octet-stream"),
                "cached_at": int(time.time()),
            }
            write_image_cache_meta(meta_path, meta)
    except Exception as error:
        temp_path.unlink(missing_ok=True)
        return f"图片拉取失败: {error}", 502

    maybe_cleanup_image_cache(force=True)
    return send_file(
        data_path,
        mimetype=meta.get("content_type", "application/octet-stream"),
        conditional=True,
        max_age=IMAGE_CACHE_TTL_SECONDS,
    )

@app.route('/api/share-gallery', methods=['POST'])
def api_share_gallery():
    try:
        payload = request.get_json(silent=True) or {}
        raw_items = payload.get('items', [])
        if not isinstance(raw_items, list) or not raw_items:
            return jsonify({"success": False, "error": "没有可分享的图片数据"}), 400

        items = normalize_gallery_items(raw_items)
        if not items:
            return jsonify({"success": False, "error": "没有可分享的有效图片"}), 400

        gallery_id = uuid4().hex
        file_path = CACHE_DIR / f"{gallery_id}.json"
        file_path.write_text(json.dumps({"items": items}, ensure_ascii=False), encoding='utf-8')
        share_url = request.host_url.rstrip('/') + f"/gallery/{gallery_id}"
        return jsonify({"success": True, "share_url": share_url, "gallery_id": gallery_id, "count": len(items)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/export-gallery-html', methods=['POST'])
def api_export_gallery_html():
    try:
        payload = request.get_json(silent=True) or {}
        raw_items = payload.get('items', [])
        if not isinstance(raw_items, list) or not raw_items:
            return jsonify({"success": False, "error": "没有可导出的图片数据"}), 400

        items = normalize_gallery_items(raw_items)
        if not items:
            return jsonify({"success": False, "error": "没有可导出的有效图片"}), 400

        export_id = uuid4().hex
        file_name = f"用户作图分享画廊_{export_id[:8]}.html"
        file_path = CACHE_DIR / file_name
        file_path.write_text(build_gallery_html(items, title="用户作图分享画廊", desc_prefix="导出文件共"), encoding='utf-8')
        download_url = request.host_url.rstrip('/') + f"/generated-galleries/{file_name}"
        return jsonify({"success": True, "file_name": file_name, "download_url": download_url})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/gallery/<gallery_id>')
def gallery_page(gallery_id):
    file_path = CACHE_DIR / f"{gallery_id}.json"
    if not file_path.exists():
        return "分享链接不存在或已失效", 404

    payload = json.loads(file_path.read_text(encoding='utf-8'))
    items = payload.get("items", [])
    return build_gallery_html(items)

@app.route('/generated-galleries/<path:file_name>')
def generated_gallery_file(file_name):
    file_path = CACHE_DIR / file_name
    if not file_path.exists():
        return "导出文件不存在", 404
    return send_file(file_path, as_attachment=True, download_name=file_name)

if __name__ == '__main__':
    print("🚀 本地数据服务已启动！现在你可以在 HTML 页面中直接点击【查询】了。")
    app.run(port=5001, debug=True)
