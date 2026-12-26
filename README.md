# Yjiae 科研工作流配置

一个用于 Codex 的中文 Skill。通过离线问卷整理研究背景、绘图风格和协作偏好，生成科研自画像、`AGENTS.md` 及可检索的 `METHODS` 方法库。已有规则会先合并、再预览，由你确认后写入。

**[下载 Skill 压缩包](https://github.com/yjiaeee/yjiae-research-setup/releases/latest/download/yjiae-research-setup.zip)**　·　[版本记录](https://github.com/yjiaeee/yjiae-research-setup/releases)　·　[模块与部署](references/deploy.md)　·　[GPL-3.0](LICENSE)

![离线问卷中的分组配色选择页，三张示例图使用同一组模拟数据](docs/questionnaire.png)

## 快速开始

1. 解压下载的 ZIP，把整个 `yjiae-research-setup` 文件夹放入用户技能目录 `~/.agents/skills/`。仅供某个项目使用时，放入项目的 `.agents/skills/`。确认 `SKILL.md` 在该文件夹的第一层。[Codex 技能目录说明](https://learn.chatgpt.com/docs/build-skills)
2. 在 Codex 中发送下方提示词。若技能列表未更新，重启 Codex。
3. 在本机打开问卷，选填后进入「核对与导出」。把导出的 JSON 发回当前对话，或直接粘贴配置。Codex 会根据回答准备草稿和变更清单。

```text
用 $yjiae-research-setup 帮我配置科研工作流。
先给我离线问卷，只使用本次提供的资料。保留已有的有效规则，
列出拟修改的文件、差异和备份位置，等我确认后再写入。
```

只想调整绘图偏好时，可以直接说「用 $yjiae-research-setup 只更新绘图风格，保留其他设置」。也可以跳过问卷，通过对话补充必要信息。

## 离线问卷

[科研工作流配置.html](assets/科研工作流配置.html) 可在解压后直接用浏览器打开。共 5 类、24 道题，内含 27 个绘图示例。每题均可跳过或补充说明，自动下一题可以关闭。

| 分类 | 可填写的内容 |
| --- | --- |
| 绘图风格 | 分组配色、坐标轴、分布图、趋势图、热图、多面板布局 |
| 图稿与导出 | 图内语言、字体、输出格式、位图分辨率 |
| 科研自画像 | 研究问题、数据与方法、成果、可使用的资料范围 |
| 协作偏好 | 回复方式、写作习惯、代码修改和绘图权限 |
| 本机配置 | 方法模块、生效范围、配置文件位置 |

页面在当前浏览器标签页暂存回答。关闭前请导出 JSON，换机时可以重新导入。问卷不会自动上传回答，发送给 Codex 前请核对其中的个人信息和本机路径。

## 会生成什么

- **科研自画像**记录本人确认的研究主线、项目、数据、方法与验证标准。
- **AGENTS.md** 保存通用协作规则和方法库入口。遇到未解决的冲突时保留原文，交由本人选择。
- **METHODS** 包含 7 条通用方法，覆盖样本匹配、图像漏拍与错序、折外核验、文献检索和 PDF 处理。另有 15 条方法可按需启用。

| 可选模块 | 用途 |
| --- | --- |
| `plot` | Matplotlib 科研绘图偏好、样式脚本与导出元数据 |
| `office` | Windows 上的 Word、Excel、PowerPoint 自动化 |
| `imaging` | Fiji、3D Slicer 和 OpenCV 图像处理 |
| `zotero` | 通过本地 API 匹配 DOI |
| `dev` | Python 环境、Git、PowerShell、PyTorch 与 PyInstaller |
| `title` | 支持相应接口的 Windows 版 Codex 对话命名 |

## 权限与部署

读取其他对话和写入正式配置分别需要确认。问卷中的资料范围只表示意向。使用者可以仅提供本轮资料，也可以明确指定可读的历史对话范围。

部署脚本先在临时目录准备草稿，预览通过后生成本次编号。正式写入前会核对原文件和预览编号，备份被修改的原件，并在写入后回读。未填写的问卷项目保留原偏好。

基础部署脚本使用 Python 3.9+ 标准库。绘图脚本需要 Python 3.10+、NumPy 和 Matplotlib，蜂群图另需 Seaborn。其他模块按本机环境选择。没有合适的 Python 环境时，可按文档手动合并。

[问卷导入](references/questionnaire.md) · [画像整理](references/profile.md) · [部署与恢复](references/deploy.md)

## 许可证

Copyright © 2026 Yjiae

本项目采用 [GNU 通用公共许可证第 3 版](LICENSE)（`GPL-3.0-only`）。
