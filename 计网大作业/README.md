# Socket SMTP + POP3 邮件客户端（Windows GUI）武汉大学计算机学院
## 1. 项目说明
- 完全基于 Python `socket` 手写 SMTP/POP3 协议交互（未使用 `smtplib`/`poplib` 等邮件封装库）。
- GUI 使用 `tkinter`（Windows 原生可用）。
- 数据层使用 MySQL，保存邮箱配置、收件/发件缓存。
- 架构采用前后端分离思想：
  - 前端：`app/ui`（GUI）
  - 后端服务：`app/services`
  - 持久化：`app/db`
  - 模型：`app/models`

## 2. 环境要求
- Windows + Python 3.12
- MySQL 9.2（或兼容）

## 3. 安装运行
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy config.example.ini config.ini
python main.py
```

## 4. 配置说明
`config.ini` 仅用于连接本地 MySQL。
邮箱服务器参数在 GUI 的“注册新的邮箱配置”中填写并保存：
- 常见 SSL 端口：SMTP 465，POP3 995
- 如使用明文端口可配置 `SSL=0`（SMTP 将尝试 STARTTLS）

## 5. 功能对照
- 写信：支持收件人、主题、正文
- 发送：SMTP 手写命令 `EHLO/AUTH LOGIN/MAIL FROM/RCPT TO/DATA/QUIT`
- 收信：POP3 手写命令 `USER/PASS/LIST/UIDL/RETR/QUIT`
- 阅读：双击邮件查看完整内容
- 删除：本地软删除；阅读窗口可选触发 `DELE` 删除服务器邮件
- 本地缓存：MySQL 保存账号配置与邮件历史

## 6. 注意事项
- 许多邮箱要求“授权码”而非登录密码。
- 第一次连接外部邮件服务器需要网络可达与防火墙放行。
- `DELE` 在 POP3 中通常在会话 `QUIT` 后生效，具体依服务器策略。
