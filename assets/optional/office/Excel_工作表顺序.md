# Excel COM 新增工作表顺序颠倒
关键词：Excel XLSX Worksheets.Add After 工作表顺序 倒序 Value2

**适用** 新工作簿只有一张空白表，指定 `After` 仍出现反序。

**做法** `sheets` 按目标表序保存非空矩形数据，逆序前插。

```python
for i, (name, rows) in enumerate(reversed(tuple(sheets.items()))):
    ws = wb.Worksheets(1) if i == 0 else wb.Worksheets.Add()
    ws.Name = name
    ws.Cells(1, 1).Resize(len(rows), len(rows[0])).Value2 = rows
```

**验收** 保存关闭后用 `app.Workbooks.Open(path, 0, True)` 只读重开，核对表名和顺序，抽查公式及 `Value2`。
