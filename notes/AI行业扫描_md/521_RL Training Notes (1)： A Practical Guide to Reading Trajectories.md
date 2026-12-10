# RL Training Notes (1): A Practical Guide to Reading Trajectories

[https://kokolerk.github.io/blog/rl-trajectory-audit/](https://kokolerk.github.io/blog/rl-trajectory-audit/)

RL 训练中，阅读轨迹是最容易被低估的日常工作之一。指标告诉我们模型何时出现异常，轨迹帮助我们理解问题出在哪里；而随着 agent 的发展，我们也正在从自己读轨迹，走向指挥 agent 分析轨迹。

---

RL 训练中，一个容易被低估但又非常重要的日常工作，就是阅读训练轨迹（trajectories）。训练指标可以告诉我们模型的表现发生了什么变化，但很难解释这些变化背后的原因。模型为什么不再提升？为什么 reward 突然下降？为什么 reward 持续上涨，模型的实际行为却越来越低效？

这些问题，往往需要回到 trajectory 中寻找答案。

本文结合我在基模公司实习期间的 RL post-training 经验，分享一套自己逐渐形成的轨迹分析习惯：从指标监控开始，定位值得关注的异常轨迹，再通过分析模型的具体行为，理解训练中出现的问题，并进一步找到可能的解决方案。最后，也会讨论 agent 如何参与这一过程，让 trajectory analysis 从人工经验逐渐变成可辅助、可复用的工作流程。

---

## 1 背景：论文里的 Post-training 和工业级 Post-training 差多远？

现在 RL / post-training 方向的论文越来越多，每篇论文似乎都有新的 trick、新的 method 或者新的训练技巧。但把论文中的实验和实际工业级训练放在一起看，会发现两者关注的问题并不完全相同。

学术研究通常会在相对可控的实验环境中，针对某个具体问题提出算法或方法，再通过 benchmark 和实验结果验证其有效性。而工业级 post-training 面临的则是一个更加复杂的系统：数据质量、环境设计、reward 可靠性、rollout infrastructure，以及模型在训练过程中不断变化的行为，都需要持续关注。

在实际工作中，算法本身当然重要，但大量时间也花在一些看起来不那么 glamorous 的事情上：构建环境、准备数据、启动训练、检查指标、阅读轨迹、定位问题、调整数据和训练配置，然后再跑一轮。

以 coding / agentic RL 为例，这类任务具有相对明确的验证方式，也更容易规模化生成训练信号，因此成为当前非常重要的研究方向。但与此同时，它们也带来了新的挑战：模型不仅需要最终完成任务，还需要在有限的 token、runtime 和工具调用预算内，学会有效地与环境交互。

因此，真正影响训练效果的往往不只是使用了什么算法，还包括我们是否能够及时发现数据、环境和模型行为中的问题。

这里有一个很重要的观察：**reward 曲线只能告诉我们结果发生了什么变化，却无法完整反映模型在训练过程中究竟做了什么。**

想知道模型为什么不涨、为什么在刷分、为什么突然崩溃，光看指标是不够的。我们需要进一步检查 trajectory。

这篇文章主要围绕三个问题展开：

* 为什么需要看 trajectory？
* 应该怎么看 trajectory？
* 发现问题之后，如何进行归因并找到解决方案？

以下内容主要记录我在实际 RL post-training 工作中形成的一些观察和经验。

---

## 2 为什么 RL 需要看轨迹：看指标够不够？

在 RLVR（Reinforcement Learning with Verifiable Rewards）中，reward 往往是比较稀疏的。

以 coding agent 为例，一条 trajectory 可能包含几百个 step，中间调用几十次工具、阅读大量文件、修改代码并运行测试。最终测试通过，reward 就是 1；测试不通过，reward 就是 0。

但在这个过程中，模型究竟采取了什么策略，是高效地定位了问题，还是反复搜索、不断试错，reward 本身并不会告诉我们。

举一个简单的例子：

一个 agent 用 100 次搜索找到了关键文件，另一个 agent 只用了 10 次就完成了同样的任务。假设最终测试都通过，那么两条 trajectory 获得的 reward 完全相同。

但显然，第二种行为更加高效。多出来的 90 次搜索并没有带来额外的收益，只是在消耗计算资源和 token budget。

这也是 reward-only training 容易出现的一个问题：**只要最终结果满足 reward 条件，中间行为的效率和质量就不一定能得到有效约束。**

在实际训练中，我经常会遇到类似的情况。比如模型不断搜索、重复调用工具，甚至在思考过程中反复纠结同一个问题。只看最终 reward，很难判断这些行为是否合理。

有些异常会在资源耗尽时暴露出来。例如，模型耗尽 max token budget（通常设置为 16k / 32k），或者超过 sandbox 的运行时间，就可能产生 timeout error。但这只能反映部分严重异常，很多低效行为并不会触发明确的错误。

因此，reward 曲线和 trajectory 提供的是两个不同层面的信息：

* Reward 反映最终结果。
* Trajectory 反映模型实现这个结果的具体过程。

前者帮助我们发现性能变化，后者帮助我们理解变化背后的行为。

这也是为什么在 RL training 中，不能只关注 reward 是否上涨。Reward 不涨时，需要看 trajectory 找到瓶颈；Reward 上涨时，同样需要检查模型究竟是通过什么行为取得了提升。

---

## 3 怎么看轨迹：先看 Metric，再看具体的 Trajectory

在实际工作中，我习惯把 trajectory inspection 分成两个层次。

**第一层是自动化的 metric 检查。**它的主要作用不是直接诊断问题，而是持续监控训练状态，帮助我们判断什么时候需要进一步查看 trajectory。

我通常会重点关注以下几类指标：

| 指标类别 | 具体指标 | 主要关注点 |
| --- | --- | --- |
| Length | Token length、step 数量、total length | 轨迹长度分布是否异常膨胀 |
| Reward | Total reward、format reward 等 performance 指标 | Reward 是持续上涨、进入平台期，还是突然下降 |
| Error | Timeout、token budget exceeded、各类运行错误 | 异常错误的数量和占比是否增加 |
| Thinking | Think token 占比、思考过程中的重复模式 | 模型是否存在思考空转等异常行为 |

例如，平均 token length 突然变长，可能意味着模型开始进行更多探索，也可能意味着出现了重复搜索或无效思考。Reward 进入平台期，则可能意味着模型遇到了能力瓶颈，也可能是数据、环境或训练配置出现了问题。

这些指标本身并不能直接给出结论，但可以帮助我们缩小排查范围。

**第二层才是真正阅读 trajectory。**

这里有一个很重要的习惯：不要只在 reward 不涨的时候看 trajectory。训练过程中，reward 上涨、平台期和突然下降，都可能对应不同的行为变化。

例如：

* Reward 上涨：模型是真的学会了新的解题策略，还是通过某种 shortcut 获得了更高的分数？
* Reward 不涨：模型是缺乏有效探索，还是在重复已有行为，无法找到新的解决方案？
* Reward 下降：模型是出现了行为退化，还是环境、数据或基础设施发生了变化？

我通常不会平均抽样阅读所有轨迹，而是优先关注一些更有可能暴露问题的样本：

| 优先检查的轨迹 | 主要观察内容 | 分析目的 |
| --- | --- | --- |
| Error 轨迹 | 带有 timeout、token budget exceeded 等错误标记的轨迹 | 判断是任务过难、探索过长，还是运行环境出现问题 |
| 异常长轨迹 | Token length 明显超过正常分布的轨迹 | 判断额外的 token 消耗来自有效探索还是重复行为 |
| Reward 平台期的轨迹 | 对比 reward 和 trajectory length 的变化 | 判断模型是否在消耗更多预算，却没有获得相应的性能提升 |
| Reward 从 0 变成 1 的轨迹 | 对比同一道题在不同 checkpoint 下的解题过程 | 判断模型是否真正学到了新的解题策略 |

特别值得关注的是同一道题在不同 checkpoint 下的变化。

例如，早期模型无法完成某个任务，后期模型却成功了。这时候，与其只记录 reward 从 0 变成 1，不如进一步看看模型具体发生了什么变化：它是否更快找到了关键文件？是否减少了无效搜索？是否形成了更合理的修改和验证流程？

当然，在做这种比较时，也需要尽量控制任务分布和采样条件，避免把任务难度或 rollout 配置的变化误认为模型能力的提升。

归根结底，阅读 trajectory 时，我主要关注两个问题：

1. **为什么 reward 涨了，或者为什么没有涨？** —— 理解性能变化背后的原因。
2. **模型在解题过程中是否出现了异常行为？** —— 发现那些无法直接从 aggregate metrics 中观察到的问题。

指标帮助我们找到值得关注的地方，trajectory 则帮助我们进一步理解模型的行为。

![两层审计体系：指标监控触发轨迹审计](https://kokolerk.github.io/images/blog_rl/two-layer-audit.svg)

两层审计：指标负责「该不该看」，轨迹负责「看到了什么」。

---

## 4 Coding 的解题逻辑：四个阶段与各自的 Bad Patterns

面对一条可能包含几百个 step 的 trajectory，如果从头到尾顺序阅读，往往很难快速抓住重点。

我的一个习惯是先按照模型的行为，把 coding agent 的解题过程拆成几个主要阶段，再针对每个阶段检查相应的行为模式。

大致可以分为四类：

**Search / Localization → Planning → Execution → Verification**

需要注意的是，这并不是一个严格的线性流程。模型可能在执行过程中重新搜索，也可能在验证失败后重新规划。这里的四个阶段更多是为了方便我们分析 trajectory，将不同类型的行为进行归类。

![四阶段轨迹框架与各阶段典型 bad pattern](https://kokolerk.github.io/images/blog_rl/four-stage-trajectory.svg)

一条 agent 轨迹的四个阶段，与每个阶段的典型 bad pattern。

### 4 .1 Search / Localization：探索没有边界

这个阶段的主要任务是定位问题、理解代码库，常见动作包括 grep、read、查看文件结构和 git log 等。

比较常见的 bad pattern 是搜索没有明确的目标和边界。

例如：

```
step 41: grep -r "parse_config" src/
         → 12 files matched

step 42: grep -r "parse_config" src/
         → same 12 files, nothing new

step 43: grep -r "parse_config" .
         → wider scope, same result

step 44: read src/config/parser.py
         → finally hits the key file

step 45: grep -r "parse_config" src/config/
         → identical to step 41
```

问题并不在于每一次搜索都是错误的，而在于模型没有明确的搜索假设，也没有有效利用前面搜索得到的信息。

当一次搜索没有带来新的线索时，模型应该根据已有信息调整搜索方向，而不是不断重复相似的操作。

如果这种行为持续发生，模型就可能在定位阶段消耗大量 token 和 runtime，最终甚至因为预算耗尽而无法完成任务。

### 4 .2 Planning：高层解决方案不够完整

Planning 阶段的核心，是模型在充分理解任务之后，形成一个相对完整的解决方案。它需要判断问题的关键在哪里，拆解需要解决的子问题，提出必要的假设，并规划接下来如何通过推理、工具调用或实验来验证这些假设。

好的模型通常能够形成比较全面的计划：不仅考虑最直接的解决路径，也会注意潜在的边界条件、依赖关系和可能出现的失败情况。它知道哪些问题还没有解决，也会为后续的验证留出空间。

但能力较弱的模型，可能从一开始就形成了一个不够完整、甚至存在偏差的方案。例如，它可能过早地锁定某个原因，忽略其他可能性；也可能没有充分考虑任务中的约束和边界条件，导致后续的执行始终围绕一个有缺陷的思路展开。

对于比较复杂的 coding 或 science 任务，这种问题尤其明显。模型可能遗漏一个关键假设、一个重要的实验条件，或者一个尚未解决的子问题。即使后续的推理和执行看起来都很连贯，也可能始终无法真正解决核心问题。

例如，面对一个复杂的代码问题，模型可能一开始就认定问题出在 caching，并围绕这个方向设计修改方案，却没有考虑到 cache invalidation、并发访问或状态同步等其他可能性。后续即使不断修改和测试，也可能一直无法触及真正的原因。

```
think: "The issue is probably caused by caching.
       I'll update the cache key and add a test."

       → modifies the cache key
       → runs the test, still fails

think: "Maybe the cache key is still incorrect.
       I'll try another implementation."

       → modifies the cache key again
       → runs the same test, still fails
```

这里的问题不只是模型有没有采取行动，而是它最初形成的解决方案就可能不够全面。后续的执行虽然在推进，但始终没有重新审视最初的假设，也没有把新的证据纳入整体的问题分析。

因此，分析 Planning 阶段时，我通常会关注几个方面：

* **Problem decomposition：**是否识别并拆解了任务中的关键子问题？
* **Assumptions：**是否明确考虑了必要的假设、约束和边界条件？
* **Solution coverage：**当前方案是否考虑了主要的可能性，是否遗漏了关键因素？
* **Validation strategy：**是否设计了合理的验证方式，并能根据验证结果调整原来的计划？

对于复杂任务，好的 planning 并不意味着一开始就给出完美答案，而是能够形成一个合理、全面且可验证的初始方案，并在获得新信息后持续修正它。

### 4 .3 Execution：行动占比失衡

Execution 阶段主要涉及实际修改代码、调用工具和执行操作。

这里有一个值得注意的现象：一条健康的 coding trajectory 并不一定需要大量 edit。模型需要先理解问题、定位代码，再决定如何修改。因此，read、search 和 planning 占据较多 step 并不一定是坏事。

真正需要警惕的是没有信息增益的重复操作。

例如：

```
edit(file, old="x=1")       → fails
edit(file, old="x = 1")     → fails
edit(file, old="x= 1")      → fails
edit(file, old="x =1")      → fails
```

模型只是不断调整空格和参数，尝试不同的形式，却没有根据前一次失败的反馈调整自己的策略。

这类行为的问题在于，模型虽然一直在行动，但并没有真正推进任务。

所以，判断 Execution 阶段是否健康，不能只看 edit 的数量，更重要的是看每次操作是否有明确目的，以及失败之后模型是否能够利用反馈做出有效调整。

### 4 .4 Verification：通过不等于真正完成

Verification 阶段主要负责检查修改结果是否满足任务要求。

这里比较典型的问题是，模型通过了自己构造的 test case，就直接认为任务已经完成。

但模型自己写的测试可能并没有覆盖真正的问题。

例如，原始 bug 出现在某个边界条件，而模型只针对正常输入构造了 happy-path test。测试全部通过，并不意味着实现真的正确。

这也引出了一个重要问题：**模型完成了自己认为正确的验证，并不等于任务在真实环境中已经正确完成。**

因此，在分析这一阶段时，需要关注模型是否验证了关键假设，测试是否覆盖了真正需要解决的问题，以及 verifier 是否能够可靠地区分正确和错误的实现。

总的来说，这四个阶段帮助我们从不同角度理解 coding agent 的行为。它们不是为了给每个 step 贴标签，而是帮助我们更快地找到 trajectory 中值得关注的部分。

---

## 5 Bad Pattern 解析：Loop

在实际训练中，我观察到过一种比较典型、也比较值得关注的异常行为：模型开始出现大量 loop。

根据表现形式，大致可以分成两类。

### 5 .1 Token-level Loop

Token-level loop 指模型在文本生成层面反复输出相同的 token、短语或者代码片段。

例如：

```
think: "The bug must be in the parser.
       The bug must be in the parser.
       The bug must be in the parser.
       The bug must be in the parser.
       Okay, let me actually open parser.py...
       Wait, parser.py... parser.py..."
```

这类行为比较容易从文本上观察到，但其背后的机制不一定相同。

一种可能的解释是，模型在特定上下文中逐渐形成了重复生成模式，局部 token 的生成概率不断集中，从而使重复行为持续发生。

但需要注意，文本重复并不直接等于 entropy collapse。要进一步判断是否存在熵下降，还需要结合 token-level entropy 和生成分布的变化进行分析。

### 5 .2 Tool-level Loop

Tool-level loop 则更加隐蔽。

它不是简单地重复生成相同文本，而是在 agent 层面不断调用相同的工具，执行相似甚至完全相同的操作。

例如：

```
step 52: grep -r "TODO" src/
         → 3 hits

step 53: grep -r "TODO" src/
         → same 3 hits, nothing new

step 54: grep -r "todo" src/
         → try different casing

step 55: grep -rn "TODO" src/
         → add a flag and retry

step 56: read src/a.py
         → finished reading, forgot what it was looking for
```

这样的行为可能持续几十个 step，却始终没有真正推进任务。

与 token-level loop 相比，tool-level loop 更难通过单个 step 识别。因为单独看每次工具调用，似乎都有一定的合理性；但把整个 trajectory 连起来看，就会发现模型一直在原地打转。

### 5 .3 为什么 Loop 值得关注？

Loop 的问题不只是浪费 token 和 runtime，还可能影响 RL training 本身。

我认为主要有三个方面值得关注：

**第一，中间行为缺乏有效约束。**

在只关注最终结果的 reward setting 下，只要最终结果相同，模型可能无法从 reward 中区分高效和低效的解题过程。

因此，即使模型不断重复搜索、反复调用工具，也不一定会直接受到惩罚。

**第二，可能导致有效训练信号减少。**

以使用组内 reward normalization 的 GRPO 为例，如果同一个 prompt 下的所有 rollout 都陷入相同的 loop，并且最终获得完全相同的 reward，那么组内 advantage 就可能接近零。

这意味着这些 rollout 无法提供多少有效的 policy-gradient learning signal。

**第三，重复行为可能逐渐形成自我强化的模式。**

如果模型在训练过程中越来越倾向于重复某些 token 或 tool-call pattern，那么这些行为可能在后续 rollout 中不断出现。

这是否伴随 entropy collapse，需要结合实际的 entropy 和 repetition statistics 进一步验证。

不过，这里需要强调：**并不是所有 loop 都意味着模型出现了严重问题。**

在实际训练中，适度的重复尝试可能只是正常探索的一部分。真正值得关注的是 loop 的比例是否随训练持续增加，以及它是否开始明显消耗 token budget、降低有效 rollout 的比例，甚至影响最终任务表现。

因此，判断 loop 是否有害，不能只看它是否存在，还需要结合其频率、持续时间、信息增益和训练过程中的变化趋势。

---

## 6 基于轨迹的解决方案

阅读 trajectory 的最终目的并不只是发现 bad patterns，而是根据观察到的行为找到问题，并进一步决定如何改进训练。

我通常把这个过程分成两个步骤：先归因，再寻找解决方案。

### 6 .1 归因：问题到底出在哪里？

同样是 reward 不涨，背后的原因可能完全不同。

例如：

| Trajectory 中观察到的现象 | 可能的原因 | 主要排查方向 |
| --- | --- | --- |
| 思路基本正确，但反复试错，edit 质量较差 | 模型能力不足或训练不充分 | Training |
| 大量 timeout error | 任务过难、探索过长或 runtime 不足 | Data / Infra |
| 测试通过，但实现实际上存在错误 | Verifier 覆盖不充分 | Environment / Verifier |
| 搜索模式固定，反复读取相同文件 | 搜索策略或工具使用存在问题 | Policy / Prompt / Tool |
| 思考过程较长，但始终没有有效行动 | Reasoning 与 Action 脱节 | Training / Prompt |
| 大量轨迹同时出现异常错误 | 运行资源不足或 inference infrastructure 出现问题 | Infra |

这里有一个需要注意的地方：这些映射更多是排查方向，而不是直接的因果结论。

例如，大量 timeout 可能来自任务本身过难，也可能是模型在重复探索，还可能是 KV cache、并发配置或 inference engine 出现问题。

因此，看到某种异常后，还需要结合具体的 trajectory 和运行日志进一步验证。

模型能力不足和环境问题，有时候在 reward 曲线上看起来完全一样，但它们需要的解决方案却可能截然不同。

比如，如果模型反复在某类边界条件上失败，可以考虑针对性补充数据，进行 SFT 冷启动或课程学习；如果问题实际上来自 verifier 漏测，那么修复 verifier 后，同样的模型行为就可能得到完全不同的评价。

所以，归因的意义并不只是给问题贴上标签，而是帮助我们判断下一步应该把资源投入到哪里。

### 6 .2 解法：根据归因选择干预方式

在明确可能的问题之后，就可以根据不同的归因方向选择相应的 intervention。

**如果问题主要来自模型能力：**

可以从训练侧入手，例如调整 learning rate、batch size 或训练算法配置。同时，也可以针对模型薄弱的能力构造补充数据，通过 SFT 冷启动或课程学习，让模型先掌握基本的解决策略，再通过 RL 进一步优化。

**如果问题主要来自数据或环境：**

需要检查任务本身是否合理、reward 和 verifier 是否可靠，以及 prompt 和工具接口是否给模型提供了足够的信息。

例如，如果发现模型通过某种 shortcut 就能获得 reward，可以修复 verifier，补充必要的测试条件；如果模型总是在搜索阶段进行无效探索，也可以考虑改进 prompt 或工具反馈机制。

**如果问题主要来自 Infrastructure：**

则需要从 rollout 和 inference 系统排查。

例如，abort request 比例过高，可能与 KV cache 配置、并发请求数量或资源调度有关；sub-agent 数量过多，也可能导致 inference engine 负载过高，使 rollout 阶段出现大量异常。

这类问题在 trajectory 中可能表现为模型频繁失败或 timeout，但根本原因并不一定在模型本身。

需要强调的是，找到一个可能的解决方案并不意味着问题已经解决。修改之后，还需要在相同或可比较的任务分布下重新进行 rollout，观察原来的异常行为是否减少，以及 success rate、token consumption 和 error rate 是否得到改善。

有时候，一个 intervention 虽然减少了重复搜索，却也可能让模型在困难任务上过早停止探索。因此，除了检查目标指标，还需要关注是否引入了新的问题。

整体来看，trajectory analysis 最终需要形成一个闭环：

**Metric Monitoring → Trajectory Inspection → Diagnosis → Intervention → Verification**

指标帮助我们发现问题，trajectory 帮助我们理解问题，归因帮助我们选择解决方案，而新的 rollout 则帮助我们验证这些解决方案是否真正有效。

---

## 7 Discussion：Limitations 与 Agent 协作

当然，人工阅读 trajectory 也有明显的局限。

首先，人工分析具有一定的主观性。不同的人阅读同一条 trajectory，可能会关注不同的细节，也可能得出不同的判断。

其次，人工抽样很难覆盖所有长尾问题。即使检查了大量轨迹，也不能保证发现所有异常行为。因此，自动化 metric monitoring 仍然非常重要，它能够帮助我们持续关注整体训练状态，并在出现异常时触发进一步检查。

最近我也在思考，能不能让 agent 参与 trajectory analysis。（可能这也是一种 RSI 吧）

一种比较直接的方式，是由人给 agent 提供明确的诊断任务，同时附上相应的 trajectory 文件。例如，可以要求 agent 重点检查：

* 是否存在重复的 tool calls；
* Edit 操作是否真正带来了进展；
* 思考过程是否存在明显的重复和空转；
* 是否存在潜在的 reward hacking；
* 不同 checkpoint 之间，模型的行为模式发生了什么变化。

在这种情况下，agent 可以帮助我们快速浏览大量轨迹，定位可疑的部分，并提供相应的证据。

不过，这种方式也有一个潜在问题：如果 prompt 中已经包含了明确的先验假设，agent 可能只会寻找我们预期看到的问题，而忽略其他没有被提前指定的异常。

因此，除了 hypothesis-driven audit，我认为也有必要保留 open-ended audit，让 agent 在没有预设具体 bad pattern 的情况下，主动比较不同 trajectory，寻找值得进一步检查的行为变化。

在这个过程中，我认为人的作用并没有消失。相反，领域经验仍然非常重要。

一个有经验的 RL researcher 通常能够根据训练现象快速提出一些值得验证的假设：例如，loop 是否与 reward 设计有关，timeout 是否来自无效探索，测试通过但实现错误是否意味着 verifier 存在漏洞。

这些经验可以帮助 agent 更有针对性地分析轨迹。但最终的归因仍然需要回到具体证据，而不是直接接受 agent 给出的解释。

我更倾向于把这种协作理解为：人负责提出问题、判断证据和决定下一步行动，agent 则帮助扩大检查范围、整理信息和发现潜在异常。

回过头来看，post-training 的挑战不仅在于如何运行 RL，也在于如何理解模型在训练过程中究竟发生了什么。

Reward 曲线告诉我们模型的表现，而 trajectory 让我们能够进一步观察模型的行为。无论是发现重复探索、定位 reward hacking，还是理解训练过程中的性能退化，这些细节都可能影响最终的训练效果。

而当模型和 agent 开始参与 trajectory analysis 本身时，我们也许能够进一步改变传统的训练诊断方式：从人工逐条阅读，逐渐走向人和 agent 协作的自动化分析流程。

**会看数据的下一步，是会指挥 agent 看数据。**

这也是我在 on-policy distillation（TCoD）等研究中一直关注的一个问题：数据质量不仅取决于数据本身，也取决于我们如何理解、分析和利用训练过程中产生的数据。
