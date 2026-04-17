from collections import Counter
from generate_insight import fetch_data_by_dimensions

items_all, _ = fetch_data_by_dimensions("194048702,194048702", "", "", "", "全部", 5)
print("dedupe_input_total", len(items_all))
print("dedupe_input_counts", dict(Counter(item["source_id"] for item in items_all)))
print("unique_ids", len({item['id'] for item in items_all}))

items_channel, _ = fetch_data_by_dimensions("194048702", "", "", "花瓣-CN|国内版-WEB", "全部", 5)
print("channel_total", len(items_channel))
print("channel_names", sorted({item.get('channel_name', '') for item in items_channel}))

items_time, _ = fetch_data_by_dimensions("194048702", "1775628600", "1775628900", "", "全部", 5)
print("time_total", len(items_time))
if items_time:
    print("time_range", min(i['created_time_ts'] for i in items_time), max(i['created_time_ts'] for i in items_time))
