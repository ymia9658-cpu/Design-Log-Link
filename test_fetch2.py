from generate_insight import fetch_data_by_dimensions
items, _ = fetch_data_by_dimensions(
    source_id_str="194048702",
    start_time="",
    end_time="",
    channel="",
    download_status="",
    fetch_limit=100
)
print(f"Fetched {len(items)} items without status filter")
downloads = sum(1 for i in items if i['download_status'] == '完稿导出')
print(f"Downloads: {downloads}")
