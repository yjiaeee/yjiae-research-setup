# 编辑器找不到已有 Git 仓库
关键词：Git VS Code 仓库识别 missing config value GIT_CONFIG_VALUE_0 GIT_CONFIG_COUNT

**适用** Git 进程报缺少临时配置值，原仓库仍存在。

**做法** 仅查看环境变量名，检查 `GIT_CONFIG_COUNT` 声明的键值对是否完整。若发现残缺，在测试子进程的环境副本中排除整组残缺的 COUNT、KEY_n、VALUE_n 配置。在目标目录重试 `git rev-parse --show-toplevel`。保留全局配置及有效的组织配置。

**验收** 返回预期仓库根目录，编辑器重新识别仓库。重启编辑器前保护未保存的工作。
