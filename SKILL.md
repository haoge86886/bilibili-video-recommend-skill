---
name: bilibili-video-recommend
description: Search bilibili videos by keyword, filter quality content by hotness score, and send recommendation email to specified address. Default keyword is 东方PROJECT. Supports custom keywords.
---

# Bilibili Video Recommendation Skill

Search bilibili for videos, filter by quality/hotness, and email the results.

## When to Use This Skill

Trigger when user:
- Asks to recommend bilibili videos
- Wants to push/send video recommendations to an email
- Says "推荐视频", "视频推送", "B站推荐"
- Mentions bilibili video recommendation or email push
- Asks for 东方PROJECT or other keyword video updates

## Quick Start

```bash
# Send 东方PROJECT video recommendations to an email
python scripts/run.py recommend.py --email user@example.com

# Custom keyword
python scripts/run.py recommend.py --email user@example.com --keyword "原神"

# Custom search depth
python scripts/run.py recommend.py --email user@example.com --keyword "东方PROJECT" --pages 10
```

## Configuration (One-Time Setup)

### Step 1: Create `.env` file

Copy `.env.example` to `.env` in the skill directory and fill in your credentials:

```bash
# Bilibili Cookie (from browser DevTools -> Network -> Request Headers)
BILIBILI_COOKIE=your_bilibili_cookie_here

# Sender email config (QQ mail example)
EMAIL_USER=your_email@qq.com
EMAIL_PASSWORD=your_email_auth_code
EMAIL_HOST=smtp.qq.com
```

### Step 2: Install dependencies (automatic on first run)

```bash
python scripts/run.py recommend.py --help
```

## Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--email` | string | Yes | - | Recipient email address |
| `--keyword` | string | No | 东方PROJECT | Search keyword |
| `--pages` | integer | No | 5 | Number of search result pages to scan |

## How It Works

1. **Search**: Query bilibili search API with keyword across multiple pages
2. **Fetch Details**: Get view/like/coin stats for each video
3. **Compute Hotness**: Calculate quality score based on engagement-to-view ratio
4. **Filter**: Keep videos published within ~4 months, hotness between 0.02-0.8 (filters out both low-quality and viral/mainstream content)
5. **Generate Report**: Build an HTML table with video links and stats
6. **Send Email**: Deliver the report to the specified email address via SMTP

## Hotness Algorithm

```
if views < 2000:  k = 0.0002 * (views - 2000)^2 + 2000  (boost small channels)
elif views > 100000:  k = views * 2  (penalize viral videos)
else:  k = views

hot = (like * 0.8 + coin * 6) / (0.4 * k)
```

This favors mid-tier videos with high engagement relative to their view count.

## Examples

```bash
# Basic: send 东方 video recommendations
python scripts/run.py recommend.py --email someone@gmail.com

# Search more pages for broader results
python scripts/run.py recommend.py --email someone@gmail.com --pages 10

# Different topic
python scripts/run.py recommend.py --email someone@gmail.com --keyword "Minecraft红石"
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `BILIBILI_COOKIE not set` | Add your bilibili cookie to `.env` file |
| `EMAIL_USER not set` | Configure sender email in `.env` file |
| `Search failed` | Cookie may have expired, refresh from browser |
| `No videos matched` | Try increasing `--pages` or changing keyword |
| `Email send failed` | Check EMAIL_PASSWORD is the SMTP auth code, not login password |

## Skill Directory Structure

```
bilibili-video-recommend-skill/
├── SKILL.md              # Skill definition
├── scripts/
│   ├── run.py            # Environment wrapper
│   └── recommend.py      # Main recommendation script
├── .env.example          # Config template
├── .env                  # Your credentials (create this)
├── .gitignore
├── requirements.txt
└── .venv/                # Auto-created virtual environment
```
