# bilibili-video-recommend-skill

B站视频推荐 Claude Code Skill。按关键词搜索B站视频，通过热度算法筛选优质内容，生成HTML报告并邮件推送。

## 快速开始

1. 复制 `.env.example` 为 `.env`，填入你的 bilibili cookie 和邮箱配置
2. 调用示例：

```bash
python scripts/run.py recommend.py --email your@email.com
python scripts/run.py recommend.py --email your@email.com --keyword "原神" --pages 10
```

## 配置说明

在 `.env` 中配置：

| 变量 | 说明 |
|------|------|
| `BILIBILI_COOKIE` | B站登录 Cookie（浏览器 F12 获取） |
| `EMAIL_USER` | 发件人邮箱地址 |
| `EMAIL_PASSWORD` | 邮箱 SMTP 授权码（非登录密码） |
| `EMAIL_HOST` | SMTP 服务器（默认 smtp.qq.com） |
