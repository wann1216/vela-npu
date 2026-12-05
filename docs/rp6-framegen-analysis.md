# rp6-framegen 源码分析：可以借鉴什么

> 项目：`VVowaz/rp6-framegen`（Retroid Pocket 6 / Armada Linux / Adreno 740）
> 与我们的场景完全同构：同一颗 GPU、同一套系统、同样用 Decky 插件管理。

## 1. 呈现模式：强制 FIFO（最可能解决我们的崩溃）

`layer/src/layer.cpp:627`

```cpp
sci.presentMode = VK_PRESENT_MODE_FIFO_KHR;  // 生成的帧由 vsync 节流
```

不只设一次，还**改写了应用的 present mode 列表**（`layer.cpp:639-654`）：

```cpp
// swapchain_maintenance1 允许应用逐帧切换呈现模式，这里只放行 FIFO
static const VkPresentModeKHR fifo = VK_PRESENT_MODE_FIFO_KHR;
```

我们那边：Vela 日志 `pace=1 pm=2`，即 **mailbox**。mailbox 在 gamescope 下
容易出现「队列深度与合成器预期不符」，昨晚两次 SIGABRT 都在插帧层加载之后。

**结论：先试把 Vela 的呈现模式改 FIFO，而不是继续调倍率。**

## 2. 交换链图像数按倍率追加

`layer.cpp:630`

```cpp
sci.minImageCount = std::max(ci->minImageCount, caps.minImageCount) + (mult - 1);
if (caps.maxImageCount) sci.minImageCount = std::min(sci.minImageCount, caps.maxImageCount);
```

生成帧要占位，图像数必须够；不够就直接放弃插帧并记日志（`layer.cpp:680`）：

```cpp
if (n < caps.minImageCount + (mult - 1)) logf("only %u images ...");
```

**我们缺这一步**：Vela 拿到 8 张图就直接插，超预算就退化。

## 3. 运动估计用硬件块匹配，不用神经网络

`layer/src/engine.cpp:33 / 277`

```cpp
VK_IMAGE_USAGE_SAMPLE_BLOCK_MATCH_BIT_QCOM
sci.flags = VK_SAMPLER_CREATE_IMAGE_PROCESSING_BIT_QCOM;
```

实测开销：**1080p ×2 约 2.1 ms/真实帧**（README）。
我们 NPU 路径：**16.45 ms/真实帧**，几乎顶满 60 帧预算。

Adreno 740 的纹理单元本来就带 SAD 引擎，做运动估计是「顺手」，不额外占算力。

**结论：NPU 不是唯一选择。轻量档可以走 QCOM 块匹配。**

## 4. 实时控制走共享内存

`layer/src/live.hpp`

```cpp
// /dev/shm/rp6fg-live-<uid> 映射进内存，present 路径上是普通内存读，无系统调用
struct LiveControl {
    uint32_t enabled, mult;
    uint32_t appid, width, height, activeMult;
    float realFps, outFps, cpuUs, submitUs;
    uint64_t heartbeat;
    uint32_t adaptive;   // 1 = 按帧时间自动选倍率
};
```

插件写、层读；层每秒回写统计。**双向、零系统调用**。

我们现在靠轮询 `/tmp/vela-live/*.ini` 文本文件，改参数要等下一帧甚至重启游戏。

## 5. 自适应倍率

`adaptive=1` 时按游戏实际帧时间选 2/3/4 倍，填满刷新率：

```
60 fps → ×2      40 fps → ×3      30 fps → ×4（120Hz 屏）
```

比写死 30→60 更抗波动。

## 6. 工程化细节

| 做法 | 我们的痛点 |
|---|---|
| `tools/doctor.sh` 逐项自检（层可见性、扩展、权限） | 昨晚花一小时才定位「伪 HOME 导致层不加载」 |
| `install.sh` / `uninstall.sh` 幂等，保留用户配置 | 我们靠手改文件，容易残留 |
| 容器内构建，不污染宿主 | 我们直接改 AppImage |
| 每游戏 profile + `Default` 继承 | 我们的 per-game env 是文本文件 |

## 优先级建议

| 优先级 | 改动 | 预期收益 | 风险 |
|---|---|---|---|
| P0 | 呈现模式改 FIFO + 图像数 + (mult-1) | 可能直接解决崩溃 | 低（只改两行） |
| P1 | 换掉轮询，改共享内存 | 改参数即时生效 | 中（要改两边） |
| P2 | 加自适应倍率 | 帧率更稳 | 低 |
| P3 | 硬件块匹配路径 | 从 16ms 降到 ~2ms | 高（要写 GPU 管线） |

**先做 P0**：两行改动，验证「崩溃是不是 mailbox 引起的」。
