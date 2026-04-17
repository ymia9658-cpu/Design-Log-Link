import os

with open('insight_report.html', 'r') as f:
    content = f.read()

# 替换 css 中的 .record-card 的固定宽高，改为用 css variable 控制
new_css = """
    :root {
        --card-width: 180px;
    }
    .record-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        overflow: hidden;
        position: relative;
        transition: transform 0.2s, box-shadow 0.2s;
        cursor: pointer;
        width: var(--card-width); /* 调整图片卡片宽度 */
    }
    
    .record-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        border-color: #8b949e;
    }
    
    .record-img-container {
        position: relative;
        width: 100%;
        /* 保持约 1.5 的高宽比 */
        height: calc(var(--card-width) * 1.5);
        background: #0d1117;
    }
"""
import re
content = re.sub(r'\.record-card\s*\{[^\}]+\}', '.record-card {\n        background: #161b22;\n        border: 1px solid #30363d;\n        border-radius: 8px;\n        overflow: hidden;\n        position: relative;\n        transition: transform 0.2s, box-shadow 0.2s;\n        cursor: pointer;\n        width: var(--card-width);\n    }', content)
content = re.sub(r'\.record-img-container\s*\{[^\}]+\}', '.record-img-container {\n        position: relative;\n        width: 100%;\n        height: calc(var(--card-width) * 1.5);\n        background: #0d1117;\n    }', content)

# 在 head 里插入 :root
if ':root' not in content:
    content = content.replace('</style>', '    :root { --card-width: 180px; }\n    </style>')

# 修改控制台：加入滑块和 3000 选项
control_old = """<div class="form-group" style="flex: 1; min-width: 160px;">
                        <label class="form-label">最大拉取数量</label>
                        <select id="q_fetch_limit" class="form-control" style="width: 140px;">
                            <option value="50">极速体验 (50条)</option>
                            <option value="100">常规分析 (100条)</option>
                            <option value="300" selected>深度分析 (300条)</option>
                            <option value="500">极限拉取 (500条)</option>
                        </select>"""
control_new = """<div class="form-group" style="flex: 1; min-width: 160px;">
                        <label class="form-label">最大拉取数量</label>
                        <select id="q_fetch_limit" class="form-control" style="width: 140px;">
                            <option value="100">常规 (100条)</option>
                            <option value="300">深度 (300条)</option>
                            <option value="1000">极限 (1000条)</option>
                            <option value="3000" selected>海量 (3000条)</option>
                        </select>"""
content = content.replace(control_old, control_new)

# 添加缩放滑块到第二行控制栏
slider_html = """
        <div style="display: flex; align-items: center; gap: 12px; margin-left: 20px;">
            <label style="color: #8b949e; font-size: 13px;">图片大小:</label>
            <input type="range" id="sizeSlider" min="100" max="400" value="180" style="width: 150px;">
            <span id="sizeValue" style="color: #8b949e; font-size: 13px; width: 40px;">180px</span>
        </div>
"""
search_box_old = """<input type="text" id="searchInput" class="form-control" style="flex: 1; min-width: 200px; max-width: 400px;" placeholder="输入 user_id, work_id 或 title 进行搜索..." onkeyup="filterRecords()">
                    <span id="visibleCount" style="color: #8b949e; font-size: 13px;">当前显示: 0 条</span>"""
search_box_new = search_box_old + slider_html
if slider_html not in content:
    content = content.replace(search_box_old, search_box_new)

# JS 逻辑处理滑块
js_logic = """
    // 监听滑块变化，调整图片大小
    document.getElementById('sizeSlider').addEventListener('input', function(e) {
        const val = e.target.value;
        document.getElementById('sizeValue').textContent = val + 'px';
        document.documentElement.style.setProperty('--card-width', val + 'px');
    });
"""
if "document.getElementById('sizeSlider')" not in content:
    content = content.replace('</script>', js_logic + '\n</script>')

# 确保完全移除了图表区相关无用代码，之前虽然用 patch 删了 HTML，但可能还有残留
# 由于现在是纯列表，我们要确保 <div id="cardGrid">... 占满全屏
content = content.replace('<div style="max-width: 1200px; margin: 0 auto;">', '<div style="max-width: 95%; margin: 0 auto;">')

with open('insight_report.html', 'w') as f:
    f.write(content)
print("Pure gallery patched.")
