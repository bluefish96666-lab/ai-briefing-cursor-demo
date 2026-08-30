---
name: daily-briefing
description: Generate a source-linked Chinese AI daily briefing as Markdown plus a standalone interactive HTML reader. Use when the user says 生成今日早报, daily briefing, or $daily-briefing. Default is dry-run fixture data with no network and no X/Telegram publish.
---

# Daily Briefing（Cursor）

在 Cursor 里直接用。不需要 Codex、Hermes、Telegram 或 X API。

本 Skill 适配 [Rion Wu / ai-daily-briefing](https://github.com/Rion-Wu-tech/ai-daily-briefing)（MIT）的抓取与渲染内核。

## 两阶段规则

1. **Python 抓取 / 打分。** 先跑下面的命令，得到候选包或确定性 Markdown/HTML。
2. **模型只选稿和解释。** 只使用候选包（或 dry-run 输出）里已有的标题、链接、分数和数字。不得发明融资额、用户量、评分或日期。不得自动发布到 X 或 Telegram。

## 默认：dry-run

用户说「生成今日早报 / daily briefing / $daily-briefing」且没有要求联网时：

```bash
skills/daily-briefing/scripts/run-daily-briefing.sh \
  --dry-run \
  --no-history \
  --output-dir outputs
```

脚本会写出：

```text
outputs/briefing_YYYY-MM-DD.md
outputs/briefing_YYYY-MM-DD.html
```

等价的手写命令：

```bash
python briefing.py --dry-run --no-history --format markdown --output-file "outputs/briefing_$(date +%F).md"
python briefing.py --dry-run --no-history --format html --output-file "outputs/briefing_$(date +%F).html"
```

用系统浏览器打开 HTML。不要把样例数据（Sample-Model、example.com）说成真新闻。

## 可选联网

仅当用户明确要求真实抓取时：

```bash
python briefing.py --no-history --format html --hours 48 --mode hotspots
```

- 跳过 X API。
- 某个源失败就跳过，保留其他板块，不要编造。
- 同一故事跨栏目去重。
- 明显赞助 / DCD 软文应被过滤。

用户约束可转成参数，不要让他们学 CLI：

- `最近 48 小时模型发布` → `--mode models --hours 48`
- `最近 7 天投融资` → `--mode funding --hours 168`
- `今日全产业链` → `--mode industry --hours 24`
- `过去 24 小时爆火热点` → `--mode hotspots --hours 24`

## 可选精编

用户要求二次精编时，先出候选包：

```bash
python briefing.py --dry-run --no-history --editorial-packet \
  --output-file "outputs/editorial_packet_$(date +%F).json"
```

读 `sections.industry_chain`、`model_releases`、`product_updates`、`application_trends`、`ai_funding`、`viral_ai_news`、`editorial_queue`。资本不是第四层产业链；`industry_layer` 只有 upstream / midstream / downstream。

保存 Markdown 后必须质检，再渲染 HTML：

```bash
python skills/daily-briefing/scripts/validate-briefing.py "outputs/briefing_$(date +%F).md"
python skills/daily-briefing/scripts/render-briefing-html.py "outputs/briefing_$(date +%F).md"
```

栏目顺序（有内容才写）：

```text
相比昨天的新变化
AI 产业链全景
产业链联动
最新模型发布与更新
产品与工具更新
应用层趋势
可能爆火的 AI 新闻
AI 投融资与商业化
模型公司官方账号动态
今日必须看
适合发 X 的选题
B端/商业机会
持续跟踪
X 草稿
```

X 草稿只是文案素材，不要代发。结尾可保留对上游项目的 Star 致谢，链接用 `https://github.com/Rion-Wu-tech/ai-daily-briefing`。

## 禁止

- 发明候选包里没有的数字
- 自动发布 / 发送到 X 或 Telegram
- 把 dry-run 样例当成真实情报
- 给出交易建议
