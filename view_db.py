import sqlite3

conn = sqlite3.connect("agent_scan.db")
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM found_files")
file_cnt = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM scanned_repos")
repo_cnt = cur.fetchone()[0]
print(f"Total number of repos scanned: {repo_cnt}")
print(f"Total found in AGENTS.md / CLAUDE.md: {file_cnt}")
cur.execute("SELECT * FROM found_files")
rows = cur.fetchall()
for r in rows:
    print(r)
conn.close()
