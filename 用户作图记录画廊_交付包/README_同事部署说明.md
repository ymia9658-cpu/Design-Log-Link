# 用户作图记录画廊

这是一个本地运行的小工具，用于按内容 ID 抓取用户作图记录，并在浏览器里查看、分享或导出画廊。

## 交付包内容

- `app.py`
- `generate_insight.py`
- `insight_report.html`
- `requirements.txt`
- `.env.example`
- `README_同事部署说明.md`

## 环境要求

- Python 3.9 及以上

## 安装步骤

1. 解压交付包
2. 进入项目目录
3. 安装依赖

```bash
pip install -r requirements.txt
```

## 配置鉴权

1. 复制一份 `.env.example`
2. 重命名为 `.env`
3. 填入你自己的稿定鉴权信息

`.env` 示例：

```env
GAODING_AUTH=your_gaoding_auth_token
GAODING_COOKIE=your_gaoding_cookie
```

说明：

- `GAODING_AUTH` 和 `GAODING_COOKIE` 需要从你自己的登录态获取
- 不要直接复用别人机器上的真实 `.env`

## 启动方式

在项目目录执行：

```bash
python3 app.py
```

启动成功后，浏览器打开：

```text
http://127.0.0.1:5001/
```

## 使用说明

- 页面打开后会自动按默认内容 ID 查询一批结果
- 可按内容 ID、时间、渠道、下载状态筛选
- 可切换 `原始结果` / `去重结果`
- 可使用：
  - `生成并复制链接`
  - `导出HTML文件`

## 常见问题

### 1. 页面打开后没有内容

先检查：

- `.env` 是否已填写
- `GAODING_AUTH` / `GAODING_COOKIE` 是否仍然有效
- 是否能访问稿定接口

### 2. 同样的内容 ID，结果比后台少

这是正常现象，常见原因包括：

- 时间过滤
- 渠道过滤
- 下载状态过滤
- 去重结果模式
- 无预览图记录被过滤

### 3. 分享链接别人打不开

当前分享链接默认依赖本机启动的服务：

- 你本地服务停掉后，链接不可访问
- 如果要给外网同事长期访问，需要部署到可访问服务器

## 建议给同事的文件

只需要发下面这些文件，不要发测试脚本和你自己的 `.env`：

- `app.py`
- `generate_insight.py`
- `insight_report.html`
- `requirements.txt`
- `.env.example`
- `README_同事部署说明.md`
