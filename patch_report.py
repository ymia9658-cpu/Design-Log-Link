import re

with open('generate_insight.py', 'r') as f:
    content = f.read()

old_func = """def generate_global_report(items: list) -> dict:"""
new_func = """def generate_global_report(items: list) -> dict:
    \"\"\"根据抓取到的所有数据，生成符合「图片行业物料识别」规范的报告\"\"\"
    report_dict = {}
    total = len(items)
    if total == 0:
        return {"summary": {}, "industries": []}
        
    for item in items:
        # 主维度替换为 level1_industry
        ind = item.get("level1_industry", "通用行业")
        status = item.get("download_status", "仅保存")
        
        if ind not in report_dict:
            report_dict[ind] = {
                "count": 0,
                "download_count": 0,
                "cases": [],
                "material_types": [],
                "content_types": [],
                "annotations": []
            }
            
        r = report_dict[ind]
        r["count"] += 1
        
        m_type = item.get("material_type")
        c_type = item.get("content_type")
        if m_type: r["material_types"].append(m_type)
        if c_type: r["content_types"].append(c_type)
        
        anno = item.get("annotation", {})
        if anno.get("refined_judgement"):
            r["annotations"].append(anno["refined_judgement"])
            
        if status == "完稿导出":
            r["download_count"] += 1
            
        if len(r["cases"]) < 16:
            r["cases"].append(item)
                    
    industries_list = []
    industry_stats = []
    total_downloads = 0
    unique_users = set([item["user_id"] for item in items if item.get("user_id")])
    
    from collections import Counter
    for ind, data in report_dict.items():
        data["cases"] = data["cases"][:16]
        
        top_materials = [x[0] for x in Counter(data["material_types"]).most_common(2)]
        top_contents = [x[0] for x in Counter(data["content_types"]).most_common(2)]
        top_annotations = [x[0] for x in Counter(data["annotations"]).most_common(2)]
        
        mat_str = "、".join(top_materials) if top_materials else "常规海报"
        con_str = "、".join(top_contents) if top_contents else "通用内容"
        anno_str = "【细分诊断】" + "；".join(top_annotations) if top_annotations else "【细分诊断】无特定倾向"
        
        percent_val = (data['count'] / total) * 100
        percent_str = f"{percent_val:.1f}%"
        is_general = (ind == "通用行业")
        
        industries_list.append({
            "name": ind,
            "is_general": is_general,
            "count": data["count"],
            "percent": percent_str,
            "percent_val": percent_val,
            "material_type": mat_str,
            "content_type": con_str,
            "annotation": anno_str,
            "cases": data["cases"]
        })
        
        industry_stats.append({
            "name": ind,
            "count": data["count"],
            "percent": percent_str,
            "core_need": con_str
        })
        
        total_downloads += data["download_count"]

    industries_list.sort(key=lambda x: (x["is_general"], -x["percent_val"]))
    industry_stats.sort(key=lambda x: -x["count"])
    
    base_industry = industry_stats[0]["name"] if industry_stats else "各行业"
    opp_industry = industry_stats[1]["name"] if len(industry_stats) > 1 else "通用场景"
    
    final_report = {
        "summary": {
            "total_users": len(unique_users),
            "total_images": total,
            "total_downloads": total_downloads,
            "industry_stats": industry_stats,
            "base_insight": f"基本盘集中在【{base_industry}】等方向，这部分用户需求量大，转化明确。",
            "opportunity_insight": f"【{opp_industry}】等细分领域展现出强烈的高频分发诉求，具有极大的增长机会点。"
        },
        "industries": industries_list
    }
    
    return final_report
"""

start_idx = content.find(old_func)
if start_idx != -1:
    content = content[:start_idx] + new_func

with open('generate_insight.py', 'w') as f:
    f.write(content)
print("Patch 2 applied.")
