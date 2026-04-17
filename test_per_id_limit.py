from generate_insight import fetch_data_by_dimensions
from collections import Counter

items, _ = fetch_data_by_dimensions("194048702,194048702", "", "", "", "全部", 5)
counts = Counter([item["source_id"] for item in items])
print("total", len(items))
print("counts", dict(counts))
