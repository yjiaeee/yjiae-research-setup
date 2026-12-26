# Word COM 找不到已存在的文档
关键词：Word DOCX Documents.Open 文件不存在 绝对路径 PDF 分页 ExportAsFixedFormat

**适用** PowerShell 能读取文档，但 Word COM 接收含正斜杠的路径后提示找不到文件。

**做法** 转换输入路径，独立 Word 实例只读打开。`$pdf` 使用新文件绝对路径。

```powershell
$p = (Get-Item -LiteralPath $f -ErrorAction Stop).FullName
$doc = $word.Documents.Open($p,$false,$true,$false)
try {
    $doc.Repaginate()
    $doc.ExportAsFixedFormat($pdf,17)
} finally {
    $doc.Close(0)
}
```

**验收** 回读 PDF，核对页数、分页、目录、表格和图注。需更新域时先在文档副本上操作。
