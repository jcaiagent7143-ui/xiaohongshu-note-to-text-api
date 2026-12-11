"""小红书笔记转文字：标题、正文、每张图片里的字（OCR）、视频文案和要点。
Xiaohongshu (RedNote) note to text: title, caption, the text inside every image, the transcript of a video note.

    export LINKDIGEST_API_KEY=ld_live_...
    python xhs_to_text.py "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"
    python xhs_to_text.py --markdown "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share" > note.md
    python xhs_to_text.py --file links.txt      # 批量：links.txt 里一行一条链接

链接也可以是 App 里「分享 → 复制链接」得到的整段分享文字，API 会自己找出里面的链接。
The link can also be the whole share text copied from the app.
"""
import argparse
import os
import sys

import requests

API = "https://linkdigest.dev/api/v1/digest"


def read_link(link, **options):
    """POST 链接；超过约 20 秒没读完会返回 202，再用 poll_url 取结果。"""
    key = os.environ.get("LINKDIGEST_API_KEY")
    if not key:
        sys.exit("先设置 Key：export LINKDIGEST_API_KEY=ld_live_...")
    headers = {"Authorization": f"Bearer {key}"}
    resp = requests.post(API, json={"url": link, **options}, headers=headers, timeout=90)
    while resp.status_code == 202:  # 还在读：等这个任务（每次最多 20 秒）
        job = resp.json()
        poll = job.get("poll_url") or f"{API}/{job['jobId']}"
        resp = requests.get(poll, params={"wait": 20}, headers=headers, timeout=90)
    body = resp.json()
    if resp.status_code != 200:
        # 402 = 积分不够（没有扣费）；422 post_gone = 笔记私密、已删除或受限（没有扣费）
        raise RuntimeError(f"HTTP {resp.status_code} {body.get('error_code') or ''}: {body.get('error')}")
    return body


def print_note(d):
    print(f"标题 title:   {d['title']}")
    print(f"作者 author:  {d['author']}   发布 posted: {d.get('posted_at') or '?'}")
    print(f"积分 credits: {d['credits']} (cached: {d.get('cached')})")
    print("\n## 正文 caption")
    print(d.get("caption") or "（空：这篇笔记的内容都在图片里）")
    if d.get("ocr_text"):
        print("\n## 图片里的字 text in the images")
        print("\n".join(d["ocr_text"]))
    for i, image in enumerate(d.get("images") or [], 1):
        print(f"\n## 图 {i}: {image.get('description', '')}")
        print(image.get("ocr") or "（图里没有字）")
    if d.get("transcript"):  # 视频笔记
        print("\n## 视频文案 transcript")
        for seg in d["transcript"]:
            print(f"[{int(seg['t']) // 60:02d}:{int(seg['t']) % 60:02d}] {seg['text']}")
    print("\n## 要点 key points")
    for point in d["key_points"]:
        print(f"- {point}")


def main():
    parser = argparse.ArgumentParser(description="小红书笔记转文字 / Xiaohongshu note to text")
    parser.add_argument("links", nargs="*", help="小红书链接或整段分享文字 / a Xiaohongshu link or share text")
    parser.add_argument("--file", help="一行一条链接的文本文件 / a file with one link per line")
    parser.add_argument("--markdown", action="store_true", help="输出整篇 Markdown / print the whole read as Markdown")
    parser.add_argument("--max-credits", type=int, help="一条超过这个积分就拒绝（不扣费）/ refuse a read above this")
    args = parser.parse_args()

    links = list(args.links)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            links += [line.strip() for line in f if line.strip() and not line.startswith("#")]
    if not links:
        parser.error("给一条链接，或用 --file links.txt / give a link or --file links.txt")

    options = {"max_credits": args.max_credits} if args.max_credits else {}
    for n, link in enumerate(links):
        if n:
            print("\n" + "=" * 60 + "\n")
        try:
            d = read_link(link, **options)
        except RuntimeError as err:  # 一条失败不影响后面的链接 / one failure does not stop the rest
            print(f"{link}\n  -> {err}")
            continue
        if args.markdown:
            print(d["raw_markdown"])
        else:
            print_note(d)


if __name__ == "__main__":
    main()
