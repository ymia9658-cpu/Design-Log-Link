import json
from generate_insight import GAODING_AUTH, GAODING_COOKIE
import requests

headers = {
    "Authorization": GAODING_AUTH.replace("Bearer ", "").strip() if GAODING_AUTH else "",
    "Cookie": GAODING_COOKIE,
    "Origin": "https://market.gaoding.com",
    "Referer": "https://market.gaoding.com/"
}
params = {"page_num": "1", "page_size": "5", "source_id": "194398391"}
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
items = data if isinstance(data, list) else data.get("data", {}).get("list", [])
if items:
    print(json.dumps(items[0], indent=2, ensure_ascii=False))
