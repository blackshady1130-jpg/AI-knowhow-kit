# Swarm it! 从个体智能到组织智能

[原文链接](https://mp.weixin.qq.com/s/lvuYHT8TRRHfrMZShxxOtg)

过去几个月，我们在研究前沿模型时一直在思考 token 通缩的问题。随着模型越来越聪明，Token Efficiency 不断提高，完成同一项工作所需要的 Token 越来越少，未来推理的需求还能够持续高速增长吗？

METR 最近发布的报告在社区的反响很大，其中有两个数字让我们印象很深。在 Anthropic 内部，Agent 团队每周已经产生数万亿 Output Token。在今年 10 月之前的几个月里，这个数字大约每 19 天翻一倍。

这些 token 主要都是 agent 生产和消费的。从 7 月初到 10 月底，来自人类直接对话的比例从约 15% 降到了不足 3%，来自 Agent 之间群聊的比例则从约 20% 上升到了超过 45%。

同时 agent 已经开始自主管理和组织其他 agent。今年 9 月底到 10 月中旬，为了筛查 Anthropic 模型的异常行为，前后组建了近 50 个 Agent 团队。METR 的研究员只和其中一部分直接沟通，有 19 个团队是其他 Agent 团队自己组建的。

这些观察让我们更深切地感受到，agent swarm 是下一个重要的 scaling 方向，让平行时间有更多的计算发生，解锁更高的智能上限。当完成一次探索的成本下降十倍，就可以选择同时探索十条不同的路径，尝试一些过去不值得立项的问题。

这也是我们重新审视 Agent Swarm 的出发点。本文主要想回答三个问题：

1.协作如何突破个体智能的上限？让 100 个 Agent 各自独立尝试，最后挑出最好的答案，和让它们在过程中相互交流、接力探索，两者究竟能差多少？

2.组织能力是如何通过 harness 设计和模型训练来设计？哪些协作规则需要人类提前写进 Harness？如果只按照把 reward model 加入团队绩效，模型能否自己学会分工、沟通和决策？

3.当智能越来越便宜，谁反而会花更多的钱？如果完成同一项工作的成本下降了 90%，哪些场景愿意把节省下来的预算投入到更大的探索空间？当绝大多数 Token 由更低成本的 worker 模型生产，最前沿的模型作为 planner 又能捕获多少价值？

/

01\.

## Agent Swarm 在 Scale 什么？

今年以前大模型的 Scaling，我们最熟悉的是两个方向：

•Parameter Scaling：在预训练阶段增加参数量，把模型做大。

•Sequence Scaling：在推理阶段让模型多想几步，生成更长的思维链 CoT。

而在今年前沿的模型进步归功于下面两个新的 scaling 方向的进步：

•Parallel Scaling：去给一道难题多分配一些算力和 agent team，可以让很多 Agent 同时尝试不同的解法，分享各自的发现

•Depth Scaling：可以让模型在生成每个 Token 时反复经过同一组网络层，增加计算深度。后面有机会我们会另外写一篇，和大家分享 Depth Scaling 里的核心技术 Loop Transformer。

今天我们讨论的 agent swarm 就是 Parallel Scaling 的核心思路。agent 之间在工作过程中不断交换 context 来合作出更好的智能。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh1kQjm0aSXESNYHUfGVQ9OfKqaphNkgzDBHoTBjGk9NtMmTzZ5ibUFdq6dDvRzFxibZ7jOAqSGtB6zVylwE09BsLXYkgicz6gc47M/640?wx_fmt=png&from=appmsg#imgIndex=1)

对比早期的 multi agent 是在并行完成不同工作。Multi Agent 这个思路在早期的时候主要体现在 Deep/Agent Research 上。例如四个 Agent 分别阅读四家公司的财报，另一个主 agent 去对信息做 integration。

当时 multi agent 还对智能没什么提升，主要价值是速度、信息覆盖面和工作吞吐量。

而现在的 Agent Swarm 协作通信模式已经比之前的方式高效许多，例如 Agent A 找到新算法，B 改善算法的效率，C 找到反例，D 根据反例修正原来的方法。主要价值是知识的累积与组合。

Scaling Discovery through Test-Time Communication  *这个研究* 发现，在 ARC-AGI-3 实验中，具有通信能力的 k 个 Agent，可以取得大约 4k 个独立 Agent 的成功率。在特定研究任务上，团队甚至可以解决大量独立 Agent 都没有成功解决的问题。

其背后的机制是 Verified Progress Sharing：一个成员已经验证的突破，可以成为其他所有成员继续搜索的起点。这使得一个团队不需要每个成员都从头发现所有知识。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh37bRjPAWKu0cAGetrAW8mGOFKlZ9fyrGWDrUyhpdxfAtVcOu3GwxJHHIpzW3ticdqicwnU1pZkMCRUUtibqE3kF7Gq9obc177VVQ/640?wx_fmt=png&from=appmsg#imgIndex=2)

因此顺理成章就有了下一个问题，应该怎么设计 swarm。既然 agent swarm 这么有价值，是不是可以让所有 Agent 组成一个巨大的团队？

02\.

## Agent Swarm 组织学：分而治之

现在的主流已经是在第三种方案基础上进化了：多个小型 Swarm 独立探索，团队内部共享发现，团队之间保持竞争和搜索多样性。

*Test-Time Compute Scales Better with Parallel Agent Teams* 这篇 paper 的实践就是为了去验证为什么大家会选择这个思路：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh2NtUpuibAC856K3VVia50ugOKYh3bMPsrTf49sFiaB2hAw2EjftfD0yqKcxMS2kiae7yXmINZ7xovBvN0TmSyMZfPrrFmicE7QAQS4/640?wx_fmt=png&from=appmsg#imgIndex=3)

A. 100 个独立 Agent

探索多样性高，但每个 Agent 都需要自行完成全部研究。

B. 一个 100 Agent 的大团队

可以共享成果，但容易过早形成共同的研究方向

C. 10 个独立团队，每组 10 个 Agent

团队内部协作，团队之间保留独立性，最终由 Verifier 选择最佳结果。

Researcher 们在 GPU Kernel、形式化数学证明和科学计算等 12 个长程任务上进行了实验。

小团队并行是效果最好的：

独立 Agent 的问题是平均能力偏低；单个大型团队的问题是只产生一次团队级尝试，无法充分利用多次独立探索带来的统计收益。

小团队可以在两者之间寻找平衡。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh2uRYpuqG05ic2tb8qZN7Jkww0icfHD6eklTwiaV1Hg7ImTUSKMVPeoBvcJGbulLKcmKRVszqWgWiaZichXsia38Fwqb3kuzNx490ic1w/640?wx_fmt=png&from=appmsg#imgIndex=4)

Researcher 观察到，当一个 Agent 找到当前最好的方案时，其他 Agent 会迅速放弃自己的探索方向，开始复制和改进这个方案。比如在某次实验中，八个成员中的六个，在十分钟内重新提交了其他成员刚刚发现的最佳解。

在小团队中，这种行为可以提高效率；但在大团队中，它可能导致所有成员过早收敛。因此 Agent Swarm 并不应该追求最大化信息共享。

理解了基本的 agent 组织学，我们就来研究下几家 SOTA agent harness 在 swarm 模块上做了哪些工作。

03\.

## Frontier Agent Swarm Harness 在做什么

我们研究了 Claude Code、Antigravity 等主流 harness 是怎么做 agent swarm 的。最大的感受是 Context Efficiency 比 Parallelism 更重要。 多开几个 Agent 很容易，难的是让每个 Agent 都能及时拿到自己需要的信息，同时少花时间处理和自己无关的进展。

研究过程中把 agent swarm harness 大致拆解成了研究以下五个子问题，接下来对每个产品分别介绍其特点。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh3AT07DZabianeS6dJgHKE1P6fETk4S1bcbUD90quIg2s58HrkOrwX2X2kWJQyMtsDc3kpicyFOAVMic8ibia9t8t0dgf1e6qbaAWWc/640?wx_fmt=png&from=appmsg#imgIndex=5)

## Google Antigravity

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh2LfggZIWnba2dEh0AxSicJw1icaibToVaWwrhMBW2xT8uyKPONTHalZQ7wnSXoPwEuaH0ia2Bug43Uibkbzsbl2ic1mx04obhuiaQZIs/640?wx_fmt=png&from=appmsg#imgIndex=6)

Coordinator 负责理解任务、分解任务、创建 Worker 并明确分工。每个 Worker 有自己的 Context，可以同时执行工具调用，也可以通过共享消息板直接联系其他成员。

这里最值得关注的是 Event-driven Agent Execution。这让 Agent 不需要不断轮询其他成员的进展。处于 Waiting 状态时，Worker 可以休眠，不消耗模型 Token。当其他成员通过 @mention 提及它时，它就会被唤醒，继续工作。

还有三个细节值得注意。

第一，共享消息板。从开发者的实测记录看，board.jsonl 记录共享消息，members.json 保存成员信息。

Agent 可以知道哪些消息已经处理、哪些消息是新的。人也可以回顾某个研究方向为什么发生变化。这相当于把 Swarm 的部分运行历史，从单个模型的 Context 中转移到外部可追溯的系统状态中。这一点对长程任务尤其重要。

第二，Fork机制。从现有会话的某个节点分出一个新会话，可以沿用此前的消息和工具输出。

举个例子，一个研究 Agent 已经花了一个小时理解某个问题，现在发现两种可能的技术路线。传统 Subagent Delegation 通常需要把已有研究重新概括成一份 Brief，交给两个新的 Agent。这一过程中可能丢失重要细节。如果能够复制合适的研究上下文，就可以像 Git Branch 一样，从同一个起点出发尝试两条不同的路径。

当然，完整复制历史 Context 也可能增加后续的推理成本。

第三，Swarm 通信图。可以观察谁 @ 了谁、提及了多少次，复盘整个协调过程。这可能会成为 Agent Observability 的一个重要组成部分。

仔细拆解，Antigravity 提供了几种不同的组织方式。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh1upvwS5lLZOCDyw92v5M4FUzKQicM8zYib8XbL2DbY3Z9ticVuurn89P7G17hzdgj0GoVCibiclgUKLkPwbq3fdM5UYvCibXjDJPjQ0/640?wx_fmt=png&from=appmsg#imgIndex=7)

其中 Teamwork 比较有意思，又在 swarm 的基础上针对长程任务多设计了几个机制，有点像为了积累数据专门在设计了一个环境：

•Scoping：先与用户确定目标、边界和验收条件。

•Milestones：将大任务拆成多个可以独立验收的阶段。

•Specialized Roles：由不同角色承担实现、批评、挑战与审计。

•Exclusive Ownership：尽可能避免多个成员同时修改同一文件引起冲突。

## Claude Code

Claude Code 的方案从外部看与 Antigravity 类似，但组织结构和公开实现细节有一些区别。

Claude Code 的 Subagents 与 Agent Teams 是两件不同的事。Subagent 主要解决 Context Isolation 和任务委派问题，完成后向主 Agent 汇报。Agent Teams 则是把多个独立 Claude Code Session 组织成一个能够协作的系统。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh30LWibISqiabgpbmsxCQTs9ZTnrDq4w9Jialw1l0z0DgibfbTHRbhRibs8u9sPjl0QPiciaGic4bjIhwUj1NeKBhrCGQWVxShjGZ3PS8w/640?wx_fmt=png&from=appmsg#imgIndex=8)

Claude Code 的设计对比 Antigravity 更加简洁 minimal 一些，更多决策交给了模型的智能本身：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh1ZKsMk6SepzqVabak5Kj4dic5oibIOMR6iaBTMuTCVq7Ucn4NfcRl1rbNxfoicdMwN3AmehG6dF01fA3C218WUXmFAYia0Q6TKwqIU/640?wx_fmt=png&from=appmsg#imgIndex=9)

举个例子，两个 Agent 分别改了同一个接口的前端和后端。两边都说自己改完了，谁来确认它们还能一起跑？

Claude Code 会在 TaskCompleted 这一步加一个 Hook。比如，有人要把任务标成完成，先跑一遍联调测试。测试没过，Hook 就可以拦下这次操作，把报错信息发回给 Agent，让它接着改。

实现一个 Swarm 的最小可行架构，未必需要复杂的分布式 AI 系统。任务队列、独立会话、消息传递和持久化的状态存储，就能构成基本的 AI 组织。

真正困难的是模型能不能合理使用这些能力，以及系统扩大之后这些简单机制是否仍然可靠。其中，如何分工、何时沟通，大概率需要模型自己学会。

## Google 与 Anthropic 的核心区别

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh3HFNwkF3aL9r6P3nLWicbeTiaBhmoOibCTqSHspe8yiaZIg7nfLu6iaIIDXA3qtagJK3XpeeicTO57q9scElgg3Z1ibgeEuUKK9ictucc/640?wx_fmt=png&from=appmsg#imgIndex=10)

Antigravity 更强调把不同组织形态产品化，Claude Code 则提供相对灵活的 Agent Teams 机制，让用户和模型定义具体的工作方式。

04\.

## 下一代 Agent Swarm：训练进智能的组织能力

Replit 研究：最聪明的单体，不一定是最好的组织者

在  *Throwing Headcount at the Problem*  研究中，Replit 发现在同一个 Harness 中，GPT-6.2 Astra 的 Solo 表现强于 Opus，但团队规模增长到 32 个之后，部分任务的表现反而下降。

他们把六个模型放进同一套 Harness 里，分别去优化 NumPy、SQLite、SQLGlot 和 Git。每次都给两个小时，怎么分工由模型自己决定。

单个 Agent 做的时候，GPT-6.2 Astra 四项都排第一。但在 NumPy、SQLGlot 和 Git 这三项上，32 个 Astra 还不如一个 Astra。

换成 Opus 5.5，结果就很不一样。拿 NumPy 来说，一个 Opus 优化完以后，13 项测试的加速比中位数是 3.7 倍。32 个 Opus 一起做，达到了 18.9 倍。

同一套工具，为什么会有这么大的差别？研究者去翻了它们的聊天记录。Opus 把 82% 的消息发在公共 Board 上。大家按任务开讨论串，谁在改哪一块、已经试过哪些方法，后面进来的成员都能看到。Astra 发在 Board 上的消息不到 40%，每个 Worker 平均要给 Coordinator 发约 15 条私信。Opus 的这个数字是 1.4 条。

比如，一个 Worker 发现某个办法行不通。如果只告诉 Coordinator，接下来还得靠它判断谁需要知道，再转述一遍。写在这个任务的讨论串里，下一个来领任务的人就能直接看到。

这说明 Organizational Capability 可能是一项相对独立的模型能力。

之前的研究主要围绕如何设计更好的 Agent Harness，但 RSI 一定会挑战这个前提：为什么 Agent 的组织形式一定要由人类事先编写？

把组织协作能力加入 RL reward

s³ 这篇论文 这个研究的实验中每个 Agent 使用共享的模型权重，拥有独立上下文，可以自主决定什么时候工作、发送消息、阅读其他成员的消息。

Researcher 使用了一种以团队为单位的 GRPO 式训练方法。与传统 GRPO 的主要区别，是把相互比较的单位从单次回答变成了整个团队。在训练过程中，不再主要评价某个成员自己是否表现良好，而是评价整个团队的最终结果及 Token 消耗。

如果某个团队成功解决问题，且使用较少 Token，那么产生这一结果的协作行为会获得正向学习信号。

更重要的是，作者发现模型能够自主形成不同的研究角色，并学习何时需要独立探索、何时需要分享和读取发现。

文章一开始是一个很简单的实验。四个 Agent 各自拿到一个只有自己知道的数字。只要其中任何一个把四个数从小到大排好、交上去，全队就算答对。

研究者让两组 Agent 用同样的工具互相发消息，试了两种奖励方式：

•按个人成绩给奖励。只有自己交对答案才有奖励。训练到后来，越来越多的 Agent 先等着看别人的数字，有些干脆一直不报数。团队成功率只有 13%。

•按团队成绩给奖励。只要有人答对，大家都能拿到奖励。同样答对的情况下，团队消耗的 Token 越少，奖励越高。最后每个 Agent 大致只在开头 broadcast 一次自己的数字，团队成功率到了 93%。

Researcher 像前面说的那样改了 GRPO reward，让一个 Agent 先报出自己的数字，哪怕最后提交答案的是队友，它也能从中受益。

换另一个题目，让 Agent 在一连串房间里找出口，它们又学会了另一种分工。走到岔路口，先说自己要走哪扇门，搜完再告诉队友这条路有没有出口。和同样拿团队奖励、但不能通信的对照组相比，四个 Agent 重复搜索的房间少了接近一半，成功率高了 19 个百分点。

在这两个例子中，RL reward 让 agent 自己探索出了两种不同的分工方式：报数的时候，大家最好一开始就把信息都分享出来；找出口的时候，大家最先要商量的，恰恰是怎么分头走。

Agent 之间一定要用自然语言交流吗？

对于 agent 之间沟通自然语言未必是最高效的事情，尤其最近 frontier model 的 CoT 都越来越短，Non-CoT intelligence 在逐渐提高。

SwarmEvolve 这篇研究就在探索这个很有意思的问题。 两个使用相同权重的模型，有没有可能直接传递 KV Cache，不需要把通信过程都序列化成语言。

SwarmEvolve 每一轮运行 450 个低成本的 Latent Agent，分为十个小组，每组 45 个成员。每个成员进行 40 步 Latent Reasoning，不必逐步生成自然语言。系统依据内部表示的差异过滤高度重复的候选，再让 Summarizer 读取保留成员的 KV Cache，形成新的方案，再进入执行与验证环境，选择好的结果成为下一轮进化的起点。

在 21 个数学发现和科学计算任务上，对照方法 60 分钟 vs SwarmEvolve 3–8 分钟。

这个方法的启发是未来有可能更加接近 Model-level Organization，多个模型实例直接共享内部计算状态，并组合各自的表示。这就和今天 CoT 开始变短了一样。但这肯定不是今天的重点，因为要真掌握这个能力还需要过程数据。

05\.

## Agent Swarm 如何解锁更多经济价值？

### Agent Swarm 会让用户多做哪些事？

1.用计算换时间。Long Horizon 让一个 Agent 沿着一条路线走得更远，Swarm 则让更多路线在同一段时间里一起往前走。N 个 Agent 各用 D 个 Token，基础用量就是 N × D，还要加上相互通信和验证的开销。

2.从一次性交付变成持续优化。在 NanoGPT Speedrun 中，METR 粗略估计人类专家获得 1% 加速需约 $2,500；部分 Agent 的总成本约 $1,000，却实现了近 10% 加速。而且人类和 Agent 的优化方向不同：Agent 的加速更多来自 Kernel（64% vs 人类 24%）。这说明在清晰的反馈环境中，原来不值得投入专家时间的优化可以持续进行。

3.用户开始尝试原来根本不会立项的项目。Paradigm 的作者称其团队在数天内用超过五种编程语言重写 Tempo，以寻找性能和安全性的提升空间。他建议把工程目标从局部修改改成数量级优化和系统性验证。

这可能是比存量任务增长更重要的需求来源：过去有大量潜在价值的项目，因为人力或工程成本太高，从未成为市场上的显性需求。Swarm 降低搜索成本之后，工程师可以改变目标本身。Paradigm 给出的是实际使用案例，尚没有证明这些额外项目的商业 ROI 或长期需求弹性。

与此同时，前面的组织学意味着多个独立 Swarm 可以在各自内部合作、相互竞争。这有点像人类社会并不是只有一个超级实验室在做科学研究，而是多个实验室分别尝试不同路径。只要探索还具有边际价值，Test-time Scaling 就有机会持续更久。

### Agent Swarm 价值会流向什么模型

Cursor 的 SQLite 优化实验让我们感觉在 agent swarm 范式下，价值还是会向最头部的智能集中。或者说形成 SOTA 模型做 planner，开源模型做 worker 的分工：

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh15vcWr2Eyl7vrY32Sle9IQCicp8hVQrVtI0bOEc5VPxApIBI7wKM362Fic0qNOMKChiczZRNMItoKNvd3z9DeouicblLfibsfWIrgg/640?wx_fmt=png&from=appmsg#imgIndex=11)

Opus + Composer 组合的模型开销下降约 87%，但 Opus 作为 Planner 仍取得约 69% 的支出。这说明廉价模型可能承接大多数 Token，而少量关键决策仍然由 Frontier Model 捕获较高的价值份额。需要注意的是，份额高不代表绝对收入高：相比全 Frontier 的反事实，总支出实际上大幅减少。

另一个更有意思的观察：Fable 5 的 Token 单价约为 Opus 4.8 的两倍，但它消耗的规划 Token 更少，Planner 账单反而略低。与此同时，它的 Worker 消耗数倍 Token，整个 Run 更贵。也就是说，Frontier Planner 既是推理资源的消费者，也是下游推理需求的分配者。

### 接下来 token 价值解锁场景的 roadmap

最近 Token Efficiency 不断提高，其实是能让 Agent Swarm 落地的关键解锁要素。想提出这样一个思维框架，将 Intelligence Demand 按照经济价值函数分为三类：

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh1eUayuGY6dLsMM3A5ovX2mpW3UicI8ib28EwdH7OQ1jhkGSFNQ7iaT59b53dSYnhsLoTGqG8gzr3aRsS8MquiakrBlgERzenAWWkE/640?wx_fmt=png&from=appmsg#imgIndex=12)

1.门槛型需求：够用就行。例如翻译、信息提取、标准化客服。任务存在明确的质量门槛，跨过门槛后，更多智能的边际价值很低。Token Efficiency 提升会直接压缩单任务消耗，Agent Swarm 更多是一种提高效率和可靠性的工具。这类需求增长主要依赖任务数量的扩张，TAM 主要来自存量劳动与业务成本。

2.竞争型需求：零和博弈，内卷性任务。例如 Quant Alpha、网络攻防、商业竞争。智能的价值来自相对优势，即使模型已经足够聪明，竞争对手的进步也会迫使自己继续投入。Token Efficiency 提升带来的成本节约，可能被竞争性再投入所吸收；Agent Swarm 则提供了进一步扩大智能投入的技术路径。这类需求具有战略必要性，但总支出仍然受到经济奖池的约束。

3.探索型需求：正和博弈，开拓性任务。例如科学发现、药物研发、算法创新。更多智能有机会创造更多经济价值，任务不存在固定的终点。Token Efficiency 提升降低了探索成本，而 Agent Swarm 有望突破单体模型的 Scaling 瓶颈，使更大规模的计算投入能够持续转化为经济回报。两者可以形成正向循环。这类需求的 TAM 不再受限于人力成本，而取决于智能能够创造多少新增经济价值。

过去几个月，我们经常讨论一个问题。如果模型越来越聪明，完成同一项工作所需要的 Token 越来越少，推理的需求还能够持续增长吗？

Agent Swarm 给了我们一个观察这个问题的新角度，去探索更大的搜索空间。当每一次探索变得越来越便宜，我们可能会开始尝试更多过去根本不值得立项的问题。甚至对于已经解决的问题，我们也会重新思考，是否还存在一个好得多的答案。

因此，Token Efficiency 并不必然导致 Token Consumption 通缩，反而是解锁了 agent swarm。关键在于未来 AI 的需求结构，能否从第一类向后两类迁移。
