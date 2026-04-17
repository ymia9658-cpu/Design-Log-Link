import re

with open('insight_report.html', 'r') as f:
    content = f.read()

# 强制删除 report-container 整个区块
start_div = '<div class="report-container" id="reportContainer">'
end_div = '<!-- 底部：所有抓取到的作图记录瀑布流 -->'

start_idx = content.find(start_div)
end_idx = content.find(end_div)

if start_idx != -1 and end_idx != -1:
    content = content[:start_idx] + content[end_idx:]
    print("Report container removed.")
else:
    print("Report container not found or already removed.")
    
# 强制删除 Jinja 的 {% for ... %} 相关乱码
# 在最初的 template.html 中，下方其实有两套渲染逻辑：
# 一套是基于 Jinja 的 <div id="cardGrid"> ... {% for item in items %} ...
# 一套是基于 JS 的 fetchNewData -> renderRecords
# 因为我们完全改用前端 fetch 了，应该把 Jinja 的硬编码部分删掉，只保留一个空的 div 供 JS 渲染。

jinja_start = '{% for item in items %}'
jinja_end = '{% endfor %}'
grid_start = '<div id="cardGrid" style="display: flex; flex-wrap: wrap; gap: 16px;">'

idx1 = content.find(jinja_start)
idx2 = content.find(jinja_end)
if idx1 != -1 and idx2 != -1:
    content = content[:idx1] + content[idx2 + len(jinja_end):]
    print("Jinja loop removed.")

with open('insight_report.html', 'w') as f:
    f.write(content)
