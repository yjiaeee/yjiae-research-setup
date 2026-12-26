# Matplotlib 导出时去除生成工具属性
关键词：PNG PDF SVG metadata Creator Producer Software savefig 元数据 图片水印

**适用** 已获绘图授权，导出科研图时发现默认生成工具标识。三种格式的字段不同。

**做法** 将对应字典传给 `fig.savefig(..., metadata=...)`。PNG 用 `{"Software": None}`，SVG 用 `{"Creator": None, "Date": None}`，PDF 用 `dict.fromkeys(["Creator", "Producer", "CreationDate", "ModDate"])`。只处理本次生成文件，保留真实署名和来源。

**验收** 回读 PNG 的 `Image.info`、PDF 文档属性及 SVG 的 `metadata` 节点，保留必要分辨率和矢量内容。
