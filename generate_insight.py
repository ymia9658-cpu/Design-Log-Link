import os
import requests
import datetime
from pathlib import Path
from dotenv import load_dotenv

# ========== 1. 环境变量加载 ==========
try:
    from dotenv import load_dotenv
    ENV_PATH = Path(__file__).resolve().parent / ".env"
    load_dotenv(dotenv_path=ENV_PATH)
except ImportError:
    pass

GAODING_AUTH = os.getenv("GAODING_AUTH", "")
GAODING_COOKIE = os.getenv("GAODING_COOKIE", "")

def normalize_text(value):
    if value is None:
        return ""
    return str(value).strip().replace(" ", "")

def channel_matches(selected_channel, item_channel):
    selected = normalize_text(selected_channel)
    current = normalize_text(item_channel)
    if not selected:
        return True
    alias_map = {
        "国内版-WEB": ["国内版-WEB"],
        "国内版-Android": ["国内版-Android"]
    }
    candidates = alias_map.get(selected, [selected])
    return any(candidate in current for candidate in candidates)

def format_timestamp(ts_str):
    """确保时间戳返回 10位整型（秒），如果无效则返回 0 或 None"""
    if not ts_str:
        return None
    try:
        ts = int(ts_str)
        if ts > 10000000000:
            ts = ts // 1000
        return ts
    except:
        return None

def fetch_data_by_dimensions(source_id_str: str, start_time: str, end_time: str, channel: str, download_status: str, fetch_limit: int = 100, result_mode: str = "dedupe") -> tuple:
    """
    极简版：只负责纯粹的、全量的数据拉取与精准过滤。
    绝不掺杂任何复杂的 AI 分析、模拟数据或花哨的规则。
    """
    raw_source_ids = source_id_str.replace("，", ",").replace("\n", ",").replace(" ", ",").split(",")
    source_ids = []
    seen_source_ids = set()
    for sid in raw_source_ids:
        sid = sid.strip()
        if not sid or sid in seen_source_ids:
            continue
        seen_source_ids.add(sid)
        source_ids.append(sid)
    if not source_ids:
        return [], {}
        
    start_ts = format_timestamp(start_time)
    end_ts = format_timestamp(end_time)
    
    dimensions = {
        "source_ids": source_ids,
        "requested_source_count": len(source_ids),
        "start_time": start_ts,
        "end_time": end_ts,
        "channel": channel if channel else "全渠道",
        "download_status": download_status if download_status else "全部状态",
        "result_mode": result_mode if result_mode else "dedupe"
    }
    
    all_items = []
    seen_items = set()
    normalized_channel = normalize_text(channel)
    matched_source_ids = set()
    
    auth_token = GAODING_AUTH.replace("Bearer ", "").strip() if GAODING_AUTH else ""
    headers = {
        "Authorization": auth_token,
        "Cookie": GAODING_COOKIE,
        "Origin": "https://market.gaoding.com",
        "Referer": "https://market.gaoding.com/",
        "x-business-id": "13",
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
    }
    
    # 我们将每次请求的 page_size 设为 100，最大深度设为 100 页（拉取 10000 条原始数据），
    # 以确保无论用户在什么时间范围内，我们都能像吸尘器一样把底层的真实记录全吸上来。
    page_size = min(100, fetch_limit)
    max_pages = 100
    
    for sid in source_ids:
        print(f"🚀 极简抓取引擎启动 -> 目标模板 ID: {sid}, 准备深度下钻...")
        per_id_count = 0
        
        for page_num in range(1, max_pages + 1):
            params = {
                "page_num": str(page_num),
                "page_size": str(page_size),
                "source_id": sid,
            }
            
            real_api_url = "https://api-market.gaoding.com/omp/user/templates"
            try:
                res = requests.get(real_api_url, params=params, headers=headers)
                if res.status_code != 200:
                    print(f"❌ 接口请求失败 ({sid} 页码 {page_num}): 状态码 {res.status_code}, 返回: {res.text}")
                    break
                    
                data = res.json()
                raw_items = data if isinstance(data, list) else data.get("data", {}).get("list", [])
                
                if not raw_items:
                    print(f"⚠️ {sid} 的原始数据已全部拉取完毕 (页码 {page_num})。")
                    break
                    
                for item in raw_items:
                    created_time = int(item.get("created_time", 0))
                    
                    # 1. 极严苛的本地时间拦截
                    if end_ts and created_time > end_ts:
                        continue # 太新，不要
                        
                    if start_ts and created_time < start_ts:
                        continue

                    item_channel = item.get("channel_name", "")
                    if not channel_matches(normalized_channel, item_channel):
                        continue
                        
                    # 2. 状态拦截
                    download_count = int(item.get("download_count", 0))
                    current_status = "完稿导出" if download_count > 0 else "仅保存"
                    
                    if download_status and download_status != "全部状态" and download_status != "全部":
                        # 支持模糊匹配，例如用户选 "完稿导出 (真..." 也能匹配上
                        if current_status not in download_status:
                            continue
                            
                    # 3. 过滤出有效数据
                    preview_obj = item.get("preview", {})
                    preview_url = preview_obj.get("url") if isinstance(preview_obj, dict) else ""
                    if not preview_url:
                        preview_url = item.get("preview_url") or item.get("cover_url")
                    if not preview_url: 
                        continue

                    dedupe_key = str(item.get("id") or "").strip()
                    if not dedupe_key:
                        dedupe_key = preview_url.strip()
                    if result_mode != "raw":
                        if dedupe_key in seen_items:
                            continue
                        seen_items.add(dedupe_key)
                    
                    # 转换时间戳为可读格式
                    dt_obj = datetime.datetime.fromtimestamp(created_time)
                    readable_time = dt_obj.strftime('%Y-%m-%d %H:%M:%S')
                    
                    item_to_append = {
                        "id": str(item.get("id", "")),
                        "user_id": str(item.get("user_id", "")),
                        "source_id": sid,
                        "preview_url": preview_url,
                        "title": item.get("title", "未命名作品"),
                        "download_status": current_status,
                        "download_count": download_count,
                        "created_time_str": readable_time,
                        "created_time_ts": created_time,
                        "channel_name": item_channel
                    }
                    
                    all_items.append(item_to_append)
                    matched_source_ids.add(sid)
                    per_id_count += 1
                    
                    # 单个内容 ID 的拉取上限控制
                    if per_id_count >= fetch_limit:
                        break
                        
                # 检查跳出条件
                if per_id_count >= fetch_limit:
                    print(f"✅ 内容 ID {sid} 已达到你设定的拉取上限 ({fetch_limit}条)，停止拉取该 ID。")
                    break
                    
            except Exception as e:
                print(f"❌ 请求发生异常 ({sid} 页码 {page_num}): {e}")
                break

    if all_items:
         print(f"🎉 极简抓取任务圆满完成，共为你提取到 {len(all_items)} 条纯粹的原始作图记录！")
    else:
         print("⚠️ 报告：在指定的时间和状态范围内，没有找到任何真实的作图记录。")
         
    dimensions["matched_source_ids"] = sorted(list(matched_source_ids))
    dimensions["matched_source_count"] = len(matched_source_ids)
    return all_items, dimensions

def generate_global_report(items: list) -> dict:
    """
    因为不需要深度分析，所以这个函数被彻底掏空，
    仅仅返回原始数据供前端渲染瀑布流即可。
    """
    return {
        "summary": {
            "total_images": len(items)
        },
        "industries": [] # 废弃庞大的表格数据
    }
