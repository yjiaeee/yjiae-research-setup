# PyInstaller 旧包的 PYZ 名称不一致
关键词：PyInstaller 打包 旧版 依赖 KeyError PYZ.pyz PYZ-00.pyz CArchiveReader

**适用** 核对自己的打包程序时，按固定名称读取 PYZ 报 `KeyError`。

**做法** 对可信程序使用 `from PyInstaller.archive.readers import CArchiveReader`。执行 `a = CArchiveReader(exe)`，其中 `exe` 为本机程序路径。用 `[k for k, v in a.toc.items() if v[-1] == "z"]` 确认实际名称。只有唯一条目时，才用 `a.open_embedded_archive(name).toc` 只读核对。

**验收** 检查所需模块均在目录中。遇到不匹配先核对版本与归档结构。
