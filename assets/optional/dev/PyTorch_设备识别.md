# PyTorch 可导入但训练设备不可用
关键词：PyTorch GPU Intel Arc XPU CUDA torch_python.dll torchvision 训练设备

**适用** 训练退回 CPU、导入依赖时报库加载失败或显卡不可见。

**做法** 先查[解释器和包位置](Python_用户环境.md)。核对 `torch.__version__`、配套包版本和硬件后端。Intel 显卡用 `hasattr(torch, "xpu") and torch.xpu.is_available()` 检查，NVIDIA 显卡查 `torch.cuda.is_available()`。依实际平台核对配套构建，避免照搬旧机器安装命令。

**验收** 读取目标设备名，确认模型和数据所在设备，运行一个小批次前向、反向，核对损失值。
