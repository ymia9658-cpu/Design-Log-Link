from generate_insight import fetch_data_by_dimensions

items, _ = fetch_data_by_dimensions("194048702", "", "", "", "全部状态", 300)
print(f"Total: {len(items)}")
