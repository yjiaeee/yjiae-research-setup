# Fiji 与 Weka 批量输入灰度尺度不一致
关键词：Fiji ImageJ Weka TIFF 灰度 8-bit uint8 训练栈 批量转换

**适用** 训练与推理都需要 8 位图像，逐文件自动缩放导致相同输入灰度对应不同输出值。

**做法** 保留原图和编号，按批次标定校正后，训练和推理共用固定上下限 `lo < hi`。用 NumPy 预先转换，同时识别 `.tif` 和 `.tiff`，避免导入时再次缩放。

```python
x = image.astype(np.float64)
u8 = np.rint(np.clip((x - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
```

**验收** 核对编号、尺寸、切片数和数据类型，比较各批次两端饱和比例。分类器性能另行验证。
