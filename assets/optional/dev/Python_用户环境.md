# 同一解释器在不同终端找不到包
关键词：Python conda venv pip 依赖 导入失败 ModuleNotFoundError find_spec

**适用** 一个终端可导入，另一个终端却缺包，或隔离环境看不到用户安装目录。

**做法** 分别用目标解释器读取 `sys.executable`、`site.ENABLE_USER_SITE` 以及 `importlib.util.find_spec("包名")`。核对虚拟环境、执行身份和启动参数，注意 `-I` 或 `-s` 会排除用户级安装包。确认实际缺包后再按当前环境约定处理。

**验收** 在真正执行任务的进程中导入并核对 `模块.__file__`、版本和所需功能。设备加速另测。
