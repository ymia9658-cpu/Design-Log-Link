from generate_insight import fetch_data_by_dimensions, generate_global_report
fetched_items, _ = fetch_data_by_dimensions(
    source_id_str="194398391",
    start_time="",
    end_time="",
    channel="",
    download_status="",
    fetch_limit=500
)
try:
    generate_global_report(fetched_items)
    print("Success")
except Exception as e:
    print(f"Error: {e}")
