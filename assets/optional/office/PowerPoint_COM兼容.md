# PowerPoint COM 表格文字溢出与线宽类型错误
关键词：PowerPoint PPTX 表格 越界 TextFrame AutoSize WordWrap BoundWidth Line.Weight Int32 Double

**适用** 给原生表格单元格设置自动缩放或换行时报“指定的值超出了范围”，或 PowerShell 赋整数线宽时类型转换失败。

**做法** 保留表格原排版。读取 `table.Cell(r,c).Shape.TextFrame2.TextRange` 的 `BoundWidth` 和 `BoundHeight`，与单元格扣除对应内边距后的宽高比较。线宽用 `$ln.Weight = [double]$weight` 赋值。

**验收** 用 `app.Presentations.Open(path, True, False, False)` 只读重开，逐页执行 `slide.Export(png, "PNG", w, h)`，按原比例检查文字截断、换行和线宽。
