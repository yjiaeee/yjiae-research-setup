# PyMuPDF 文档关闭后读取页对象报错
关键词：PDF PyMuPDF fitz ValueError: document closed 页数 正文提取

**适用** 离开文档上下文后查询页数或使用已失效的页对象。

**做法** 对含文本层的 PDF，在文档打开期间读取页数和正文。下例中 `p` 为 PDF 路径。大文档可逐页写出，只保留后续所需的值。

```python
import fitz

with fitz.open(p) as doc:
    n = len(doc)
    pages = [page.get_text() for page in doc]
```

**验收** 退出上下文后检查 `len(pages) == n`，抽查正文。若提取结果为空，核对原页是否为扫描图像或空白页。
