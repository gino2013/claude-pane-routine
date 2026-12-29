**English** | [繁體中文](README.zh-TW.md)

# claude-pane-routine

How we keep many Claude Code terminals running all day without their chats growing too long: when a chat is compacted, when it is cleared, and which of our tools does what.

```mermaid
flowchart LR
    A[Work] -->|context fills up| B[Compacted, 1st time]
    B --> C[Work goes on]
    C -->|fills up again| D[Compacted, 2nd time]
    D --> E[Finish the small step,<br/>save a note]
    E --> F["/clear"]
    F --> G["/c reads the note"]
    G --> A
```

## The rules

| When | What happens |
|---|---|
| The context fills up | Claude Code compacts the chat by itself: it replaces the old part with a summary. We set the size, see below. |
| **Compacted twice** | Time to clear. The summary of a summary has lost detail, so a short note and a fresh start work better. |
| Before clearing | Claude finishes the small step it is on and writes down the task, what is done and what is next. |
| Cleared | `/clear`, then `/c`, which reads the note and carries on. |
| Cleared less than 30 minutes ago | Not cleared by itself again. |
| Work is done, or Claude waits for your answer | Not cleared. |
| Switching to something unrelated | Clear early, without waiting for the second compaction. |
| You go to sleep: `/night` | It goes on without asking. Deleting, spending and publishing wait until morning. Ends after 12 hours. |

## How often is that?

There is no timer: it depends on how fast a chat fills up. In `settings.json` we set

```json
{
  "autoCompactWindow": 120000,
  "env": { "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "120000" }
}
```

Our own numbers, three days in December 2026 on one computer:

| Compacted at | Times | Size before → after (median) | Time since the start or the last compaction (median) |
|---|---|---|---|
| under 150k tokens | 65 | 88k → 13k | 7 minutes |
| 150k tokens and over | 35 | 369k → 43k | 73 minutes |

The second row is a trap we fell into: an entry for one model, `"modelSettings": {"<model>": {"autoCompactWindow": "auto"}}`, wins over the general number, and ours grew to about 370k. The variable under `env` wins over both ([docs](https://code.claude.com/docs/en/model-config#set-the-auto-compact-window)), so with it the size stays put. `/autocompact` then no longer changes it.

49 of 201 chats were compacted at all, 27 of them twice or more. A smaller window means a cheaper chat but more compactions; heavy work fills 120k quickly, so raise it if yours are compacted every few minutes.

Your own numbers: `python3 measure.py` (or `python3 measure.py 7` for a week). It prints totals only and sends nothing.

## Which repo does what

This repo holds the rules and the measuring script. The work is done by these:

| Repo | Its part | Needed? |
|---|---|---|
| [claude-auto-clear](https://github.com/gino2013/claude-auto-clear) | Counts compactions, saves the note, types `/clear` and `/c`, adds `/night` | Yes, this is the routine itself |
| [herdr-quota-bar](https://github.com/gino2013/herdr-quota-bar) | Shows how much quota is left for each account, and colors the tabs by account | Optional, needs [Herdr](https://herdr.dev) |
| [claude-code-context-slimming](https://github.com/gino2013/claude-code-context-slimming) | Makes every fresh chat start smaller, so clearing saves more | Optional |
| [herdr-themes](https://github.com/gino2013/herdr-themes) | Looks only; no part in the routine | Optional |

`herdr-quota-bar` also has a `clear-reminder`, which only reminds. Use that or `claude-auto-clear`, not both.

## Codex and Antigravity

Both can compact at the same size:

| Tool | Setting | Default we saw |
|---|---|---|
| Codex CLI | `model_auto_compact_token_limit = 120000`, above the first `[section]` in `~/.codex/config.toml` | the model's own |
| Antigravity CLI | `export AGY_CLI_AUTO_COMPACT_OVERRIDE=120000` in your shell profile; `/context` shows it | 512k |

These two compact **at** 120k. Claude Code keeps a 33k buffer, so it compacts at about 88k. The handoff rules go in `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md`.

## Set it up

1. Add the two settings above to `~/.claude/settings.json`.
2. Install [claude-auto-clear](https://github.com/gino2013/claude-auto-clear). To clear after another number of compactions, change `LIMIT` in its `auto-clear.py`.
3. Add the optional ones you like.

[MIT](LICENSE)
