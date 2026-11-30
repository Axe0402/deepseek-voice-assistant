# DeepSeek 语音助手

这是 Gradio 网页应用。浏览器负责英语语音识别和朗读，Python 后端把识别出的文字发送给 DeepSeek。

## 部署到 Render

1. 解压，把 `app.py`、`requirements.txt`、`README.md` 和 `.gitignore` 放在 GitHub 仓库根目录。
2. 在 Render Dashboard 选择 **New → Web Service → Git Provider**，连接并选中仓库。已有 Groq Web Service 时，也可以把新文件提交到它已连接的分支。
3. Language 选 **Python 3**，Branch 选用于部署的分支，Root Directory 留空。Build Command 用 `pip install -r requirements.txt`，Start Command 用 `python app.py`。课堂演示可以选 **Free**。
4. 在 Environment Variables 添加 `DEEPSEEK_API_KEY`，值填 DeepSeek 开放平台生成的密钥。可选的 `DEEPSEEK_MODEL` 默认是 `deepseek-flash`。如需用密码限制访问，再加 `APP_PASSWORD`，网页登录用户名是 `demo`。端口由 Render 提供。
5. 点击 **Deploy Web Service**。已有服务时，保存环境变量并确认最新提交已经部署。服务显示 Live 后，用 Chrome 打开 Render 分配的 HTTPS 链接。
6. 先输入 `What is a spectrogram?` 并点 **Ask DeepSeek**。文字问答成功后，点 **Start Speaking** 并允许麦克风权限，说同一个问题。若自动朗读没有播放，点 **Replay Answer**。

## 常见问题

| 现象 | 检查 |
| --- | --- |
| 服务构建失败 | 查看 Render Logs，确认构建命令所在目录包含 `requirements.txt`。 |
| 显示缺少密钥或 HTTP 401 | 在 Render 的 Environment 检查 `DEEPSEEK_API_KEY`，保存并重新部署。 |
| 显示余额不足或 HTTP 402 | 核对 DeepSeek 开放平台的账户余额。 |
| 文字问答正常但麦克风报错 | 确认使用 Chrome 打开 HTTPS 页面，并在站点设置中允许使用麦克风。 |
| 要求网页登录 | 若设置了 `APP_PASSWORD`，用户名填 `demo`，密码填你在 Render 设置的值。 |

[Render Web Services](https://render.com/docs/web-services) · [DeepSeek API Keys](https://platform.deepseek.com/api_keys)
