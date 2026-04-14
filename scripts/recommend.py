#!/usr/bin/env python3
"""
Bilibili Video Recommendation Script

Search bilibili videos by keyword, filter by hotness,
generate an HTML report and send it via email.
"""

import argparse
import os
import sys
import time
from pathlib import Path

try:
    import requests
    import yagmail
    from dotenv import load_dotenv
except ImportError:
    print("Installing required dependencies...")
    import subprocess
    subprocess.run([
        sys.executable, "-m", "pip", "install",
        "requests", "yagmail", "python-dotenv"
    ], check=True)
    import requests
    import yagmail
    from dotenv import load_dotenv

# Load .env from skill directory
SKILL_DIR = Path(__file__).parent.parent
load_dotenv(SKILL_DIR / ".env")


def get_env_or_die(key: str) -> str:
    """Get environment variable or exit with error."""
    val = os.environ.get(key)
    if not val:
        print(f"Error: {key} not set. Please configure it in .env file.", file=sys.stderr)
        sys.exit(1)
    return val


def get_bvids_by_keyword(keyword: str, pages: int = 5) -> list[str]:
    """Search bilibili and return a list of bvids."""
    cookie = get_env_or_die("BILIBILI_COOKIE")
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.bilibili.com",
        "Cookie": cookie,
    }
    bvid_list = []
    for page in range(1, pages + 1):
        params = {
            "search_type": "video",
            "keyword": keyword,
            "page": page,
        }
        try:
            resp = requests.get(
                "https://api.bilibili.com/x/web-interface/search/type",
                headers=headers, params=params, timeout=10,
            )
            if resp.status_code == 200:
                results = resp.json().get("data", {}).get("result", [])
                for item in results:
                    bvid = item.get("bvid")
                    if bvid:
                        bvid_list.append(bvid)
            else:
                print(f"Search page {page} failed: HTTP {resp.status_code}")
        except requests.RequestException as e:
            print(f"Search page {page} error: {e}")
    return bvid_list


def get_video_info(bvid: str) -> dict | None:
    """Get video details and compute hotness score."""
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": f"https://www.bilibili.com/video/{bvid}",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return None
        data = resp.json().get("data")
        if not data:
            return None

        view = int(data["stat"]["view"])
        like = int(data["stat"]["like"])
        coin = int(data["stat"]["coin"])

        # Hotness normalization
        k = view
        if k < 2000:
            k = 0.0002 * pow(k - 2000, 2) + 2000
        elif k > 100000:
            k = k * 2

        hot = (like * 0.8 + coin * 4 + coin * 2) / (0.4 * k) if k > 0 else 0

        return {
            "title": data["title"],
            "link": f"https://www.bilibili.com/video/{bvid}",
            "hot": hot,
            "time": data["pubdate"],
            "view": view,
            "like": like,
            "coin": coin,
            "up": data["owner"]["name"],
        }
    except Exception as e:
        print(f"Failed to get info for {bvid}: {e}")
        return None


def build_html_report(videos: list[dict], keyword: str) -> str:
    """Build an HTML email report from filtered videos."""
    now_str = time.strftime("%Y-%m-%d")
    style = ("body{font-family:Arial,sans-serif;margin:20px}"
             "h1{color:#333}"
             "table{width:100%;border-collapse:collapse;margin-top:16px}"
             "th,td{border:1px solid #aaa;padding:8px;text-align:left}"
             "th{background-color:#eee}"
             "a{color:#1a0dab;text-decoration:none}"
             "a:hover{text-decoration:underline}"
             ".footer{margin-top:20px;color:#888;font-size:12px}")
    rows = ""
    for v in videos:
        rows += (f'<tr><td><a href="{v["link"]}" target="_blank">{v["title"]}</a></td>'
                 f'<td>{v["up"]}</td>'
                 f'<td>播放 {v["view"]} | 点赞 {v["like"]} | 投币 {v["coin"]}</td></tr>')
    html = (f'<!DOCTYPE html><html lang="zh"><head><meta charset="UTF-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1.0">'
            f'<title>{keyword} 视频推送 - {now_str}</title>'
            f'<style>{style}</style></head><body>'
            f'<h1>文々新闻视频推送 {now_str}版</h1>'
            f'<p>关键词: {keyword} | 共 {len(videos)} 条推荐</p>'
            f'<table><thead><tr><th>标题</th><th>UP主</th><th>数据</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
            f'<p class="footer">由 bilibili-video-recommend skill 自动生成</p>'
            f'</body></html>')
    return html


def send_email(to_email: str, html_content: str, keyword: str):
    """Send the HTML report via email."""
    email_user = get_env_or_die("EMAIL_USER")
    email_password = get_env_or_die("EMAIL_PASSWORD")
    email_host = os.environ.get("EMAIL_HOST", "smtp.qq.com")

    yag = yagmail.SMTP(email_user, email_password, email_host)
    subject = f"{keyword}视频推荐 - {time.strftime('%Y年%m月%d日')}"
    yag.send(to=to_email, subject=subject, contents=[html_content])
    yag.close()
    print(f"Email sent to {to_email}")


def main():
    parser = argparse.ArgumentParser(description="Bilibili video recommendation and email push")
    parser.add_argument("--email", required=True, help="Recipient email address")
    parser.add_argument("--keyword", default="东方PROJECT", help="Search keyword (default: 东方PROJECT)")
    parser.add_argument("--pages", type=int, default=5, help="Number of search pages (default: 5)")
    args = parser.parse_args()

    print(f"Searching bilibili for '{args.keyword}' ({args.pages} pages)...")
    bvids = get_bvids_by_keyword(args.keyword, args.pages)
    print(f"Found {len(bvids)} videos, fetching details...")

    # Filter videos by time and hotness
    filtered = []
    for bvid in bvids:
        info = get_video_info(bvid)
        if not info:
            continue
        age = int(time.time()) - info["time"]
        # Within ~4 months but older than 4 hours, hotness between 0.02 and 0.8
        if 10518912 > age > 14400 and 0.02 <= info["hot"] <= 0.8:
            filtered.append(info)

    # Sort by hotness descending
    filtered.sort(key=lambda x: x["hot"], reverse=True)
    print(f"Filtered to {len(filtered)} recommended videos")

    if not filtered:
        print("No videos matched the filter criteria. No email sent.")
        sys.exit(0)

    html = build_html_report(filtered, args.keyword)
    send_email(args.email, html, args.keyword)
    print("Done!")


if __name__ == "__main__":
    main()
