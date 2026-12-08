import json
import csv
import subprocess
import time
import sqlite3
from datetime import datetime, UTC
from tqdm import tqdm

STAR_SLICES = [
    (0, 50),
    (51, 200),
    (201, 1000),
    (1001, None),
]
FILENAMES = ["AGENTS.md", "CLAUDE.md"]
OUTPUT_CSV = "agent_files.csv"
OUTPUT_JSONL = "agent_files.jsonl"
DB_PATH = "agent_scan.db"
REPO_LIMIT_PER_QUERY = 100
SLEEP_BETWEEN_REPO = 1.2

def init_db(conn):
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS scanned_repos (
            full_name TEXT PRIMARY KEY,
            scanned_at TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS found_files (
            repo_full_name TEXT,
            filename TEXT,
            default_branch TEXT,
            raw_url TEXT,
            html_url TEXT,
            api_url TEXT,
            found_at TEXT,
            PRIMARY KEY (repo_full_name, filename)
        )
    """)
    conn.commit()

def is_repo_scanned(conn, full_name):
    c = conn.cursor()
    c.execute("SELECT 1 FROM scanned_repos WHERE full_name = ?", (full_name,))
    return c.fetchone() is not None

def mark_repo_scanned(conn, full_name):
    now = datetime.now(UTC).isoformat()
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO scanned_repos (full_name, scanned_at) VALUES (?, ?)", (full_name, now))
    conn.commit()

def save_found_file(conn, repo_full_name, filename, branch, raw_url, html_url, api_url):
    now = datetime.now(UTC).isoformat()
    c = conn.cursor()
    c.execute("""
        INSERT OR IGNORE INTO found_files
        (repo_full_name, filename, default_branch, raw_url, html_url, api_url, found_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (repo_full_name, filename, branch, raw_url, html_url, api_url, now))
    conn.commit()

def gh_search_repos(star_min, star_max):
    if star_max is None:
        q = f"stars:>={star_min} -fork:true"
    else:
        q = f"stars:{star_min}..{star_max} -fork:true"
    cmd = [
        "gh", "search", "repos", q,
        "--json", "fullName,defaultBranch",
        "--limit", str(REPO_LIMIT_PER_QUERY)
    ]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        print(f"repo search error: {out.stderr}")
        return []
    try:
        return json.loads(out.stdout)
    except Exception:
        return []

def check_file_in_repo(repo_full_name, branch, fname):
    path = f"repos/{repo_full_name}/contents/{fname}"
    cmd = ["gh", "api", path, "-q", "."]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if out.returncode == 0:
        raw = f"https://raw.githubusercontent.com/{repo_full_name}/{branch}/{fname}"
        html = f"https://github.com/{repo_full_name}/blob/{branch}/{fname}"
        api = f"https://api.github.com/repos/{repo_full_name}/contents/{fname}"
        return raw, html, api
    return None

def export_all(conn):
    c = conn.cursor()
    c.execute("SELECT * FROM found_files")
    rows = c.fetchall()
    cols = ["repo_full_name", "filename", "default_branch", "raw_url", "html_url", "api_url", "found_at"]
    data = [dict(zip(cols, r)) for r in rows]
    if data:
        with open(OUTPUT_CSV, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(data)
        with open(OUTPUT_JSONL, "w", encoding="utf-8") as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"\nExport finished: {len(data)} records")

def main():
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    for star_min, star_max in STAR_SLICES:
        print(f"\n===== scanning stars {star_min} ~ {star_max if star_max else 'inf'} =====")
        repo_list = gh_search_repos(star_min, star_max)
        print(f"got {len(repo_list)} repos")

        for repo in tqdm(repo_list, desc="Processing repos"):
            full_name = repo["fullName"]
            if is_repo_scanned(conn, full_name):
                continue
            branch = repo.get("defaultBranch")
            if not branch:
                mark_repo_scanned(conn, full_name)
                continue
            for fname in FILENAMES:
                res = check_file_in_repo(full_name, branch, fname)
                if res:
                    raw, html, api = res
                    print(f"\nFOUND {full_name}/{fname}")
                    save_found_file(conn, full_name, fname, branch, raw, html, api)
                time.sleep(SLEEP_BETWEEN_REPO)
            mark_repo_scanned(conn, full_name)
    export_all(conn)
    conn.close()

if __name__ == "__main__":
    main()