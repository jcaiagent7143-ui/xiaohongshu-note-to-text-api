# 小红书笔记转文字：提取小红书文案、图片里的字和视频口播（Python）

**Xiaohongshu (RedNote) note to text in Python.** [English below](#english)

小红书笔记的内容常常写在图片里，视频笔记的内容在口播里，复制正文拿不全。这个脚本把分享链接变成文字：标题、正文、每张图片里的字（OCR）、视频笔记的口播文案，还有附原文引用的要点，也可以存成 Markdown 交给大模型。

> **说明：** 识别由我们自己的付费 API [LinkDigest](https://linkdigest.dev/zh/xiaohongshu-wenan-tiqu?ref=gh-xiaohongshu-note-to-text-api) 完成，这个仓库是它的调用示例。新账号送 5 积分，6 张图以内的图文笔记每条 1 积分。下面的示例笔记已经读过，照着运行花 0 积分。

## 三步跑起来

1. 创建 Key：打开 [linkdigest.dev/app/keys](https://linkdigest.dev/app/keys?ref=gh-xiaohongshu-note-to-text-api)，登录后点「创建 API Key」。
2. 安装依赖，把 Key 放进环境变量（不要写进代码里）：

   ```bash
   pip install requests
   export LINKDIGEST_API_KEY=ld_live_...
   ```

3. 先跑示例，再换成你自己的链接（App 里「分享 → 复制链接」得到的整段文字也行，记得加引号）：

   ```bash
   python xhs_to_text.py "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"
   ```

2026-12-31 实测输出（有删减）：

```text
标题 title:   自进化（Self-evolving／RSI），一篇就够了
作者 author:  周星星   发布 posted: 2026-07-31
积分 credits: 0 (cached: True)

## 正文 caption
（空：这篇笔记的内容都在图片里）

## 图片里的字 text in the images
自进化 (Self-evolving / RSI)，一篇就够了
分类 LLM · 自进化
日期 2026 年 7 月 30 日
篇幅 1.4 万字
阅读 约 25 分钟
这几个⽉，AI 圈⼦的热词肯定少不了 self-evolving、self-improving、recursive self-improvement (RSI) 这几个概念。
...

## 图 2: RSI 三层分类示意图，展示了 Harness、Models、Artifacts 三个方框及其对应的自我进化目标（Improve itself, Learn without Gold Answers, Optimize Outputs）。
Improve itself Harness Learn without Gold Answers Models Optimize Outputs Artifacts RSI 三层分类：Harness / Models / Artifacts
...

## 要点 key points
- 文章主题：综述自进化（Self-evolving / Recursive Self-Improvement, RSI）的前沿进展、定义及实现路径。
...
```

这篇笔记的正文是空的，字都在图片里：读出 390 段、约 2.2 万字符，另有 16 张图的逐图描述和 24 条要点。

## 批量读取

`links.txt` 一行一条链接（也可以是整段分享文字），`#` 开头的行会跳过。仓库里的 `links.txt` 只有上面那条示例笔记，原样运行 0 积分；把你自己的链接加在后面：

```bash
python xhs_to_text.py --file links.txt
```

某一条读不了（比如笔记已删除）会打印原因，然后继续读下一条。

## 输出 Markdown，直接给大模型

```bash
python xhs_to_text.py --markdown "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share" > note.md
```

`note.md` 依次是标题、作者、来源、要点、图片里的字、逐图描述。

## 用 curl

```bash
curl -s https://linkdigest.dev/api/v1/digest \
  -H "Authorization: Bearer $LINKDIGEST_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"}'
```

返回 JSON：`title`、`author`、`caption`、`ocr_text`（图片里的字）、`images`（`[{description, ocr}]`）、`transcript`（视频笔记的文案）、`key_points`、`raw_markdown`、`credits`、`cached`。读得久的（视频、图很多）先返回 `202` 和 `poll_url`，脚本会带 `wait=20` 去取，直到读完。

## 价格

| 笔记 | 积分 |
|---|---|
| 图文笔记（6 张图以内） | 1 |
| 每多 6 张图 | +1 |
| 视频笔记 | 1 + 每开始 1 分钟 1 积分 |
| 别人已经读过的链接 | 0 |

`--max-credits N`：一条超过 N 积分就不读，也不扣费。读失败不扣费。

## 常见问题

**小红书文案怎么提取？** 在 App 里点「分享 → 复制链接」，把整段文字贴给脚本，得到标题、正文、图片里的字和口播文案。不想写代码，就在[网页上贴链接](https://linkdigest.dev/zh/xiaohongshu-wenan-tiqu?ref=gh-xiaohongshu-note-to-text-api)，结果一样。

**图片里的文字能提取吗？** 能，每张图单独识别，字数多的长图也读。

**该用哪种链接？** 用 App 里复制的完整链接：`xhslink.com` 短链，或带 `xsec_token` 的长链。`xsec_token` 是笔记分享时带的参数，不要删掉。

**评论读吗？** 会带回分享页上自带的前几条热评（`comments`），不是整个评论区。

**私密或已删除的笔记呢？** 返回 `422 post_gone`，写明原因，不扣费。

**想在 ChatGPT、Claude Code 或 Cursor 里直接贴链接？** 同一个服务也是 MCP 服务器，见 [linkdigest-mcp](https://github.com/jcaiagent7143-ui/linkdigest-mcp)。

抖音视频看 [douyin-video-to-text-api](https://github.com/jcaiagent7143-ui/douyin-video-to-text-api)，B站视频看 [bilibili-video-to-text-api](https://github.com/jcaiagent7143-ui/bilibili-video-to-text-api)。全部接口：[中文文档](https://linkdigest.dev/zh/docs?ref=gh-xiaohongshu-note-to-text-api)。

---

## English

**Disclosure:** this example calls LinkDigest, a paid API that we make. A new account gets 5 free credits. The sample note has been read before, so running the commands exactly as written costs 0 credits.

**The problem:** a Xiaohongshu (RedNote) note's text is often inside its images, and fetching the note's URL from code returns an app-download or login page. This script sends the share link to an API and prints the title, caption, the text inside every image (OCR), the transcript of a video note and the key points.

1. Make a key: open [linkdigest.dev/app/keys](https://linkdigest.dev/app/keys?ref=gh-xiaohongshu-note-to-text-api), sign in, press **Create an API key**.
2. `pip install requests` and `export LINKDIGEST_API_KEY=ld_live_...` (the script reads the key from the environment).
3. `python xhs_to_text.py "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"`

Measured 2026-12-31 (output above): 0 credits. The note's caption is empty; the API read 390 pieces of text (about 22,000 characters) out of its images, described 16 images and wrote 24 key points.

- Many notes: one link per line in `links.txt`, then `python xhs_to_text.py --file links.txt`. A link that fails prints why and the loop goes on.
- Markdown for an LLM: add `--markdown`.
- Price: an image note is 1 credit for up to 6 images, +1 per 6 more; a video note is 1 credit + 1 per started minute; a link anyone has read before is free. `--max-credits N` refuses a dearer read before reading, without charging.
- Links: use the full share link (an `xhslink.com` short link or a long link with `xsec_token`); a private or deleted note answers `422 post_gone` and is not charged. The first few comments the share page shows come back as `comments`.
- Claude Code / Cursor: the same API is an MCP server, [linkdigest-mcp](https://github.com/jcaiagent7143-ui/linkdigest-mcp).

## License

MIT
