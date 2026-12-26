"""读取当前主对话标题，或用项目和主题更新标题。"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from threading import Timer


def rpc(proc, method, params=None, seq=None):
    msg = {"method": method}
    if params is not None:
        msg["params"] = params
    if seq is not None:
        msg["id"] = seq
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if seq is None:
        return
    for line in proc.stdout:
        reply = json.loads(line)
        if reply.get("id") == seq and "method" not in reply:
            if "error" in reply:
                raise RuntimeError(f"{method} {reply['error']['message']}")
            return reply["result"]
    raise RuntimeError(f"{method} 服务退出或超时，未核验标题")


def title(proc, tid, fields):
    rpc(proc, "initialize", {"clientInfo": {"name": "local_title", "version": "1.0"},
                             "capabilities": {"experimentalApi": True}}, 1)
    rpc(proc, "initialized")
    query = {"threadId": tid, "includeTurns": False}
    t = rpc(proc, "thread/read", query, 2)["thread"]
    if t["id"] != tid or t.get("threadSource") != "user" or t.get("ephemeral") or t.get("attachedToThreadId"):
        raise RuntimeError("未确认当前用户对话，停止改名")
    day = datetime.fromtimestamp(t["createdAt"]).strftime("%m%d")
    if not fields:
        return f"READ MMDD={day} NAME={t.get('name') or '（未命名）'}"
    target = " | ".join([day, *fields])
    if t.get("name") == target:
        return f"UNCHANGED {target}"
    rpc(proc, "thread/name/set", {"threadId": tid, "name": target}, 3)
    saved = rpc(proc, "thread/read", query, 4)["thread"]
    if saved["id"] != tid or saved["createdAt"] != t["createdAt"] or saved.get("name") != target:
        raise RuntimeError("写入后的标题未通过回读核验")
    return f"UPDATED {target}"


def main(fields):
    tid = os.environ.get("CODEX_THREAD_ID")
    if not tid:
        raise RuntimeError("缺少 CODEX_THREAD_ID，停止改名")
    if len(fields) not in (0, 2) or any(not x or x in ("项目名", "具体主题") or any(c in x for c in "|\r\n\\/") for x in fields):
        raise ValueError("只读时无参数，改名时传入项目、主题两个非空参数，不含路径或竖线")
    cli = shutil.which("codex.exe")
    if not cli or not Path(cli).match("WindowsApps/OpenAI.Codex_*/app/resources/codex.exe"):
        raise RuntimeError("未找到 WindowsApps 中的 Codex 客户端，请核对 Get-Command codex")
    with subprocess.Popen([cli, "app-server", "--listen", "stdio://"], cwd=Path(__file__).parent,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          encoding="utf-8", creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        timer = Timer(25, proc.kill)
        timer.start()
        try:
            result = title(proc, tid, fields)
        finally:
            proc.stdin.close()
            proc.wait()
            timer.cancel()
    print(result)


if __name__ == "__main__":
    try:
        main([s.strip() for s in sys.argv[1:]])
    except (OSError, ValueError, KeyError, RuntimeError, TypeError, OverflowError) as exc:
        sys.exit(f"ERROR {exc}")
