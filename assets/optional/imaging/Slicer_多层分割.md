# 3D Slicer 多层分割标签复用与统计表错配
关键词：3D Slicer MRI MRB seg.nrrd pynrrd Segment Layer LabelValue 分割 质心 重叠

**适用** 分割名称缺失、不同图层复用标签值，或统计表顺序与分割不一致。

**做法** 使用 pynrrd，以 C 顺序读取。仅当图像轴序为 ZYX、分割为 ZYXL，且空间原点、方向及前三维尺寸一致时，按层号和标签值共同提取第 `i` 个分割。

```python
labels, h = nrrd.read(path, index_order="C")
layer = int(h[f"Segment{i}_Layer"])
value = int(h[f"Segment{i}_LabelValue"])
mask = labels[..., layer] == value
```

**验收** 用体素数和同一物理坐标系下的质心逐段核对统计表，检查重叠体素。坐标系不一致或匹配有歧义时停止自动归并，保留原始分割。
