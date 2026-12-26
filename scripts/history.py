"""Read a bounded sample of local Codex titles or opening requests after consent."""
import argparse
import os
from pathlib import Path
import re
import sqlite3
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scope", choices=["titles", "requests"])
    parser.add_argument("keyword", help="按标题匹配的已授权关键词")
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--limit", type=int, default=12)
    a = parser.parse_args()
    if not a.keyword.strip() or a.days <= 0 or not 1 <= a.limit <= 30:
        parser.error("需要非空标题关键词、正数天数，且条数为 1～30")
    tid = os.environ.get("CODEX_THREAD_ID")
    base = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex").expanduser()
    files = [p for p in base.glob("state_*.sqlite") if re.fullmatch(r"state_\d+\.sqlite", p.name)]
    if not tid or not files or not base.is_absolute():
        sys.exit("无法确认本机 Codex 会话，请改用本人提供的片段或访谈。")
    path = max(files, key=lambda p: int(p.stem.split("_")[-1]))
    if path.is_symlink():
        sys.exit("索引为链接，跳过本机读取。")
    db = sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)
    try:
        uid = db.execute("SELECT creator_user_id,creator_account_id FROM threads WHERE id=? AND thread_source='user'", (tid,)).fetchone()
        if not uid or not all(uid):
            sys.exit("无法核实当前账户，跳过历史记录。")
        column = "name" if a.scope == "titles" else "substr(first_user_message,1,1200)"
        rows = db.execute(f"""SELECT {column} FROM threads
            WHERE creator_user_id=? AND creator_account_id=? AND id<>?
            AND thread_source='user' AND attached_thread_parent_id IS NULL AND archived=0
            AND created_at>=? AND instr(lower(name),lower(?))>0
            ORDER BY created_at DESC LIMIT ?""",
            (*uid,tid,int(time.time())-86400*a.days,a.keyword.strip(),a.limit))
        for text, in rows:
            text = (text or "").split("## My request for Codex:")[-1].strip()
            if not text or re.search(r"(?i)password|api.?key|authorization:|bearer |sk-[\w-]{10}|密码|密钥|# files |<environment_context>",text):
                continue
            print("资料摘录", " ".join(text.split())[:160])
    finally:
        db.close()


if __name__ == "__main__":
    try:
        main()
    except sqlite3.Error:
        sys.exit("索引不可用或版本不匹配，请改用授权片段或访谈。")
