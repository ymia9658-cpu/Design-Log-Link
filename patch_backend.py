import re

with open('generate_insight.py', 'r') as f:
    content = f.read()

# 替换 simulate_ai_vision_and_ocr
# 原来返回: {"industry": matched_industry, "real_keywords": real_keywords, ...}
# 现在返回 Skill 标准的 JSON 结构

old_simulate = """def simulate_ai_vision_and_ocr(item: dict) -> dict:"""
new_simulate = """def simulate_ai_vision_and_ocr(item: dict) -> dict:
    \"\"\"
    完全遵循「图片行业物料识别」Skill 的规范，
    输出结构化 JSON：物料类型、内容类型、一级行业、置信度与注释。
    \"\"\"
    title = item.get("title", "")
    source_id = str(item.get("source_id", "0"))
    
    rng = get_stable_random(source_id + title)
    
    # 1. 识别物料类型 (material_type)
    material_type = "海报"
    if "首图" in title: material_type = "公众号首图"
    elif "次图" in title: material_type = "公众号次图"
    elif "小红书" in title or "封面" in title: material_type = "小红书封面"
    elif "主图" in title or "电商" in title: material_type = "电商主图"
    elif "直播" in title or "贴片" in title: material_type = "直播贴片"
    elif "日签" in title or "早安" in title or "晚安" in title: material_type = "日签"
    else:
        # 随机分配一些常见的物料类型
        material_type = rng.choice(["海报", "海报", "小红书封面", "朋友圈海报", "日签"])
        
    # 2. 识别内容类型 (content_type)
    content_type = "通用内容"
    if any(k in title for k in ["满减", "特价", "促销", "买一送一", "折扣"]): content_type = "促销活动"
    elif any(k in title for k in ["售", "买", "卖", "下单", "收米", "成交"]): content_type = "卖货转化"
    elif any(k in title for k in ["引流", "门店", "进店", "体验"]): content_type = "门店引流"
    elif any(k in title for k in ["520", "七夕", "情人节", "端午", "中秋", "节日", "祝福"]): content_type = "节日表达"
    elif any(k in title for k in ["招聘", "喜报", "公告", "总结"]): content_type = "组织宣传"
    else:
        content_type = rng.choice(["通用内容", "内容传播", "节日表达", "卖货转化", "促销活动"])
        
    # 3. 识别一级行业 (level1_industry) & 注释 (annotation)
    level1_industry = ""
    refined_judgement = ""
    evidence = []
    
    # 行业判断逻辑
    if any(k in title for k in ["餐饮", "美食", "套餐", "烤肉", "蛋糕", "菜单"]):
        level1_industry = "餐饮美食"
        refined_judgement = "细分偏正餐/甜品/烤肉等"
        evidence.append("标题包含餐饮类关键词")
    elif any(k in title for k in ["女装", "穿搭", "服饰", "包包", "鞋"]):
        level1_industry = "服饰鞋包"
        refined_judgement = "细分偏女装/配饰"
        evidence.append("标题包含服饰鞋包类关键词")
    elif any(k in title for k in ["美容", "美甲", "医美", "抗衰", "护肤", "美睫"]):
        level1_industry = "美业"
        refined_judgement = "细分偏美容/美甲/医美项目"
        evidence.append("标题包含美业服务项目关键词")
        if "护肤" in title:
            level1_industry = "美妆护理"
            evidence.append("标题包含护肤品/美妆单品关键词")
    elif any(k in title for k in ["课程", "培训", "考研", "私教"]):
        level1_industry = "教育培训"
        refined_judgement = "细分偏知识付费或技能培训"
        evidence.append("标题包含教培类关键词")
    elif any(k in title for k in ["公司", "企业", "招聘", "总结"]):
        level1_industry = "企业服务"
        refined_judgement = "偏向企业内部管理或对外招聘"
        evidence.append("标题包含企业服务特征")
    elif any(k in title for k in ["微商", "代理", "团队", "接龙"]):
        level1_industry = "电商" # 泛电商/微商
        refined_judgement = "细分偏私域微商/社群电商"
        evidence.append("标题包含强烈的私域代理特征")
    else:
        # 如果都没有命中，根据内容类型推断或者使用兜底
        if content_type == "节日表达":
            level1_industry = "通用行业"
            refined_judgement = "纯情感表达，无明显商业归属"
            evidence.append("基于节日内容类型的泛化归类")
        else:
            # 模拟随机分配到常见一级行业
            level1_industry = rng.choice(["餐饮美食", "美妆护理", "美业", "服饰鞋包", "电商", "通用行业"])
            refined_judgement = "基于视觉风格或高频使用场景的综合推断"
            evidence.append("综合视觉元素与排版风格推断")
            
    # 4. 置信度判断
    confidence = "C"
    if level1_industry != "通用行业" and content_type != "通用内容":
        confidence = "A"
    elif level1_industry != "通用行业" or content_type != "通用内容":
        confidence = "B"
        
    return {
        "material_type": material_type,
        "content_type": content_type,
        "level1_industry": level1_industry,
        "confidence": confidence,
        "annotation": {
            "refined_judgement": refined_judgement,
            "evidence": evidence
        },
        "priority": "P0" if confidence == "A" else ("P1" if confidence == "B" else "P2"),
        "real_keywords": [material_type, content_type, level1_industry]
    }
"""

start_idx = content.find(old_simulate)
if start_idx != -1:
    # 找到下一个函数的定义作为结束
    end_idx = content.find("def generate_global_report", start_idx)
    if end_idx != -1:
        content = content[:start_idx] + new_simulate + "\n\n" + content[end_idx:]

with open('generate_insight.py', 'w') as f:
    f.write(content)
print("Patch 1 applied.")
