# 用户作图记录画廊

一个本地运行的小工具，用于按内容 ID 抓取用户作图记录，并在浏览器中查看、筛选、分享或导出图片画廊。

## 功能简介

- 按一个或多个内容 ID 抓取用户作图记录
- 支持时间范围、渠道、下载状态筛选
- 支持 `原始结果` / `去重结果` 切换
- 图片优先走本地代理与磁盘缓存，减少裂图
- 支持生成分享链接和导出 HTML 文件

## 适合怎样使用

- 你有自己的稿定登录态，希望本地查看某批模板的用户作图记录
- 团队内多人复用同一套工具代码，但各自维护自己的鉴权信息
- 需要把抓取结果快速整理成可浏览的图片画廊

## 环境要求

- macOS / Windows / Linux
- Python 3.9 及以上

## 项目文件

- `app.py`：Flask 本地服务入口
- `generate_insight.py`：抓取与过滤逻辑
- `insight_report.html`：前端页面
- `requirements.txt`：Python 依赖
- `.env.example`：环境变量模板
- `start.sh`：命令行启动脚本
- `run.command`：macOS 双击启动脚本

## 安装步骤

### 1. 获取代码

```bash
git clone <your-repo-url>
cd "用户作图分析_副本"
```

如果你不是通过 GitHub 拉取，也可以直接下载 ZIP 后解压。

### 2. 安装依赖

```bash
pip3 install -r requirements.txt
```

## 配置鉴权

### 1. 创建本地配置文件

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

然后填写你自己的鉴权信息：

```env
GAODING_AUTH=your_gaoding_auth_token
GAODING_COOKIE=your_gaoding_cookie
```

### 2. 如何获取

请使用你自己的稿定登录态，不要共享他人的真实凭证。

通常可从浏览器开发者工具中获取：

- `GAODING_AUTH`：接口请求头里的 `Authorization`
- `GAODING_COOKIE`：当前登录态对应的 `Cookie`

建议方式：

1. 先在浏览器里登录稿定相关后台
2. 打开开发者工具
3. 刷新页面或触发一次相关接口请求
4. 从请求头中复制 `Authorization` 和 `Cookie`
5. 粘贴到本地 `.env`

## 启动方式

### 方式一：命令行启动

```bash
python3 app.py
```

### 方式二：使用启动脚本

```bash
sh start.sh
```

### 方式三：macOS 双击启动

直接双击：

```text
run.command
```

启动成功后，浏览器访问：

```text
http://127.0.0.1:5001/
```

## 使用说明

1. 在页面输入一个或多个内容 ID，多个 ID 可用英文逗号分隔
2. 按需设置时间范围、渠道、下载状态、拉取数量和结果模式
3. 点击 `数据重新抓取`
4. 在页面中继续筛选、搜索、放大查看
5. 如有需要，可点击：
   - `生成并复制链接`
   - `导出HTML文件`

## 缓存说明

为了减少图片裂图，图片会尽量通过本地代理显示，并缓存到本地：

- 缓存目录：`cache_images/`
- 默认有效期：3 天
- 默认总大小上限：3 GB
- 超限后会自动清理较旧缓存

这些缓存文件不会提交到 GitHub。

## GitHub 提交建议

仓库中建议保留：

- `app.py`
- `generate_insight.py`
- `insight_report.html`
- `requirements.txt`
- `.env.example`
- `README.md`
- `start.sh`
- `run.command`
- `.gitignore`

不要提交：

- `.env`
- `cache_images/`
- `generated_galleries/`
- 本地缓存目录和临时文件

## 常见问题

### 页面打开后没有内容

优先检查：

- `.env` 是否存在且已填写
- `GAODING_AUTH` / `GAODING_COOKIE` 是否过期
- 当前内容 ID 是否确实有作图记录
- 时间范围是否过窄
- 渠道和下载状态筛选是否过严

### 图片仍然有少量加载失败

常见原因：

- 原始预览图链接已经过期
- 远端资源短时不可达
- 本地鉴权已失效

建议先重新抓取一次，再观察是否恢复。

### 分享链接别人打不开

当前分享链接依赖你的本地服务：

- 你的服务关闭后，链接会失效
- 如果要长期给别人访问，需要部署到一台持续在线的机器

## 给同事复用的推荐方式

最推荐的是把代码放在 GitHub，然后让每位同事：

1. 拉取仓库
2. 配置自己的 `.env`
3. 本地启动使用

这样最安全，也最容易排查问题。
