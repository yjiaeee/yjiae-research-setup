# OpenCV 连续预览时复用通道缓冲区
关键词：OpenCV cv2.split 图像分通道 预览卡顿 缓冲区 内存分配 shares_memory

**适用** 连续拆分分辨率固定的三通道 uint8 图像，逐帧分配内存开销较大。

**做法** 在循环外按首帧 `f` 的大小分配缓冲区，循环内复用。

```python
buf = tuple(np.empty(f.shape[:2], np.uint8) for _ in range(3))
for frame in frames:
    out = cv2.split(frame, buf)
```

尺寸、类型或通道数变化时按新帧重建缓冲区。跨帧保留的通道须先复制。

**验收** 用 `np.array_equal` 与常规拆分结果逐通道比较，并以 `np.shares_memory(out[i], buf[i])` 核对复用情况。相同输入重复计时，比较耗时中位数。
