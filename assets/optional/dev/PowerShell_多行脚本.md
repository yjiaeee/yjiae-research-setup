# PowerShell 多行脚本传参异常
关键词：PowerShell Python heredoc 引号 解析错误 多行命令 中文

**适用** Bash 的 `<<EOF` 无法在 PowerShell 中运行，或多层引号导致参数丢失。

**做法** 将 `$py` 设为已确认的解释器绝对路径。短片段可使用字面量 here-string，结束标记放在行首。涉及 `__file__` 或较长的中文脚本时，将 UTF-8 脚本保存到工作目录再以绝对路径执行。

```powershell
@'
import sys
print(sys.executable)
'@ | & $py -B -X utf8 -
```

**验收** 检查 `$LASTEXITCODE`、解释器路径和预期输出，特别是中文字段与行数。
