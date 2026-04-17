import requests
from collections import Counter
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
    "user-agent": "Mozilla/5.0"
}
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params={"source_id":"194048702", "page_size":"100", "page_num":"1"}, headers=headers)
items = res.json().get("data", {}).get("list", [])
print(Counter([i.get('channel_name','') for i in items]).most_common(20))
