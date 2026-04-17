import requests
from generate_insight import GAODING_COOKIE, GAODING_AUTH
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
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params={"source_id":"194048702", "page_size": "20"}, headers=headers)
data = res.json()
items = data if isinstance(data, list) else data.get("data", {}).get("list", [])
print(f"Total: {len(items)}")
for i in items:
    print(f"ID: {i.get('id')} - download_count: {i.get('download_count')}, status: {i.get('status')}")
