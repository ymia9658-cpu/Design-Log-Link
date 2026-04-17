import requests
import json
headers = {"Origin": "https://www.gaoding.com"}
for sid in ["194048702", "194062103", "194398391"]:
    res = requests.get(f"https://www.gaoding.com/api/v2/templates/{sid}", headers=headers)
    print(f"--- {sid} ---")
    if res.status_code == 200:
        data = res.json()
        print(data.get("title", ""))
        print(data.get("keywords", ""))
        print(data.get("tags", []))
    else:
        print(res.status_code, res.text)
