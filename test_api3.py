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

# The time parameters the user passed: start_time=1746106440&end_time=1748266440
# Let's see what the API returns.

params = {
    "page_num": "1",
    "page_size": "100",
    "source_id": "194126178",
    "create_start_time": "1746106440",
    "create_end_time": "1748266440"
}
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
if isinstance(data, list):
    items = data
else:
    items = data.get("data", {}).get("list", [])

print(f"Fetched {len(items)} items from API.")

valid_items = []
older_data = False
for item in items:
    created_time = int(item.get("created_time", 0))
    download_count = int(item.get("download_count", 0))
    if created_time > 1748266440:
        continue
    if created_time < 1746106440:
        older_data = True
        continue
    if download_count > 0:
        valid_items.append(item)
        
print(f"Valid items after time/download filtering: {len(valid_items)}")
print(f"Older data reached? {older_data}")

