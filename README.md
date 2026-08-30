# AI Daily Briefing · Cursor 演示

在 Cursor 里打开本仓库，即可用内置样例生成一份中文 AI 早报（Markdown + 单文件交互 HTML）。**默认 dry-run，不联网，不需要 X API、Codex、Hermes 或 Telegram。**

本演示改编自 Rion Wu（[@rionaifantasy](https://github.com/rionaifantasy)）的 MIT 项目 [ai-daily-briefing](https://github.com/Rion-Wu-tech/ai-daily-briefing)。流水线与 HTML 壳来自上游；本仓库只保留能跑通的内核、Cursor Skill 和说明，不是完整镜像。

> 不是投资建议。不要把早报里的条目当成交易信号。

## 在 Cursor 里怎么用

1. 用 Cursor 打开本仓库（本地或 Cloud Agent 均可）。
2. 创建虚拟环境并安装依赖（只需一次）：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

3. 对 Agent 说 **「生成今日早报」**、**daily briefing** 或 **`$daily-briefing`**。Skill 默认走 dry-run。
4. 也可以自己跑一句话：

```bash
python briefing.py --dry-run --no-history --format markdown
python briefing.py --dry-run --no-history --format html
```

默认写到：

```text
outputs/briefing_YYYY-MM-DD.md
outputs/briefing_YYYY-MM-DD.html
```

用浏览器直接打开 HTML（不必起服务器）。也可以一次写出两种格式：

```bash
skills/daily-briefing/scripts/run-daily-briefing.sh --dry-run --no-history
```

## 不跑命令也能看样子

仓库里有一份已生成的样例（GitHub 上直接打开即可）：

- [docs/demo/briefing.md](./docs/demo/briefing.md)
- [docs/demo/index.html](./docs/demo/index.html)

把仓库的 GitHub Pages 源设为 `/docs` 后，也可以用 Pages 打开这份 HTML。

## 可选：联网抓取

会访问公开网页 / RSS，**仍不调用 X API**。某个源失败就跳过，不会编造新闻。

```bash
python briefing.py --no-history --format html --hours 48 --mode hotspots
```

常用模式：`--mode models|products|applications|funding|industry|hotspots`。

## 两阶段规则

1. **Python** 抓取（或加载 fixture）、去重、打分、落盘。
2. **Cursor 模型** 只从候选包里选稿和写中文解释，不得发明包里没有的数字。不得自动发到 X / Telegram。

精编候选包（可选）：

```bash
python briefing.py --dry-run --no-history --editorial-packet --output-file outputs/editorial_packet.json
```

## 开发验收

```bash
python -m unittest discover -s tests
python briefing.py --dry-run --no-history --format markdown --no-save | grep '## 今日必须看'
```

SQLite（若启用历史）会打开 `PRAGMA foreign_keys=ON`，用完关闭连接，TEXT 主键为 `NOT NULL`。`--dry-run` / `--no-history` 不写库。

## 归属与许可

- 上游： [Rion-Wu-tech/ai-daily-briefing](https://github.com/Rion-Wu-tech/ai-daily-briefing) · Copyright (c) 2026 Rion Wu · MIT
- 本演示的改编与文档见 [NOTICE](./NOTICE)
- 本仓库同样使用 [MIT License](./LICENSE)
