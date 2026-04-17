import requests
import json
from generate_insight import GAODING_COOKIE, GAODING_AUTH
import time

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

params = {
    "page_num": "1",
    "page_size": "10",
    "source_id": "194048702",
}

print("Testing without time params:")
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
if isinstance(data, list):
    items = data
else:
    items = data.get("data", {}).get("list", [])
print(f"Fetched {len(items)} items. First item created_time:", items[0].get("created_time") if items else "N/A")

print("Testing with create_start_time (sec):")
params["create_start_time"] = "1746106440"
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
if isinstance(data, list):
    items = data
else:
    items = data.get("data", {}).get("list", [])
print(f"Fetched {len(items)} items. First item created_time:", items[0].get("created_time") if items else "N/A")

print("Testing with create_start_time (ms):")
params["create_start_time"] = "1746106440000"
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
if isinstance(data, list):
    items = data
else:
    items = data.get("data", {}).get("list", [])
print(f"Fetched {len(items)} items. First item created_time:", items[0].get("created_time") if items else "N/A")

