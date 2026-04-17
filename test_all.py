from generate_insight import fetch_data_by_dimensions, generate_global_report
# Test 1: Real API with legacy download_status
items, _ = fetch_data_by_dimensions(
    source_id_str="194048702",
    start_time="",
    end_time="",
    channel="",
    download_status="已下载",
    fetch_limit=100
)
print(f"Test 1: Real API items count: {len(items)}")
if items:
    print(f"Test 1 status check: {items[0]['download_status']}")

# Test 2: Fallback Mock data
items_mock, _ = fetch_data_by_dimensions(
    source_id_str="invalid_id_99999",
    start_time="",
    end_time="",
    channel="",
    download_status="已下载",
    fetch_limit=10
)
print(f"Test 2: Mock items count: {len(items_mock)}")

# Test 3: generate_global_report on Mock data
try:
    report = generate_global_report(items_mock)
    print("Test 3: generate_global_report on mock data SUCCESS")
except Exception as e:
    print(f"Test 3: FAILED with {e}")
