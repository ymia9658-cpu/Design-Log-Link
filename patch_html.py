import re

with open('insight_report.html', 'r') as f:
    content = f.read()

# 移除上方的 <div class="report-container">，只保留作图列表
start_str = '<!-- 顶部的深度分析报告区 -->'
end_str = '<!-- 底部：所有抓取到的作图记录瀑布流 -->'

start_idx = content.find(start_str)
end_idx = content.find(end_str)

if start_idx != -1 and end_idx != -1:
    content = content[:start_idx] + content[end_idx:]

# 修改 renderReport 函数为空，因为不需要渲染图表了
old_render = """function renderReport(reportData) {"""
new_render = """function renderReport(reportData) {
    // 极简版已移除顶部图表渲染
"""
start_render = content.find(old_render)
if start_render != -1:
    end_render = content.find("function renderRecords", start_render)
    if end_render != -1:
        content = content[:start_render] + new_render + "}\n\n" + content[end_render:]
        
with open('insight_report.html', 'w') as f:
    f.write(content)
print("HTML patched.")
