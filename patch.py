import re

with open('generate_insight.py', 'r') as f:
    content = f.read()

# We want to find the section starting with "    # 解决真实接口由于下载状态过滤等原因导致样本量太小的问题"
# and replace it up to "    # 如果有真实数据，直接返回"

start_str = "    # 解决真实接口由于下载状态过滤等原因导致样本量太小的问题"
end_str = "    # 如果有真实数据，直接返回"

start_idx = content.find(start_str)
end_idx = content.find(end_str)

if start_idx != -1 and end_idx != -1:
    new_content = content[:start_idx] + """    # 【重大更新】：为了确保数据的绝对真实性和不重复性，彻底移除 Mock 数据强制填充逻辑。
    # 无论最终过滤出多少条数据（哪怕只有几十条），都只展示真实数据，避免出现大量重复图片的低级错误。
    
    # 如果有真实数据，直接返回
""" + content[end_idx + len(end_str):]
    with open('generate_insight.py', 'w') as f:
        f.write(new_content)
    print("Patch applied successfully.")
else:
    print("Strings not found.")
