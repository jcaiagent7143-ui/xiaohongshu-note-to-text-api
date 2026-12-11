# 小红书笔记转文字：用 Python 获取小红书笔记内容（含图片里的字）

> **披露：** 本示例调用的是我们自己做的付费 API [LinkDigest](https://linkdigest.dev/app/keys?ref=gh-xiaohongshu-note-to-text-api)。新账号送 5 积分；下面的示例笔记已经被读过（有缓存），照原样运行花 0 积分。

**解决的问题：** 小红书笔记的内容常常在图片里，用代码直接请求笔记链接拿到的是 App 下载页或登录页，拿不到字。这个脚本把分享链接发给 API，拿回标题、正文、每张图片里的字（OCR）、视频笔记的文案和要点。

[English below](#english)

## 步骤

1. 创建 Key：打开上面披露里的链接，登录后点 **Create an API key**。
2. 安装依赖，把 Key 放进环境变量（代码只从环境变量读 Key，不要写进代码里）：

   ```bash
   pip install requests
   export LINKDIGEST_API_KEY=ld_live_...
   ```

3. 读示例笔记：

   ```bash
   python xhs_to_text.py "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"
   ```

2026-12-11 实测输出（1.3 秒，已缓存，0 积分；有删减）：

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

这篇笔记的正文是空的，字都在图片里：「图片里的字」一共 390 段、约 2.2 万字符，另有 16 张图的逐图描述和 24 条要点。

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

`note.md` 依次是标题、作者、来源、要点、图片里的字、逐图描述（实测 35,059 字符）。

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

`--max-credits N`：一条超过 N 积分就直接拒绝，不读也不扣费。

## 限制

- 不读评论。
- 用 App 里「分享 → 复制链接」得到的完整链接（`xhslink.com` 短链，或带 `xsec_token` 的长链）。去掉 `xsec_token` 的链接不一定能读。
- 私密、已删除或受限的笔记返回 `422 post_gone`，不扣费，同一条链接再试也是同样结果。
- 链接里留着 `<...>` 或 `xxxx` 占位符会返回 `400 placeholder_link`，什么都不访问。
- 想在 Claude Code / Cursor 里直接读小红书链接：同一个 API 也是 MCP 服务器，见 [linkdigest-mcp](https://github.com/jcaiagent7143-ui/linkdigest-mcp)。

完整 API 文档：[中文文档](https://linkdigest.dev/zh/docs?ref=gh-xiaohongshu-note-to-text-api)。

---

## English

**Disclosure:** this example calls LinkDigest, a paid API that we make. A new account gets 5 free credits. The sample note has been read before, so running the commands exactly as written costs 0 credits.

**The problem:** a Xiaohongshu (RedNote) note's text is often inside its images, and fetching the note's URL from code returns an app-download or login page. This script sends the share link to an API and prints the title, caption, the text inside every image (OCR), the transcript of a video note and the key points.

1. Make a key: open the link in the disclosure at the top, sign in, press **Create an API key**.
2. `pip install requests` and `export LINKDIGEST_API_KEY=ld_live_...` (the script reads the key from the environment).
3. `python xhs_to_text.py "https://www.xiaohongshu.com/discovery/item/6a6bf662000000002402de7e?xsec_token=CBCe01s1uyd2C8uMx6ycYcnEwPV5_31OX1u_I19FCSd54=&xsec_source=app_share"`

Measured 2026-12-11 (output above): 1.3 s, cached, 0 credits. The note's caption is empty; the API read 390 pieces of text (about 22,000 characters) out of its images, described 16 images and wrote 24 key points.

- Many notes: one link per line in `links.txt`, then `python xhs_to_text.py --file links.txt`. A link that fails prints why and the loop goes on.
- Markdown for an LLM: add `--markdown`.
- Price: an image note is 1 credit for up to 6 images, +1 per 6 more; a video note is 1 credit + 1 per started minute; a link anyone has read before is free. `--max-credits N` refuses a dearer read before reading, without charging.
- Limits: comments are not read; use the full share link (an `xhslink.com` short link or a long link with `xsec_token`); a private or deleted note answers `422 post_gone` and is not charged.
- Claude Code / Cursor: the same API is an MCP server, [linkdigest-mcp](https://github.com/jcaiagent7143-ui/linkdigest-mcp).

## License

MIT
