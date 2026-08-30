---
name: daily-briefing
description: 在 Cursor 里生成带链接的中文 AI 每日早报（Markdown + 单文件交互 HTML）。触发：生成今日早报、daily briefing、$daily-briefing。默认 dry-run，不联网、不发 X/Telegram。
---

# 每日早报 Skill（Cursor）

本仓库是 Cursor 演示，改编自 [Rion Wu 的 MIT 项目 ai-daily-briefing](https://github.com/Rion-Wu-tech/ai-daily-briefing)。标准入口也在 `skills/daily-briefing/SKILL.md`。

## 触发

- 生成今日早报
- daily briefing
- `$daily-briefing`

## 两阶段规则（必须遵守）

1. **先跑 Python。** 它抓取（或加载 fixture）、去重、打分，写出候选包 / Markdown / HTML。
2. **模型只从候选包里选稿和解释。** 不得发明候选包里没有的数字、分数、融资额或来源。不得自动发布或发送到 X / Telegram。

## 默认：dry-run

不联网，不需要 X API。在仓库根目录执行：

```bash
python briefing.py --dry-run --no-history --format markdown --output-file "outputs/briefing_$(date +%F).md"
python briefing.py --dry-run --no-history --format html --output-file "outputs/briefing_$(date +%F).html"
```

或一次写两种格式：

```bash
skills/daily-briefing/scripts/run-daily-briefing.sh --dry-run --no-history
```

然后用浏览器打开 `outputs/briefing_YYYY-MM-DD.html`。

## 可选：联网抓取

```bash
python briefing.py --no-history --format html --hours 48 --mode hotspots
```

某个源失败就跳过，不要编造。本演示不调用 X API。明显的赞助 / DCD 软文应被过滤。同一故事跨栏目去重。

## 模型精编（可选）

只有用户明确要求精编时，才生成候选包并改写：

```bash
python briefing.py --dry-run --no-history --editorial-packet --output-file outputs/editorial_packet.json
```

保存后检查概括，再从最终 Markdown 渲染 HTML：

```bash
python skills/daily-briefing/scripts/validate-briefing.py outputs/briefing_YYYY-MM-DD.md
python skills/daily-briefing/scripts/render-briefing-html.py outputs/briefing_YYYY-MM-DD.md
```

每条可点击标题下必须先有 1–2 句中文：谁做了什么、关键结果或影响。不要写「值得关注」「可作为行业观察」这类空话。

## 不要做的事

- 不要把 dry-run 样例里的 example.com / Sample-Model 当成真实新闻
- 不要自动发帖、发 Telegram、写交易日记
- 不要补写候选包里不存在的事实
