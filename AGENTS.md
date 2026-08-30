# AGENTS.md

本仓库是给 Cursor 用的 AI 每日早报演示，改编自
[Rion-Wu-tech/ai-daily-briefing](https://github.com/Rion-Wu-tech/ai-daily-briefing)（MIT，Rion Wu）。

触发短语：生成今日早报 / daily briefing / `$daily-briefing`。

## 两阶段规则

1. **Python 只负责抓取、去重、打分、落盘。** 数字、链接、分数必须来自候选包或 dry-run 样例。
2. **模型只负责从候选包里选稿和解释。** 不得编造候选包里没有的数字、融资额、用户量或评分。不得自动发布到 X / Telegram。

## 默认路径

- 默认 dry-run：内置样例，不联网，不需要 X API。
- 输出：`outputs/briefing_YYYY-MM-DD.md` 和同名 `.html`。
- 不要提交 `outputs/` 或 SQLite 历史库。

## 常用命令

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python briefing.py --dry-run --no-history --format markdown
python briefing.py --dry-run --no-history --format html
python -m unittest discover -s tests
```

可选联网（跳过 X API；单个源失败就跳过，不编造）：

```bash
python briefing.py --no-history --format html --hours 48 --mode hotspots
```

## 验收

```bash
python -m compileall briefing.py briefing_store.py briefing_html.py
python -m unittest discover -s tests
python briefing.py --dry-run --no-history --format markdown --no-save | grep -q '^## 今日必须看'
```

改 SQLite 时：`PRAGMA foreign_keys=ON`、用完关闭连接、只用参数化查询、TEXT 主键加 `NOT NULL`。
