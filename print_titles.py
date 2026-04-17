import requests
from generate_insight import GAODING_AUTH, GAODING_COOKIE

headers = {
    "Authorization": GAODING_AUTH.replace("Bearer ", "").strip() if GAODING_AUTH else "",
    "Cookie": GAODING_COOKIE
}
ids = ["194048702","194062103","194398391","194234118","194095260","194165941"]
for sid in ids:
    params = {"page_num": "1", "page_size": "1", "source_id": sid}
    res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
    items = res.json() if isinstance(res.json(), list) else res.json().get("data", {}).get("list", [])
    title = items[0].get("title", "") if items else "No items"
    print(f"{sid}: {title}")
