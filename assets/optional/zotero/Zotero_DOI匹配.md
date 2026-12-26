# Zotero 按文章编号检索为空时用 DOI 核对
关键词：Zotero 本地文库 API DOI HTTP 200 空列表 文章编号 题名 匹配

**适用** 已启用本地 API，按文章编号检索返回 HTTP 200 和空列表，且有目标题名与非空 DOI。

**做法** 先用题名前缀获取候选，再忽略 DOI 大小写和首尾空格进行精确匹配。

```python
url = "http://127.0.0.1:23119/api/users/0/items"
params = {"q": title.rstrip(".")[:45], "limit": 12}
r = requests.get(url, params=params, timeout=10)
r.raise_for_status()
```

**验收** 将 `r.json()` 中每项 `data.DOI` 与目标 DOI 比对，核实唯一匹配的题名和作者。零命中或多命中单列待核。接口未运行时可核对已有文库导出文件。
