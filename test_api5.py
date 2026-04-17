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
    "page_size": "100",
    "source_id": "194048702",
    "create_start_time": "1746106440",
    "create_end_time": "1748266440"
}
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
if isinstance(data, list):
    items = data
else:
    items = data.get("data", {}).get("list", [])

print(f"With params (sec), fetched {len(items)} items.")
if items:
    print("First:", items[0].get("created_time"))

params["create_start_time"] = "1746106440000"
params["create_end_time"] = "1748266440000"
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
if isinstance(data, list):
    items = data
else:
    items = data.get("data", {}).get("list", [])
print(f"With params (ms), fetched {len(items)} items.")
if items:
    print("First:", items[0].get("created_time"))

