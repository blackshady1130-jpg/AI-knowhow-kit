# 谈谈 Minimax MSA2 及 Sparse Attn 和硬件协同设计

[原文链接](https://mp.weixin.qq.com/s/QakcjUKEJzL8wTDdXzPpGA)

## TL;DR

前段时间工作太忙, 几个项目并行一起做, 正好有些已经告一段落了, 但是还有一些工作深陷泥潭...

上周末任性给自己放个假吧, 来写写 Minimax M4.  先说结论 Minimax M4 是一个非常好的硬件和 Model Arch 协同设计的工作, 很欣赏他们 Technical Report 标题所阐述的模型设计思路: 《MiniMax M4: The Intelligence Frontier Under Compute Constraints》[1] , 在算力约束下如何构建前沿的模型.  整个模型总参数 2.74T 每Token 激活参数仅66B, 激活参数比仅 2.4%, 它也是第一个公开使用 Sparse Attention (MSA2)的 3T 参数级模型, 这也是我比较喜欢这个工作的原因, 因为以往的一些分析[《详细分析一下Attention, Sparse or Linear?》](https://mp.weixin.qq.com/s?__biz=MzUxNzQ5MTExNw==&mid=2247499323&idx=1&sn=7bbb6dc556fbee9c9144323c5104b330&token=789227403&lang=zh_CN&scene=21#wechat_redirect)都阐述 Linear Attn 或许是一个错误的选择.

另一方面是 MFlashKV, 其实在今年很早的时候, 在讨论做阿里云 KVCacheStore(KVCS) 时, 就在和几个 Infra 的同学一起讨论过, KVCache 直接通过 GPU initial 的接口去 G3.5 读写, 避免中间过的存储层, 这样就很干净的实现了存算分离, 避免了在计算的 Prefill 和 Decode 节点上大量的 KVCache 占用和调度上根据 KVCache 的亲和性调度. MFlashKV 通过 Indexer pre-lookup 很好的处理掉了原有的 Layer-wise KVCache Load 的延迟约束, 直接卸载到 SSD 的处理也很巧妙.

作者也在zhihu上有一篇详细的介绍文章 《MiniMax Sparse Attention 2：从硬件第一性原理到超长上下文训推与 Agent RL 系统》[2]. 本文我想详细来谈谈这个话题, 另外在写本文的时候, 顺手 vibe 了一个 attention co-design 的计算器,

 `https://zartbot.github.io/attn_co_design/` 

 可能能够帮助到其它需要协同设计的朋友们, 也欢迎大家来捉虫...

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPaoTgmKTqo0X92v4ep7SzWyLCYhTO6V5wzqk6uExAJwd5UPJV2PvIqPMEHwnyQIcibZkq3xic09p1SwkWNRKb0IYqF1X4TQqyBUg/640?wx_fmt=webp&from=appmsg#imgIndex=0)

# 1. Overview

M4 的 Hidden-dim 为 7,168, 共包含 68 层, 其中前 4 层为 Dense 层, 后续 后续为 64 层 MoE 层, 包含 384个 Router Expert 和 1 个 Shared Expert, TopK = 4 , 专家的中间层维度为 5120.  在整个 M4 模型中并没有采用其它模型中常见的 Hybrid Attention 架构, 而是全部层都采用 MSA2  《MiniMax Sparse Attention 2: Hardware-Efficient Long-Context Modeling at Frontier Scale》[3].

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPbQc4liaCH8ktyx6LUNDdibMHa4C9eo6NLQTJXGxa7AnWAnRjsMGH1CnibldUrLW0m4UC0nfQnfl3iazXvaRicqbicBFLVVVuiaeoPN20/640?wx_fmt=webp&from=appmsg#imgIndex=1)

相关参统计如下表所示:

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPac1RQt6R5tG8Ho8xLMSSDJ7NVpUIxDNUydnr4ug4J8rOicN3FY9sWIfEyVNibJInBoicZEUAPDOicQBuUXn9C2TuN3lYvVHWpSgqI/640?wx_fmt=webp&from=appmsg#imgIndex=2)

然后, 我来手算一下参数:

* **64 层 MoE 专家参数** : 每个 SwiGLU 专家包含 `gate`, `up`, `down` 三个线性矩阵, 参数量为 $3 h f = 3 \times 7,168 \times 5,120 = 110,100,480$ ( **110.10M** ). 全部 64 个 MoE 层共有 $384 + 1 = 385$ 个专家/层, 总计 $64 \times 385 \times 110.10\text{M} = \mathbf{2.7129\text{T}}$ 参数; 每 token 激活 4 个路由专家 + 1 个共享专家 = 5 个专家/层, 激活参数量为 $64 \times 5 \times 110.10\text{M} = \mathbf{35.232\text{B}}$.
* **68 层 MSA2 注意力投影参数** : 单层包含主分支 $W^Q$ (`234.881M`), $W^{KV}$ (`1.835M`), $W^O$ (`176.161M`) 与 Indexer 分支 $W^{IQ}$ (`14.680M`), $W^{IK}$ (`0.918M`), 合计  **428.474M 参数/层** ; 全 68 层共  **29.136B**  参数 (100% 激活).

注意力投影与 64 层 MoE 小计即达  **2.742T 总参 / 64.368B 激活参** , 叠加 4 个稠密层 (L0-L3) 的 FFN, 词表 Embedding/LM Head, RMSNorm 以及 ~631M ViT-H 视觉编码器 (~1.6B 活跃参数), 与官方公布的  **2.74T 总参 / 66B 激活参**  吻合. 模型参数 2.74T 使得模型本身的性能也很不错, 另一方面后训练的工作也很扎实. 并且由于 MSA2 和 MFlashKV 的设计, 整个模型推理效率也非常高, 特别是在国产卡上的模型架构-硬件架构的协同设计:

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/llFnu58nOPY4MC04OoCwvLADrExSiagq4xbnCPCjc0x7Om8jyPwuZKcaO4YYyUhwC3ebBKMxztWNMEFxLDs9MChlnGcYLMH4ZP1Zj8xmZRzE/640?wx_fmt=webp&from=appmsg#imgIndex=3)

另外需要计算一下路由专家 FP4 权重所需要的容量: 按照 128 维块含 64 B FP4 数据与 8 B ScaleFactor, 单个路由专家权重占 `61.932 MB`, 单 MoE 层 384 个路由专家占 `23.782 GB`, 全 64 层占 `1.522 TB`. 在 EP16 专家并行部署下 (每卡驻留 24 个路由专家), 单层单卡路由专家权重读取量 `1.4864 GB`, 我们期望在 Memory-Bound 的 FFN 计算时, 能够为 MSA2 异步获取 LookAhead 的 KV 提供足够的时间, 这一点将成为对 MSA2 设计的一个硬件上的约束.

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/llFnu58nOPYM5VOzBXzzw17JPXoaEEqCalANGkYZTf0dUQym8ZqicUvia2JxiaBv6VkWlpmmwyj4apqpoWcUEib6ILFNatqSgYDOPiasVeBib268w/640?wx_fmt=webp&from=appmsg#imgIndex=4)

# 2. Attention 的算法/硬件协同设计

在讨论 MSA2 之前, 这一章我们先来从宏观的硬件约束上谈谈 Attention 算子常见的问题, 然后再来谈一些算法上的取舍. 这些内容不光对设计模型架构的算法工程师有用, 对于那些真心关心如何设计GPU/XPU 硬件的人也同样适用. 正如 Steve Jobs 经常引用计算机先驱 Alan Kay 的那句话： *“真正认真对待软件的人，应该自己做硬件”(People who are really serious about software should make their own hardware)* , 而如今把软件换成模型架构也应该相同.  这也是一个软硬件协同的 RSI 的过程, 可能也要几代硬件和几代算法协同演进才能进一步完善.

## 2.1 硬件约束

表面上看, 标准的缩放点积注意力 (Scaled Dot-Product Attention, SDPA) 只有短短一行公式:



$$
\boldsymbol{O} = \mathrm{softmax}\left(\frac{\boldsymbol{Q}\boldsymbol{K}^\top}{\sqrt{d_k}}\right)\boldsymbol{V}

$$



其中:

* Query张量 $\boldsymbol{Q} \in \mathbb{R}^{N_q \times H_q \times d_k}$
* Key 张量 $\boldsymbol{K} \in \mathbb{R}^{N \times H_{kv} \times d_k}$
* Value 张量 $\boldsymbol{V} \in \mathbb{R}^{N \times H_{kv} \times d_v}$
* 另外对 GQA/ MQA 还可以定义头共享比为 $G = H_q / H_{kv}$

当序列长度 $N$ 从传统的 4K 迈向 128K 乃至 1M 时, 这一公式在真实 GPU/NPU 硅片上会同时撞击多个相互耦合的物理墙.

### 2.1.1 约束1: Memory Capacity Bound( KVCache Capacity Wall)

在自回归 Decode 阶段, 为了避免每生成一个新 token 都重算全部历史上下文的 KV 投影, 推理系统必须将历史 $\boldsymbol{K}, \boldsymbol{V}$ 缓存在显存中节省算力开销. 对于 $L$ 层标准注意力模型, 并发 BatchSize 为 $B$, 序列长度为 $N$, 每元素存储字节数为 $b_{kv}$ (BF16/FP16 为 `2 B`, FP8 为 `1 B`, 带 per-16 块缩放的 FP4 为 `0.5625 B`), 总 KV 缓存显存占用为:



$$
M_{\mathrm{KV}} = B \cdot N \cdot L \cdot H_{kv} \cdot (d_k + d_v) \cdot b_{kv}

$$



若为标准 60 层 MHA ($H_q = H_{kv} = 64, d_k = d_v = 128, b_{kv} = 2\text{ B}$), 单个 token 需占用 `1,966,080 B` (`~1.875 MiB`), 一条 1M 上下文会话的 KV 缓存就高达 `1,920 GiB`, 即便压缩到 68 层 FP8 GQA-8 ($H_{kv}=8$), 单条 1M 会话仍需 `136.0 GiB`.

因此, 最近两年的模型架构上, 大家都在考虑如何能够进一步压缩 KVCache 的占用量.

### 2.1.2 约束2: Memory Bandwidth Bound

依据 Roofline 性能模型, 任何算子在硬件上的可达吞吐 $P_{\mathrm{att}}$ 受限于算力峰值 $P_{\mathrm{peak}}$ (TFLOPS) 与显存带宽 $B_{\mathrm{mem}}$ (GB/s) 之较小者:



$$
P_{\mathrm{att}} = \min\left(P_{\mathrm{peak}},\; I \cdot B_{\mathrm{mem}}\right), \qquad I = \frac{\mathrm{FLOPs}}{\mathrm{Bytes}_{\mathrm{HBM}}}, \qquad I^* = \frac{P_{\mathrm{peak}}}{B_{\mathrm{mem}}}

$$



其中 $I$ 为算子的 **算术强度 (Arithmetic Intensity, AI, 单位 FLOPs/Byte)** , $I^*$ 为芯片的 **算术强度拐点 (Ridge Point)** . 只有当 $I \ge I^*$ 时算子才进入 Compute-Bound, 否则处于Memory-Bound, 算力利用率退化为 $I / I^*$.

在单请求自回归解码 ($N_q = 1$) 下, 主注意力核心需要计算 $\boldsymbol{Q}\boldsymbol{K}^\top$ 与 $\boldsymbol{P}\boldsymbol{V}$ 两次矩阵乘, 总浮点运算量为:



$$
\mathrm{FLOPs}_{\mathrm{dec}} = 2 H_q T (d_k + d_v)

$$



其中 $T$ 为实际参与注意力的历史 token 数 (Full Attn $T = N$, Sparse Attn $T = k B_k$). 若 $\boldsymbol{K}, \boldsymbol{V}$ 独立存储, 单步需读取的 HBM 字节数为 $T H_{kv}(d_k + d_v) b_{kv} + H_q d_k b_q + H_q d_v b_o$. 当 $T$ 较大时, 读写 $\boldsymbol{Q}, \boldsymbol{O}$ 的固定开销可忽略, 解码渐近算术强度坍塌为极其简明的闭式表达式:



$$
I_{\mathrm{dec},\infty}^{\mathrm{sep}} = \frac{2 H_q T (d_k + d_v)}{T H_{kv}(d_k + d_v) b_{kv}} = \frac{2 G}{b_{kv}}

$$



### 1.1.3 约束3: TensorCore / MMA Tile 的 Shape

TensorCore 在执行 Tile based MMA 时, 针对一些较小的维度 $M_{\mathrm{MMA}}$ GEMM 无法打满, 特别是针对一些 NPU 平台, 通常 TensorCore 有很大的 Shape 导致实际利用率很低. 在自回归解码 ($N_q = 1$) 的单 KV 头分组计算中, 沿行维度打包进矩阵左操作数 $\boldsymbol{Q}$ 的有效行数恰好等于头共享比 $G$ (配合 $N_q$ 步投机解码则为 $N_q G$). 因此, 单步解码的 MMA 有效行利用率满足:



$$
\eta_{\mathrm{MMA}} = \min\left(1,\; \frac{N_q \cdot G}{M_{\mathrm{MMA}}}\right)

$$



其实这里也是一个值得硬件架构师考虑的问题, 整个系统的 TensorCore 的架构在满足更高的指标算力的时候, 还需要考虑实际情况下一些较小的 Tile 维度带来的影响.

### 1.1.4 约束4: SFU(exp) / Softmax

过去几代 Nvidia GPU 从 BF16 到 FP8 再到 FP4 , 同时TensorCore峰值算力也在翻倍增长, 而执行 Softmax 的指数运算单元 SFU 的吞吐受到芯片面积的约束并没有显著的跟上算力的增长. 定义芯片的硬件 MMA/SFU 配比为 $R_{\mathrm{HW}} = P_{\mathrm{MMA}} / P_{\mathrm{SFU}}$ (单位 `FLOPs/exp` ).

对于标准注意力核心, 每计算 1 个注意力分数元素的指数 $\exp(S_{ij})$, 对应产生的 MMA 矩阵乘算力 (包含 $\boldsymbol{Q}\boldsymbol{K}^\top$ 的 $2 d_k$ 与 $\boldsymbol{P}\boldsymbol{V}$ 的 $2 d_v$) 为:



$$
\rho_{\mathrm{SFU}} = \frac{2 H_q T (d_k + d_v)}{H_q T} = 2(d_k + d_v)\quad (\text{FLOPs/exp})

$$



因此, SFU 强加给整个注意力算子的最高张量核心利用率天花板为:



$$
\eta_{\mathrm{SFU}}^{\max} = \min\left(1,\; \frac{2(d_k + d_v)}{R_{\mathrm{HW}}}\right)

$$



### 1.1.5 约束5: SMEM 和 RF 的容量

这是一个值得关注的点, 特别是针对训练环境的 Backward 算子. FlashAttention 通过规避 $O(N^2)$ 中间注意力矩阵 $\boldsymbol{P}$ 落盘 HBM, 将 Q 分块 $\boldsymbol{Q}$ ($B_r \times d_k$), 梯度分块 $d\boldsymbol{O}$ ($B_r \times d_v$), 双缓冲 KV 分块 $\boldsymbol{K}, \boldsymbol{V}$ ($2 \times B_c \times d$) 以及局部得分/梯度暂存块 $\boldsymbol{P}, d\boldsymbol{S}$ ($B_r \times B_c$) 全部装入 SM 的 SMEM 和 RF 中. bwd 采用双缓冲时的片上 SMEM 需求为:



$$
M_{\mathrm{SMEM}}^{\mathrm{bwd}} = B_r(d_k + d_v) b + 2 B_c \cdot d_{\mathrm{kv\_store}} \cdot b + c_p B_r B_c b

$$



其中独立 KV 下 $d_{\mathrm{kv\_store}} = d_k + d_v$, 共享 KV 下 $d_{\mathrm{kv\_store}} = d_k$, $c_p \in \{1, 2\}$ 对应紧凑复写 (`1`) 或保守保留 $\boldsymbol{P}, d\boldsymbol{S}$ (`2`).这直接制造了头维度选择的"上下夹击": $d_k + d_v$ 太小撞击 SFU 墙, 太大又瞬间击穿 SMEM 墙.

### 1.1.6 约束6: 长上下文 $O(N^2)$

在 Prefill 阶段 ($N_q = N$), 因果稠密注意力的总计算量为:



$$
\mathrm{FLOPs}_{\mathrm{prefill}}^{\mathrm{dense}} = L \cdot H_q \cdot (d_k + d_v) \cdot N^2

$$



引入稀疏注意力虽然将主分支复杂度从 $O(N^2)$ 压降至 $O(N \cdot T)$, 但若采用动态可学习索引器 (Indexer) 在全序列上打分选出 Top-$k$, Indexer 自身的扫描开销依然是 Prefill $O(N^2 / C)$ 与 Decode $O(N / C)$ ($C$ 为索引键序列压缩率). 于是当 $N$ 足够大时, Indexer 反客为主成为主导瓶颈.

### 1.1.7 约束7:  跨层级存储与互联墙

当单卡显存装不下长上下文 KV 缓存时, 系统必须面对两大跨边界墙:

1. **NVMe SSD / Host DRAM 卸载墙** : NVMe SSD 的最小物理读页为 `4 KiB`. 若采用 Token 级随机稀疏 ($B_k = 1$), 读取单个 `256 B` token 必须拉取整张 `4,096 B` 物理页, 产生 `16.0x` 读放大; 若每 token 维度含非 2 次幂的因子, 无论如何对齐都会在 `4,096 B` 边界处发生跨页撕裂.
2. **低互联卡多卡分布式墙 (TP vs CP)** : 在无 NVLink 的低带宽互联卡, 对 MQA ($H_{kv} = 1$) 或 MLA 施加张量并行 (Tensor Parallelism, TP) 无法切分单个 KV 头, 导致所有 TP 卡被迫 **全量复制同一份 KV 缓存** . 转向序列并行 (Context Parallelism, CP) 虽能消除复制, 但全历史跨卡交换 KV 会迅速打爆 PCIe 总线, 倒逼稀疏通信去重与跨层共享机制的出现.

## 2.2 协同设计

传统算法研究往往孤立地审视单个超参数, 例如只问"把头维度放大到 256 能不能降 PPL", 或者"把 KV 头缩到 1 会不会损精度". 然而前面一个小节大概阐述了硬件层面的各种约束,  Attention 的每一个架构决策都在同一时刻改写五类稀缺物理资源的供需方程:

* Tensor Core 矩阵算力 ($P_{\mathrm{TC}}$)
* SFU 吞吐 ($R_{\mathrm{SFU}}$)
* SM 片上内存 (SMEM / RF / TMEM)
* 片外显存带宽与容量 (HBM / GDDR)
* 跨层级外部存储与多卡互联 ( PCIe / NVMe SSD / NVLink)

也正是因为这个原因, 才逐渐出现了 GQA / MQA / MLA 一类的算法降低访存量, 提升 $I$ 能更好的使用硬件.

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPanmANdrb1PkkHwE0J0E8KYjicunpBXN3mzhybW2XRHA7rQNHiaQ2Y5dWLUjfFGibMnaR5rHFDHXZXMRZWrZcwibD0TESr8fwMNYYY/640?wx_fmt=webp&from=appmsg#imgIndex=5)

## 2.3 谈谈 DeepSeek Sparse Attention 的演进

我们来从DeepSeek 的几代演进来看看 Sparse Attention 算法的变化. 我们可以把它归纳为一个五维结构压缩方程:



$$
\mathcal{T}_{KV}^{(\mathcal{A})} = \left( \Pi_{\mathrm{prec}}^{(\mathcal{A})} \circ \Pi_{\mathrm{layer}}^{(\mathcal{A})} \circ \Pi_{\mathrm{seq}}^{(\mathcal{A})} \circ \Pi_{\mathrm{head}}^{(\mathcal{A})} \circ \Pi_{\mathrm{chan}}^{(\mathcal{A})} \right)\!\left( \mathcal{T}_{KV}^{\mathrm{raw}} \in \mathbb{R}^{L \times N \times H_q \times (d_k + d_v)} \right) 

$$



其中五个正交算子分别对应:

* $\Pi_{\mathrm{head}}$ ( **头共享轴** ): 将 $H_q$ 个查询头映射到 $H_{kv} \ll H_q$ 个键值头 (共享比 $G = H_q / H_{kv}$), 极限为 $H_{kv} = 1$ (MQA);
* $\Pi_{\mathrm{chan}}$ ( **通道潜态轴** ): 通过低秩联合投影 (MLA) 或层内键值合一 (`Shared-KV`, $K = V$) 压缩单位置特征宽度 $d_{\mathrm{store}}$;
* $\Pi_{\mathrm{seq}}$ ( **序列稀疏与聚合轴** ): 沿时间维 $N$ 动态挑选活跃子集 $\Omega_i$ ($|\Omega_i| = T \ll N$) 降低算力, 或直接将连续 $m$ 个 Token 池化压缩为 $N/m$ 条主记录;
* $\Pi_{\mathrm{layer}}$ ( **跨层复用轴** ): 打破每层独立建库的 $O(L)$ 惯例, 让多个深层复用锚点层的全局 KV 与选块索引 ($L \to L_{\mathrm{eff}}$);
* $\Pi_{\mathrm{prec}}$ ( **存储量化轴** ): 将缓存从 BF16 ($2\text{ B}$) 依次推进至 FP8 ($1\text{ B}$), MXFP4 ($0.53125\text{ B}$) 与原生分组缩放 FP4 E2M1 ($0.5625\text{ B}$).

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPYWDcNtwbssqiaHlnKUENprJQd2Ln7JSo1Xf5IPV3Qib7LXtp5CLBq7syxibibktibyibwWjibooEtcErVdvR1nphwlApzSVkwkdRFicjQ/640?wx_fmt=webp&from=appmsg#imgIndex=6)

### 2.3.1  MHA / GQA / MQA / MLA 怎么选?

首先我们来看看从 MHA 到 GQA/MQA/MLA 的过程, 在 DeepSeek V2 之前, 工业界缓解 MHA 显存墙的主流方案是  **GQA**  (Grouped-Query Attention) 与  **MQA**  (Multi-Query Attention), 即让多个查询头共享同一份 Key/Value.

然而 DeepSeek-V2 的消融实验发现: 直接削减 $H_{kv}$ 虽然省显存, 却会显著损伤模型的表示容量与验证困惑度 (PPL). 由此引出了 MLA 的核心设计哲学: 把"长期`缓存`的维度" 与 "多头`计算`的维度" 解耦,  DeepSeek-V2  **没有砍头的数量** , 而是把原来 128 个头的 KV 投影矩阵合并分解:

* 先用一块压缩矩阵 $W_{DKV}$ 把输入压成一个 `512` 维联合潜向量 $\boldsymbol{c}_j^{KV} \in \mathbb{R}^{512}$
* 每个查询头都会用 **各自独立的上投影矩阵** $W_{UK}^{(h)}, W_{UV}^{(h)}$ 把 $\boldsymbol{c}_j^{KV}$ 重新展开成 `128` 份互不相同的 $\boldsymbol{k}_j^{(h)}, \boldsymbol{v}_j^{(h)}$, 然后跑标准  **MHA** .

很有趣的是, 它的出发点是对 MHA 做联合低秩压缩; 但它在解码推理做完"矩阵吸收 (Matrix Absorption)"之后, 数学和算子上严格等价于一个"超宽维度的 Shared-KV MQA"

##### 渣注:

看到这里, 我们会心一笑, 大家突然顿悟: MLA 之所以又省显存效果又好, 根本原因不是"展开成 128 个窄头", 而是它在吸收态下相当于一个"足够宽 (512 维) 的 Shared-KV MQA", 宽到足以让 128 个查询头各自提取不同子空间而不互相打架.

也就是说在 DeepSeek-V2的消融实验中削减 $H_{kv}$带来的性能影响, 实质上可以通过加宽 KV 的维度补上来, 那么很简单的选 Shared-KV MQA 就行了. 剩下来的问题就是 $d_k + d_v$ 要加多宽? 这里就需要一个硬件协同的设计了,  $d_k + d_v$ 太小撞击 SFU 墙, 太大又瞬间击穿 SMEM 墙.

其实这里也有一个 co-design 的机会, 对于算法哥而言 $d_k + d_v$ 的真实的算法上的需求是多大, 那么硬件设计 SM 的时候就需要考虑这样的约束了.

### 2.3.2 序列维度

第二个维度是在序列维度上构建, 在 NSA 之前, 学术界提出过大量稀疏注意力方法, 但在大规模训练与推理落地中普遍遭遇两大死穴:

1. **训推不一致导致精度崩塌** : 绝大多数方法仅在推理期对稠密预训练模型做事后剪枝 (Post-hoc Pruning), 模型在训练期从未适应过稀疏分布, 强行剪枝极易在复杂推理与大海捞针中掉点;
2. **算法稀疏不等于硬件加速** : 传统 Token 级稀疏让不同注意力头挑选各自零散的不连续 token, 导致 GPU 显存读取严重非合并 (Uncoalesced Memory Access), 且 Tensor Core 填充率极低.

然后 DeepSeek 设计了 NSA:

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/llFnu58nOPaJUkRufbypj0yELCrNN9I2kWzhib8fsJZMe5JUfWw2JhBXZnYbwFxq4icSHQQNgIcNzteHeObrJfOibzjmBFHuW2B4okdg2vC0mQ/640?wx_fmt=webp&from=appmsg#imgIndex=7)

大概有一个算法上的直觉:

1. 压缩(Compression)的部分尽量获得全部输入的一个摘要
2. 滑动(Sliding)窗口获得最近的context关注的注意力焦点
3. 根据top-n选择(Selection)把压缩时导致的很多重要的细粒度信息的损失给补了回来

然后设计上还是采用 GQA 做 Group-Centric Tiling 的方式处理. 这也是导致潜在的 GQA 和 MLA (吸收后类似于 MQA) 的技术路线上不兼容, 然后 top-n 的选择在长程任务上也并没有省 KVCache 的容量撞到容量墙, 同时 Indexer 需要双份的计算, 整体 Attention 的效率也不行. 最终它没有进入到任何 DeepSeek 的主线模型. 但是 确立了 DeepSeek 后续所有长文稀疏架构的灵:  **"宏观压缩 + 精准检索 + 局部滑窗" 三元范式** .

然后 DeepSeek 基于 DeepSeek-V3 MLA 的底座, 提出了 DSA, 不动 MLA 的主干潜空间表示, 而是在 MLA (MQA 吸收态) 前方外挂一个超轻量的 Lightning Indexer, 动态挑出 Top-2048 个最相关历史 token 喂给 MLA 主分支, 从而以极低的继续预训练成本将注意力复杂度从 $O(N^2)$ 降至 $O(N \cdot k)$ ($k = 2{,}048$).

然后 Indexer 通过 KL 蒸馏训练的方式也成了后续 Sparse Attn 模型的范式. 就此基本上整个 Sparse Attn 的基础范式差不多确定了: 基于 Shared-KV MQA 的骨干, 然后一个 Indexer 在相对较低的维度选择 top-k 块, 然后对选中的块做 Attn 计算.

后续的 CSA 和 HCA 则是在序列维度上基于块进行压缩的演进路线....具体可以参考[《DeepSeek-V4详细分析(1): 算法和模型结构》](https://mp.weixin.qq.com/s?__biz=MzUxNzQ5MTExNw==&mid=2247498168&idx=2&sn=6a431b410ea135fe8d37873a1d0c2111&scene=21#wechat_redirect).

### 2.3.3 跨层共享

Sparse Attention 最早的跨层共享的工作应该来自智谱的 IndexCache, 通过在相邻层之间共享 top-k token 索引来砍掉冗余的 indexer 计算, 在长上下文下几乎不损精度并降低延迟.

然后在 DeepSeek V4.1 Flash 上对跨层共享这个维度进行了Scale , 具体可以参考[《详细分析 DeepSeek-V4.1 Flash 技术报告(1) : 模型结构》](https://mp.weixin.qq.com/s?__biz=MzUxNzQ5MTExNw==&mid=2247499768&idx=1&sn=d00b5f17a59ec29634538da5ab9acabd&scene=21#wechat_redirect). 一方面是YOCO这样的降低 Prefill 的运算量, 另一方面是跨层 KV 共享, 并且针对 Indexer的运算复杂度也考虑了 Full / Reindex / Reuse 几种模式.

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPY9VlS9G4Z5yEwasqJDmGhmd5Mx32JVV0ZVxnuSQmyCRia5rTWQeUZk1V0pAQaxE7eQ7AUXsj8IIxAJnLPrO9mxrpybnSWsE5Fc/640?wx_fmt=webp&from=appmsg#imgIndex=8)

# 3. MSA2

下面我们来谈谈 Minimax 的 Sparse Attn 算法, 我们先来看看 MSA 再逐渐分析 MSA2.

## 3.1 先从 MSA 谈起

MiniMax Sparse Attention(MSA)[4] 基于 GQA 构建 Sparse Attention. 原因作者在知乎也阐述了, 前代 MiniMax-M3 的 MSA (v1) 是在一个已经锁死超参的旧 Full Attention (4-KV GQA, $H_q=64, H_{kv}=4, G=16, d_k=d_v=128$) 模型上改造出来的, 带着历史包袱. 所以它也遇到了前述的各种硬件上的约束, 大致总结如下:

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPZjIMaB2DB8UFXMvibVp8RUJtribBEhXicETEGa7iaAEEibsicMBWuka1kjgB0eU3ib3ewcUGKnf30iaGU4u2cqPqh3FWW7TGwJv4yAoQs/640?wx_fmt=webp&from=appmsg#imgIndex=9)

## 3.2 MSA2 的设计

如果重新训练一个新模型, 设计就很简单了. 根据前一章的分析来进行推演, 首先我们会选择基于 Shared-KV MQA 来替代 GQA, 然后根据$d_k + d_v $ 在硬件SFU 和 SMEM 的包络下选择, 维度选择 256 应该没问题, 其它值列了一个表:

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/llFnu58nOPa319zBvQJ28qFEk3yAssWZhSWUDh4VAqmMhzBQakzsIfAoS31MVCbxw7Tt724NibNFUvWiaho38cS635GVeYe0kDVAHGfWFuJRA/640?wx_fmt=webp&from=appmsg#imgIndex=10)

然后查询头的数量上, 考虑到 TensorCore 的 M 维度打满, 选择 128. 接下来还要继续考虑 Indexer 的情况, 通常我们希望通过 FP4 来做 Indexer 的计算, 但是此时可能需要考虑在 FP4 的情况下, SFU的算力问题, Minimax 的选择就是在这个地方避开使用 Softmax, 采用 Indexer Max 归约, 其实这里考虑的是 Top-K 的选择 token 个数是否能够比较完整的覆盖到 Top-P.

![图片](https://mmbiz.qpic.cn/sz_mmbiz_jpg/llFnu58nOPYLUQbXl8YGeyvDWOLjiaic8FCCg1z2NlXcBbDnUlRKiaSHoJ4SeUibV3GqNVTdeFSMKia402BVcHKKzAcDvDmJDY1zWF4vGVNf1O6w/640?wx_fmt=webp&from=appmsg#imgIndex=11)

然后是针对超长序列的 $O(N^2)$的代价, 如果单个 token 的 KV 很大, 还是很多导致 HBM 放不下从而 batchSize 上不去. 此时一个取舍是要么像 DeepSeek 那样做 KVCache 的跨层共享, 要么就是能够用一种相对便宜的介质替换. Minimax 很聪明的选择 SSD. 然后后续的设计就很清楚了, 要保证 4KB 页对齐, 需要怎么做? TopK的选择从 tokenwise 变成 Blockwise, 然后 Bitmap 的设计....

然后借鉴 IndexCache , 既然跨层可以共享 Indexer , 那么从计算机体系结构的视角, 预测几层后的 Indexer 然后通过预取来规避 PCIe 带宽不足导致传输时间过长的问题, 这样 Lookahead 的设计就出来了, 工程上 MFlashKV 的构建也就完善了, 然后再考虑 SSD 容易写坏的一系列问题, 其实只要存储池够大就行了....当然这里还涉及到一些推理系统构建的问题, 存算分离的架构和无状态的 Prefill 和 Decode 节点对于整个系统 Scale 会有很大的优势.

当然还有一些针对训练的 CP 的并行设计, 和通信量优化等手段, 例如MagiSparse 等...另外针对 RL 场景的 Tree-MSA 考虑的也很完善.

# 4. 结语: 软硬件协同设计的下一站 (给算法哥与硬件架构师的共同启示)

写到这里, 引用的 Alan Kay 那句名言  *"People who are really serious about software should make their own hardware"* :

**1. 给模型架构师 (算法哥):** 别再像过去那样闭门拍完 $(H_q, H_{kv}, d_k, d_v, B_k)$ 再扔给 Infra 同学去"优化一下内核"了. 你今天随手敲定的一组头维度和块大小, 已经在物理定律里锁死了这套模型未来 18 个月在 HBM, Tensor Core, SFU, SMEM, NVMe SSD 和 RDMA 集群上的命运.

**2. 给 GPU / XPU 硬件架构师:**  知乎评论区里有位读者问得特别扎心: "如果未来国产卡 (比如昇腾 950DT 的下一代) 针对性地拉高了 SFU/`exp` 吞吐配比, 或者超节点把网算比大幅拉升, 那针对当前芯片配比极致反向编译出来的架构, 跨硬件可迁移性会不会下降? Attention 设计的第一性原理到底该是什么?"

今天 B200/GB300 的 $R_{\mathrm{HW}} = 1{,}024$, SMEM `228 KiB`, MMA `M = 128`, NVMe `4 KiB` 页把帕累托最优解推到了 $(128:1,\; 256/192\text{ Shared},\; B_k=16,\; m=2)$ 这个点; 明天如果下一代 XPU 架构师看到这类 Co-design 报告, 决定把片上 SMEM/TMEM 翻倍到 `512 KiB`, 把 SFU 面积配比拉回来, 把小 $M$ Tile 利用率做好, 或者像我们前文畅想的那样把 GPU-initiated 直通分级存储硬件原语做进互联里, 那么模型架构的甜点坐标自然会顺着新的方程组漂移到更高的智能密度平面上.

模型架构师用硬件方程反推下一代 Attention, 硬件架构师用前沿 Attention 的瓶颈反推下一代 SM, Cube, SFU 与互联拓扑, 这正是我们在前文反复强调的软硬件协同 RSI (Recursive Self-Improvement).

好戏, 才刚刚开始.

参考资料

[1] 

MiniMax M4: The Intelligence Frontier Under Compute Constraints:  *https://github.com/MiniMax-AI/MiniMax-M4/blob/main/docs/MiniMax\_M4\_Technical\_Report.pdf*

[2] 

MiniMax Sparse Attention 2：从硬件第一性原理到超长上下文训推与 Agent RL 系统:  *https://zhuanlan.zhihu.com/p/2115219664502642621*

[3] 

MiniMax Sparse Attention 2:Hardware-Efficient Long-Context Modeling at Frontier Scale:  *https://arxiv.org/pdf/2612.07395v1*

[4] 

MiniMax Sparse Attention:  *https://arxiv.org/pdf/2606.13392*
