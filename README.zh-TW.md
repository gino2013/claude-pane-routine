[English](README.md) | **繁體中文**

# claude-pane-routine

我們怎麼讓很多個 Claude Code 視窗整天工作，而對話不會越拖越長：什麼時候壓縮、什麼時候清理，以及哪個工具負責哪一段。

```mermaid
flowchart LR
    A[工作] -->|對話滿了| B[第 1 次壓縮]
    B --> C[繼續工作]
    C -->|又滿了| D[第 2 次壓縮]
    D --> E[做完手上這一小步<br/>存下交接]
    E --> F["/clear"]
    F --> G["/c 讀回交接"]
    G --> A
```

## 規則

| 時機 | 會怎麼做 |
|---|---|
| 對話滿了 | Claude Code 自動壓縮：把前面的內容換成摘要。多大算滿由我們設定，見下方。 |
| **壓縮滿 2 次** | 該清理了。摘要再摘要會漏掉細節，不如留一段短交接、重新開始。 |
| 清理前 | Claude 做完手上這一小步，寫下任務、做完什麼、下一步。 |
| 清理 | 先 `/clear`，再 `/c` 讀回交接，接著做。 |
| 30 分鐘內清過 | 不再自動清。 |
| 事情做完，或在等你回答 | 不清。 |
| 要換不相關的事 | 提早清，不必等第 2 次壓縮。 |
| 你要去睡覺：`/night` | 不問你，自己做下去。刪除、花錢、公開的事留到早上。12 小時後自動結束。 |

## 多久壓縮一次？

沒有固定時間，看對話多快填滿。我們在 `settings.json` 設定：

```json
{
  "autoCompactWindow": 120000,
  "env": { "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "120000" }
}
```

我們自己的數字，2026 年 12 月、一台電腦、三天：

| 壓縮時的大小 | 次數 | 壓縮前 → 後（中位數） | 距離開始或上次壓縮（中位數） |
|---|---|---|---|
| 不到 150k tokens | 65 | 88k → 13k | 7 分鐘 |
| 150k tokens 以上 | 35 | 369k → 43k | 73 分鐘 |

第二列是我們踩到的坑：如果某個模型另外寫了 `"modelSettings": {"<模型>": {"autoCompactWindow": "auto"}}`，會蓋過總設定，我們的對話就長到約 370k 才壓縮。`env` 裡的變數優先權比兩者都高（[官方文件](https://code.claude.com/docs/en/model-config#set-the-auto-compact-window)），加上它就不會再跑掉。之後 `/autocompact` 也改不動它。

201 個對話裡有 49 個壓縮過，其中 27 個壓縮 2 次以上。設得小，每次比較省，但壓縮比較頻繁；工作量大時 120k 很快就滿，如果幾分鐘就壓縮一次，可以調大。

想看自己的數字：`python3 measure.py`（看一週用 `python3 measure.py 7`）。只印總數，不會傳出任何資料。

## 哪個 repo 負責什麼

這個 repo 放規則和統計程式，實際工作由這些 repo 做：

| Repo | 負責 | 需要嗎 |
|---|---|---|
| [claude-auto-clear](https://github.com/gino2013/claude-auto-clear) | 數壓縮次數、存交接、送出 `/clear` 和 `/c`，提供 `/night` | 需要，這就是流程本身 |
| [herdr-quota-bar](https://github.com/gino2013/herdr-quota-bar) | 顯示每個帳號剩多少額度，分頁依帳號上色 | 選用，需要 [Herdr](https://herdr.dev) |
| [claude-code-context-slimming](https://github.com/gino2013/claude-code-context-slimming) | 讓每個新對話一開始就比較小，清理更省 | 選用 |
| [herdr-themes](https://github.com/gino2013/herdr-themes) | 只管外觀，和流程無關 | 選用 |

`herdr-quota-bar` 裡也有一個 `clear-reminder`，只會提醒。它和 `claude-auto-clear` 選一個用，不要同時裝。

## Codex 和 Antigravity

兩個都能設成一樣的大小：

| 工具 | 設定 | 我們看到的預設 |
|---|---|---|
| Codex CLI | `~/.codex/config.toml` 第一個 `[區段]` 之前加 `model_auto_compact_token_limit = 120000` | 依模型而定 |
| Antigravity CLI | shell 設定檔加 `export AGY_CLI_AUTO_COMPACT_OVERRIDE=120000`，用 `/context` 可以看到 | 512k |

這兩個是到 120k **當下**壓縮；Claude Code 會先留 33k 緩衝，所以約 88k 就壓縮。交接規則寫在 `~/.codex/AGENTS.md` 和 `~/.gemini/GEMINI.md`。

## 安裝

1. 把上面兩個設定加到 `~/.claude/settings.json`。
2. 安裝 [claude-auto-clear](https://github.com/gino2013/claude-auto-clear)。想改成壓縮幾次才清，改 `auto-clear.py` 的 `LIMIT`。
3. 其他的看需要再裝。

[MIT](LICENSE)
