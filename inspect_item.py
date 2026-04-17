import requests
import json

GAODING_COOKIE = "sa_uid=206f477b7074474775465e31846b04a8; x-zp-client-id=01b41cc2-98ed-4b2a-89a1-2dae8334dd16; gd_ab_vid=83d6a6db-5407-4f67-8e61-a0c32d4fc197; gd_ab_vid=83d6a6db-5407-4f67-8e61-a0c32d4fc197; acw_tc=0a4ad08417434771517402636e2f1fddf7a37174e9a38f7ce05a4ecb3f114c; aliyungf_tc=26f092497677c770c0c7a5542f602b9351ccff0ce089069d95f87b8f726dafcb; Hm_lvt_58bd9f40c74fb166d123bb0d17ec23f3=1743477153; HMACCOUNT=98436A18D3CA44CC; csrf_token=a4869c3a3bd4782bb07b7194f4749f7e; odin_tt=e36d4fbb1b9338f906f36dd65db019dfd3e75e138a0c20a40f89d0f41c30bd78a69e39785121b011d88926cc4cc16ec5bd2ec858bb612660a95cc72a912bb0ff03080b0fcb88a91c01e679a3b60e6f98; web_sid=9f92b7c6c4980eb216091871f30206105f96; smidV2=20250401111246197bc8a02cba6783859bb3cf4e00780d00f8df78eb8122c60; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%2267601995%22%2C%22first_id%22%3A%22195f1ab8ed83ab-0a42422eb7f4b8-17525637-2359296-195f1ab8ed9835%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfY29va2llX2lkIjoiMTk1ZjFhYjhlZDgzYWItMGE0MjQyMmViN2Y0YjgtMTc1MjU2MzctMjM1OTI5Ni0xOTVmMWFiOGVkOTgzNSIsIiRpZGVudGl0eV9sb2dpbl9pZCI6IjY3NjAxOTk1In0%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%24identity_login_id%22%2C%22value%22%3A%2267601995%22%7D%2C%22%24device_id%22%3A%22195f1ab8ed83ab-0a42422eb7f4b8-17525637-2359296-195f1ab8ed9835%22%7D; x-uid=67601995"
GAODING_AUTH = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhdWQiOiIxMDAwIiwiaXNzIjoiZ2FvZGluZyIsInN1YiI6IjY3NjAxOTk1IiwiZXhwIjoxNzQzNjUwMzk2LCJpYXQiOjE3NDM0Nzc1OTYsImp0aSI6ImIzOWVjMTczYWRlZTQ1OTZhMDdjOGUzN2YyNDQyZjEzIiwib3JpZ2luYWxfaWF0IjoxNzQzNDc3NTk2LCJ1c2VyX2lkIjoiNjc2MDE5OTUiLCJzY29wZXMiOlsib21wIl19.q_z8Hl_wH1G6a_5sW02aXn6R4j9Wd5iV12Z-dZ1y_Jg"

headers = {
    "Authorization": GAODING_AUTH.replace("Bearer ", "").strip(),
    "Cookie": GAODING_COOKIE,
    "Origin": "https://market.gaoding.com",
    "Referer": "https://market.gaoding.com/"
}
params = {"page_num": "1", "page_size": "5", "source_id": "194048702"}
res = requests.get("https://api-market.gaoding.com/omp/user/templates", params=params, headers=headers)
data = res.json()
raw_items = data if isinstance(data, list) else data.get("data", {}).get("list", [])
if raw_items:
    print(json.dumps(raw_items[0], indent=2, ensure_ascii=False))
else:
    print("No items")
