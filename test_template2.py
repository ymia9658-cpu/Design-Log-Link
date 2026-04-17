import requests
for sid in ["194048702", "194062103", "194398391"]:
    res = requests.get(f"https://api-market.gaoding.com/api/templates/{sid}")
    print(res.status_code)
