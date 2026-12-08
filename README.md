# AGENTS.md & CLAUDE.md Dataset Crawler

> A prototype crawler for building a dedicated search engine for `AGENTS.md` / `CLAUDE.md` files on GitHub.
<img width="256" height="150" alt="Screenshot 2026-12-08 151549" src="https://github.com/user-attachments/assets/a491cf97-17aa-433c-a1ad-4835c5c563e3" />

## Project Goal

This is the early-stage prototype for a **dedicated search engine targeting `AGENTS.md` and `CLAUDE.md`**.

`AGENTS.md` is an emerging convention: a manifest file describing AI agent workflows, tool definitions, system prompts, capabilities and orchestration rules. `CLAUDE.md` is its sibling convention, often used for Claude Code / agentic coding instructions.

The long-term vision:

- Collect, index, and parse public `AGENTS.md` / `CLAUDE.md` from GitHub
- Extract structured metadata: agent purpose, tools, prompts, dependencies, constraints
- Build a specialized search engine for agent definitions, instead of generic full-text search
- Enable developers to discover, reuse, compare and compose AI agent specifications

This repository stores the raw crawled dataset and the crawler codebase.

## What’s in this repo

```
├── scan_agent_files.py      # Main crawler script
├── view_db.py               # Simple database statistics viewer
├── agent_scan.db            # SQLite database (scan checkpoint + file metadata)
├── agent_files.csv          # Exported table for spreadsheet analysis
├── agent_files.jsonl        # JSON Lines, friendly for downstream indexing / embedding
└── README.md
```

### Crawler logic

1. Use `gh search repos` to fetch non-fork GitHub repositories, sliced by star count
2. For each repository, probe the default branch root for `AGENTS.md` and `CLAUDE.md`
3. Record metadata: repository name, filename, default branch, raw URL, GitHub HTML URL, GitHub API URL, discovery timestamp
4. Persist progress in SQLite for resumable / breakpoint scanning
5. Export final results to CSV and JSONL

> Current limitation: only checks the repository root directory. Files nested in subfolders are not captured yet.

## Prerequisites

- Python 3.10+

- GitHub CLI (`gh`) installed and authenticated
  
  ```
  gh auth login
  ```

- Python dependency
  
  ```
  pip install tqdm
  ```

## Run

```
python scan_agent_files.py
```

- The script will resume from existing `agent_scan.db` automatically
- Remove `agent_scan.db` if you want a fresh full scan
- After scanning completes, CSV and JSONL will be exported automatically

## Dataset schema

Table `found_files` / JSONL fields:

| Field            | Description                                        |
| ---------------- | -------------------------------------------------- |
| `repo_full_name` | GitHub repository identifier, e.g. `ollama/ollama` |
| `filename`       | `AGENTS.md` or `CLAUDE.md`                         |
| `default_branch` | Repository default branch name                     |
| `raw_url`        | Direct raw markdown content URL                    |
| `html_url`       | GitHub web view link                               |
| `api_url`        | GitHub contents API endpoint                       |
| `found_at`       | UTC timestamp when this file was discovered        |

## Next roadmap

- Batch download markdown content and store full text in database
- Parser for `AGENTS.md` specification: extract tools, prompts, agent roles, rules
- Subdirectory scanning to capture files not placed at repo root
- More repository search slices: language, creation date, topic tags
- Deduplication and quality filtering (empty files, boilerplate, irrelevant matches)
- Build index pipeline for the dedicated agent search engine
- Simple demo search interface

## Notes

- This crawler respects GitHub API rate limits with intentional sleep delays
- Only indexes publicly available repositories
- This is experimental. The `AGENTS.md` convention is still evolving; there is no formal standard yet.

## License
[https://github.com/OleLukCie/agent/blob/main/LICENSE]

### DOWNLOAD DATABASE (SQLite)
[https://github.com/OleLukCie/agent/releases]
