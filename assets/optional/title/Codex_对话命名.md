# Windows 下的 Codex 对话命名
关键词：当前标题 改名 CODEX_THREAD_ID thread not loaded thread/name/set

**适用** 使用者选择自动命名、使用 WindowsApps 版 Codex，且提供当前用户主对话 ID。没有受支持接口或读取失败时保留原名。

**做法** [本地工具](scripts/chat_title.py) 通过本机 app-server 读取当前会话并按创建时间计算本地月日。先在使用者同意后不带参数试读，确认 `READ` 和当前会话相符。启用后传入项目与主题两个参数，名称为 `MMDD | 项目 | 主题`。脚本使用系统本地时区，不传 ID。不改变权限、归属、置顶或归档，不操作历史记录。

**验收** `UPDATED` 表示写入已回读，`UNCHANGED` 表示原名一致。失败时报告原因，不直接编辑数据库。
