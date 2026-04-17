# 用户作图记录画廊

当前项目的完整使用说明、GitHub 提交建议、启动脚本说明和常见问题，统一维护在 `README.md`。

如果你是第一次接手这个工具，优先阅读：

- `README.md`

最短启动步骤如下：

1. 安装依赖

```bash
pip3 install -r requirements.txt
```

2. 复制配置文件

```bash
cp .env.example .env
```

3. 在 `.env` 中填入你自己的 `GAODING_AUTH` 和 `GAODING_COOKIE`

4. 启动工具

```bash
python3 app.py
```

或在 macOS 中双击：

```text
run.command
```

启动后访问：

```text
http://127.0.0.1:5001/
```
