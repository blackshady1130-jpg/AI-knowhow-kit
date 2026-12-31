# DeepSeek对Harness大动刀：模型分工、上下文重试、子Agent重构！

[原文链接](https://mp.weixin.qq.com/s/cDXjg8vQibjjAj0BU6yaLw)

**导读** 一个 Agent 的上下文窗口快满时，Harness 可以调用模型生成摘要。但如果历史记录已经长到摘要请求本身都无法放入上下文窗口，压缩也会失败。12月23日，DeepSeek 发布 Harness v0.4.0-alpha.1。除了处理这类异常，还重新调整了辅助模型配置、子 Agent 接口、会话分支和工具注册机制。

**主要内容包括以下几个部分：**

1\. 标题生成和自动审查，开始分开选模型

2\. 上下文装不下，连压缩也可能失败

3\. 重构Agent执行链，重新处理子任务与会话状态

4\. MCP继续扩容，内部工具却在做减法

5\. Harness架构升级，也带来了新的迁移成本

---

这些变化涉及 Agent 运行过程中大量发生在模型推理之外的工作。DeepSeek 正在重新划分这些工作的执行职责。

**01**

**标题生成和自动审查，开始分开选模型**

用户给 Agent 提交一个任务，看到的是模型分析问题、调用工具、返回结果。在这些操作之外，系统还需要完成会话标题生成、内容翻译、时间线整理和自动审查等 **辅助任务** 。

这些任务对模型能力的要求存在明显差异。生成一个简短的会话标题，与判断一项待审查操作是否符合要求，在 **推理能力、响应速度和成本** 方面，需要考虑不同的因素。

DeepSeek Harness 0.4 新增了 **辅助模型配置** ，允许开发者针对标题、翻译、时间线和自动审查四类功能分别选择模型。以自动审查为例，开发者需要考虑模型的分析和判断能力；而对于标题生成，则可以更多地考虑响应速度与调用成本。将两类任务的模型配置分开之后，开发者可以根据任务需求进行 **独立调整** 。

这也为企业 Agent 的成本优化提供了新的空间。过去，企业在核算 Agent 运行成本时，往往首先关注主模型的推理费用。但随着任务持续时间变长、辅助功能增加，外围的模型调用同样会产生开销。按任务配置模型，让开发者有机会针对不同职责分别考虑质量、成本和延迟。

当前版本提供的是独立配置能力， **尚不能将其理解为自动模型路由** ，DeepSeek 也没有公布相关的成本和性能测试结果。不过，模型配置的粒度已经发生变化。除了负责主任务的模型，Harness 还需要管理具有不同职责的辅助模型调用。

**02**

**上下文装不下，连压缩也可能失败**

长任务 Agent 有一个很实际的麻烦：用户的问题还没解决，上下文窗口已经快满了。每一次模型推理、工具调用和结果返回，都会使会话历史继续增长。通常，Harness 会通过压缩历史内容腾出空间，让 Agent 继续执行任务。但压缩本身也需要调用模型，同样受到上下文窗口和输出长度的限制。

DeepSeek Harness 0.4 调整了上下文压缩策略， **替换全部已应答历史，同时引用近期对话** 。压缩需要控制历史信息占用的空间，也要兼顾近期任务的连续性。特别是在多步工具任务中，Agent 仍然需要理解已经完成了哪些操作，以及手头还有哪些工作没有结束。

当压缩过程出现异常时，新版本提供了 **两条处理路径** ：

·  **摘要请求超限：** 缩减请求内容并重试。

·  **生成输出超限：** 尝试调低输出限制并重试。

前者处理输入容量问题，后者处理输出长度问题。过去，上下文工程的讨论往往集中在如何筛选信息、生成摘要和保留关键事实。但对于一个正在执行长任务的 Agent，压缩机制能否在失败后继续工作，同样关系到整个任务的可靠性。

DeepSeek 此次调整将 **上下文压缩、容量控制和失败重试** 纳入同一执行过程。至于压缩后的信息保留质量、重试产生的额外成本，以及不同任务长度下的最优压缩策略，仍然需要进一步评测。

**03**

**重构Agent执行链，重新处理子任务与会话状态**

DeepSeek Harness 采用  **Everything is a Plugin**  的设计理念，底层基于 Cordis 构建。 **模型适配器、工具注册表、会话日志，甚至 Agent Loop 本身** ，都以插件形式组织。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/x9zuJeYhAAzqfeNysOHvF0MyXzTsGGVmyicibf2h8kgyxdibJqyLIb8AmptvhYBhn8DQPW5P6dIfxSSd5MA0iboyfiafDdvCZic3yriaI5aWgM58NM/640?wx_fmt=png&from=appmsg#imgIndex=1)

图1｜DSH 在 Agent 技术栈中的分层定位：Model 层可替换，Harness 层各插件彼此同级，全部挂载于 Cordis 内核之上

这使不同组件能够通过插件进行配置和替换，也让模块之间的接口设计变得尤为重要。一个底层接口发生变化，就可能影响依赖它的多个插件。此次 0.4 版本首先重构了 Agent 的启动接口，将其调整至  **AgentFactory.start** 。在 DeepSeek Harness 的架构中，Agent Registry 负责管理 Agent，Agent Loop 负责驱动具体的执行过程。统一启动接口，为会话创建、分支和恢复等场景提供了明确的执行入口。

另一项调整来自 Session Fork。新版本统一了分支会话的创建流程，并修复了一个与异常状态有关的问题：从发生过崩溃的 Session 创建分支时，原有机制可能将 **崩溃轮次带入新的分支** 。

对于长任务 Agent，这是一个具体的工程问题。任务执行到中途发生异常，开发者可能需要基于已有状态启动新的执行路径。如果崩溃轮次也被带入新分支，异常状态就可能继续影响后续执行。

子 Agent 的调用接口也发生了变化。此次重构移除了 agentCarrier 和 parentAgentOptionsForDelegation 两项导出，同时 **取消了子 Agent 的结构化输出协议** ，调用方改为读取子 Agent 的最终回复。已经依赖旧协议的插件，需要调整现有的调用方式。

Agent Loop 的事件机制同样经过修改，模型请求结束事件由  **agent/request-error 调整为 agent/request-finish** 。在 DeepSeek Harness 的架构中，Session Events 用于记录需要持久化的会话事实，Agent Events 则提供观察和干预运行过程的扩展点。监听模型请求过程的插件，也需要适配新的事件接口。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/x9zuJeYhAAz5rjHf9lm6zKJFCbPFjPGZWmdQsNbSrzeDaQRTsibeibcRdOicx9Bx03WeM1fQPNqEIMhPpiaIibqPrKzialpiaK2ndVA0ELURuAryDk/640?wx_fmt=png&from=appmsg#imgIndex=2)

图2｜DeepSeek Harness 开源仓库中的 agent-loop 文档：同步更新了 agent/request-finish 的事件说明、流程图、升级指南和设计记录

从 Agent 启动、子任务委派到会话分支，这些调整涉及整个 Agent 的执行生命周期。当多个子 Agent 参与复杂任务时，运行状态如何管理、不同执行路径如何组织、子任务结果如何返回，都会影响系统的实际运行。

![图片](https://mmbiz.qpic.cn/mmbiz_png/x9zuJeYhAAxb1A6IaQZOQQokxPrlrkUzWS8ib1WpB2wEEYNfYasqX9gC6o4YxqK3iaM0viby9g4L20XEjQu0lAXYMicRtpZGqKC4LIeV3sDjse0/640?wx_fmt=png&from=appmsg#imgIndex=3)

图3｜DeepSeek Harness 的运行轨迹界面：按 Turn/Step 记录模型请求、工具调用与结果

**04**

**MCP继续扩容，内部工具却在做减法**

企业通常已经积累了一批业务 API、MCP Server、自定义工具和内部插件。如果每切换一次 Agent 框架，都要重新配置和接入这些能力，迁移成本就会不断增加。

DeepSeek Harness 0.4 改进了 MCP 服务器导入能力，新增支持从  **Kimi Code、ZCode 和 Antigravity**  导入相关配置。工作区也开始支持配置多个本地目录，连接器与自定义 MCP 服务器则集中在插件管理界面的侧栏展示。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/x9zuJeYhAAxeGADzbJy1DpiaZ4uHWCic2RlmS5p2xMR9uLpSAjl47EZMNS2flFIeRYia5wNgGOHR6WBhOM47ZC9PHTQh875viaSic2tdw0P6Z1OQ/640?wx_fmt=png&from=appmsg#imgIndex=4)

图4｜DeepSeek Harness 插件管理界面：Agent 循环、Subagent 等均以插件形式提供

外部工具的配置兼容范围在扩大，内部的工具机制也在调整。此次更新 **移除了 workflow 和 Ralph 工具** ，相关自定义配置及插件需要按照升级指南迁移。

自定义预设与插件改为直接声明原生工具或 PTC 工具注册表，原有的 @deepseek-ai/dsh-agent-tool-presentation 被移除。PTC 的 tools:sdk 提示词结构也经过调整，按工具分别列出说明、入参和 tools. 函数签名。几项变化涉及工具如何注册、如何向模型描述，以及如何参与执行过程。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/x9zuJeYhAAyEEqNoIv83DS8bFpibANafvh5ZfnCg1ibUHzbjwybsunJ4TkEicKeQbuECyFYsf0RszV2R20yMXs908wbbiaPicMVt4Tsib5XO8T60g/640?wx_fmt=png&from=appmsg#imgIndex=5)

图5｜工具调用执行管线：从 tool-call-block 到 pre-execute、审批、execute 与结果回注

还有一项与企业 Agent 部署密切相关的变化：当  **run\_code 获得沙箱提权后，程序内部的工具调用可以沿用该权限** 。一个程序内部可能包含多次工具调用。如何传递已获得的授权，既关系到任务执行的连续性，也涉及实际授权范围。此次版本明确了特定场景中的权限继承规则，企业仍需结合自身的安全政策评估程序内部工具调用的权限边界。

随着工具和插件不断增加，Harness 需要处理的问题也在增多。除了接入更多外部能力，还要管理工具定义、执行接口和权限关系。这些工作决定了外部工具能否真正参与 Agent 的任务执行。

**05**

**Harness架构升级，也带来了新的迁移成本**

DeepSeek Harness 0.4 的几项核心变化，涉及模型配置、上下文管理、任务执行和工具接入等不同模块。辅助模型可以独立配置，上下文压缩能够针对特定超限情况重试，Agent 和子 Agent 接口经过重构，会话分支、工具注册及权限继承机制也在调整。

对于企业 Agent，这些运行时机制具有直接的工程价值。当一个 Agent 需要跨多个业务系统访问数据、调用工具并持续执行任务时，模型两次推理之间发生的事情，同样会影响任务的最终结果。

不过，更细致的架构划分也会带来新的 **迁移成本** 。此次更新涉及 Agent 启动方式、Session Fork、子 Agent 输出协议、事件监听和工具注册接口，依赖旧接口的插件需要进行相应适配。目前， **v0.4.0-alpha.1 仍是预发布版本** 。DeepSeek Harness 也处于快速迭代的开发者预览阶段，官方明确表示，后续仍会出现破坏兼容性的变更。

对于企业技术团队，评估一套 Harness 架构，需要同时考虑它能为 Agent 提供哪些运行能力，以及维持这些能力需要付出多少开发和维护成本。

#DeepSeek #Agent #AgentHarness #ContextEngineering #AI架构

毕竟，Harness 自身的稳定性，也是 Agent 可靠性的一部分。

参考来源

1\. DeepSeek Harness v0.4.0-alpha.1 官方发布说明

2\. DeepSeek Harness 官方开源仓库

3\. DeepSeek Harness 官方架构文档
