# Anthropic 和 OpenAI 是怎么做 Robotics 的？

[原文链接](https://mp.weixin.qq.com/s/K7bBLTtdsvVmSkBCYAHfjw)

LLM is eating everything。新一代通用模型已经在 robotics、bio 等过去高度依赖专用模型的领域展现出很强的任务输出能力，Anthropic、OpenAI 等基模厂商也都明确围绕 physical intelligence 持续投入。最先受冲击的就是机器人领域，机器人社区也已经开始有[“LLM 降临派”](http://mp.weixin.qq.com/s?__biz=Mzg2OTY0MDk0NQ==&mid=2247527617&idx=1&sn=13b961d8f93ddd088948024b01409e27&chksm=cf7df744860ba0bd8e3fe2281e439fabaf0f350cb2da33faac273cb81e430f69a570db24d88c&scene=21&sessionid=1796233262&subscene=91&clicktime=1796233265&enterid=1796233265#wechat_redirect)的情绪弥散。

头部 frontier AI labs 在做什么，始终是理解下一阶段模型能力演进的重要参考系，对于创业公司而言，当算力、技术和人才积累最强的团队进入自己的领域时，理解 Top Labs 的真实思路，也更有机会找到适合的切入点和生存空间。

目前 Anthropic 和 OpenAI 都还没有公开完整的 robotics roadmap，但和技术和产品路线图发布相比，人才往往是更早、更真实的信号。沿着这个思路，我们基于已公开的团队人员流动与岗位信息，盘点了 Anthropic 和 OpenAI 在 robotics 领域的人才配置，并尝试在此基础上理解他们的技术路线与数据策略。以下是我们的主要发现：

•虽然 OpenAI 很早就开始探索 AI Robotics，但在 LLM 层面上投入机器人的时间点要比 Anthropic 更晚：发现 Astra 能完成部分机器人任务后，OpenAI 才把 robotics 并入了 LLM 主研究团队，而 Anthropic 早已把有具身经验的人放进 Claude 的 pre-training；

•OpenAI 做机器人很像 Tesla Optimus：长期想做 personal robot，眼下看好的是让机器人帮忙建数据中心，而 Anthropic 更想让 Claude 先学会如何已有设备；

•两家都重视仿真，但用法不同：OpenAI 关心仿真里练的动作能不能用到真机上，Anthropic 把仿真当成重要的模型测试环境，和做 bio 的思路类似，让模型在物理世界开放任务里像 coding 一样 close the loop；

•因为终局目标差异，Top2 Labs 在硬件与数据路线分化也很明显：OpenAI 自研硬件已经覆盖到灵巧手、电机与执行器，并在真机、合成数据、人类视频等各个数据领域都有投入；而 Anthropic 更看重仿真与 computer use 能力向机器人的泛化，暂时没有在本体制造和真机数采上做大量人员投入。

•对机器人创业公司的机会，可以问两个问题：1）机器人创业公司还能卖什么；2）换一家客户，有多少工作要重做。

备注：文章内采用的人员和岗位数据来自两家官网招聘页、LinkedIn、个人主页、X 和公开报道，统计截至 2026 年 11 月 27 日，公开信息渠道的人才流动和真实业务进展存在滞后的可能。

/

01\.

## Top2 分别在 bet 什么？

从大方向看，直接用 LLM 操作 robotic 是 OpenAI 和 Anthropic 共同的 bet，但如果从把视角放到具体目标上，OpenAI 和 Anthropic 两家还是略有不同，这一区别也在很大程度上影响了他们对于人才团队、数据、技术的策略重心。

## OpenAI

OpenAI 对 Robotics 的长期目标和 Tesla Optimus 很像：做 personal robot，但中短期落地先考虑工业场景。OpenAI 自己就是自己的客户：面对自家正在大规模建设数据中心，Sam Altman 多次说机器人会先用来协助技术工人建设基础设施。目前 OpenAI 也已经在为自研人形机器人做硬件准备，目标是 2027 年首次公开演示。

9 月，Sam Altman 表示要让机器人 “build data centers or even build more robots”。长期来看，“I think everyone should have a personal robot.”

在今年 7 月的 ICML 现场，OpenAI 首席研究官 Mark Chen 也提到，机器人最值得期待的 use case 之一，就是加速数据中心建设、扩张 AI 基础设施。

OpenAI 在招聘安全负责人的岗位要求也显示，OpenAI 的机器人会先按工业机器人的标准做安全认证，我们确实也能看到目前 OpenAI 也已经围绕硬件 compliance 组建对应的中后台团队：

•Andrew Girgis 去年 12 月从 Meta 加入，担任 OpenAI 消费硬件与机器人财务负责人，他在 Meta 是机器人与硬件财务高级总监。

•Natasha C. 今年 10 月从 Apple 加入 OpenAI 法务部门，LinkedIn 头衔是 Robotics Legal，她在 Apple 负责硬件产品法务。

•Taylor Knaack 负责机器人硬件招聘；Daniel Longoria 此前为 Applied Research and Engineering 团队招人，转做机器人招聘后，曾招募设计人形机器人计算板的电气工程师。

## Anthropic

Anthropic 在 11 月递交的招股书中，把 robotic、先进制造和物流列为 Claude 的潜在市场。它推出了 Model Hardware Standard，让 Claude 能调用实验设备，也招客户工程师帮实验室接入仪器、帮硬件公司用上 Claude。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh3wen4t6YrAezRaaGCKAAdYialAIeYWCibx9fGKQWDLXjSYCI477WOUhEdQNWSrv35GVWaicKSv1MdTpF4uP3McyjHl78O04CyW3M/640?wx_fmt=png&from=appmsg#imgIndex=1)

进一步拆解来看，目前机器人和 Anthropic 有两种关系：

1.机器人是检验 Claude 能力的场景：比如 *Claude Plays Robotics* 这篇 blog 比较了 Claude 在机械臂等设备上的不同控制方式；Fable 5.2 发布时，Anthropic 把仿真双臂机器人的控制表现列入主模型评测。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh1uQOCEVjVpb55coYu0Ria8ctvwRNRJPKu03icPFam1EjiarRJ6Tp6zXxF8JbIoqliaTzoRMouRxrfyTOcLibD3uSpxkhB02PAAZuFc/640?wx_fmt=png&from=appmsg#imgIndex=2)

2.机器人是 Claude 通过接口调用的设备，从目前可以看到的公开信息来看，实验室设备和高端制造是 Anthropic 重点探索的场景：

•Anthropic 靠 Model Hardware Standard 让 Claude 通过统一接口操作显微镜、机械臂和移液工作站等实验室设备。与此同时，团队也在伦敦招聘工程师（这或许也和伦敦 AI4S 的人才储备有关，尤其是 Google DeepMind），帮助实验室把显微镜、移液工作站或机械臂接入实验流程。

•此外，Anthropic 也在招面向 physical AI 初创公司的客户工程师，服务做机器人、半导体、航空航天和制造的公司。

02\.

## Robotic 研究员们都在做什么？

OpenAI 要把模型和机器人放在一起设计，Anthropic 想让 Claude 用好客户已有的设备，Robotic 已经是两家 labs 的下一个 bet 了。那么，两家分别找了什么人来怎么做这件事？

## 人才从哪里来

从今年新加入的人看，两家的人才来源相似，都是包括 Tesla、Meta，以及 Stanford 等高校。

•今年加入 OpenAI 机器人团队的人里，能查到上一家机构的，来自 Tesla 的最多，OpenAI 还从 Foundation、Figure 这样做人形机器人的公司招人，也有研究员从斯坦福加入。

•加入 Anthropic 的研究员中，有人从 OpenAI 转来，也有人来自丰田研究院和 RAI Institute。还有一批人是 accuire-hire 人才，比如 Vercept 和 Runhouse。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh0ib7KaVrMGvJN1BkYOicdfCibJMzVofV3w10eo131jpQcyNJJLeSleOl5oUn48sCmv2RI3BlOf3GJgf8y71VWs803bnBP76AZ6I0/640?wx_fmt=png&from=appmsg#imgIndex=3)

## 这些人加入后在做什么？

从时间线上，OpenAI 建立 robotic 团队的时间并要比 Anthropic 早很多，但在 LLM 层面上投入机器人的时间点要比 Anthropic 更晚：回看 OpenAI 从解散团队、重启项目到这次合并的过程，我们觉得，这倒也并不单单是 OpenAI 的战略摇摆，更像是 OpenAI 在不同阶段对训练数据、算力和团队 attention 的权衡。

当下，OpenAI 的机器人团队在硬件和模型两头都在补人，与此同时，原来带队的人也在陆续离开，而在 Anthropic，能查到具体研究方向的几位具身研究员，加入后大多在做 Claude 的模型研究。我们从团队成员的研究重心、职业履历来看，也能感受到这两家 labs 在战略目标和决心差异。

### OpenAI

今年 11 月中旬，OpenAI 宣布 robotics 团队并入到基模团队，这次组织变动最大的 trigger 就是 GPT-Astra 以及更新的模型在机器人任务上表现出了更好的泛化能力。但这并不意味着 robotics 项目被裁撤，OpenAI 的 robotic 项目、路线图和目标都还在，只是原先分开的两个团队比之前更紧密得合作。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh0qrnUib5Xy5icoSMHbRBJ7BhwO0iciaVBMq0jwejqLC7iaeON7eDGiaTkSK90pLg18M0Qx1hSlTcSs08xo2T4CMwBo35FPeuiabQ9wOk/640?wx_fmt=png&from=appmsg#imgIndex=4)

机器人研究员 Scott Cory 当天在 X 上的发文

Michelle Fradin 也专门提到，机器人研究并入 main research team，是为了一起提高下一代核心模型的机器人能力。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh219PsOvXvu6F9X0ZmHKvSm4kraTnaBJGJicsic357XEuVI2Ra25thmg4bjCzibxABoO8Tia4lk6JZmmfTKEHoicBuPKtPnhbPMZMbM/640?wx_fmt=png&from=appmsg#imgIndex=5)

OpenAI 表示，研究员原先想从 Sora 这类视频模型入手，后来发现 GPT-6 Astra 已经能直接完成部分机器人任务，所以 OpenAI 把 robotic 研究员转入 Mark Chen 负责的主研究团队，也就是说，以前单设 robotic team 研究怎样让机器人干活，现在这批人和基模的人一起工作。

而 OpenAI 上一次撤掉机器人团队是在 2020 年。当时团队的机械手已经能单手还原魔方，负责人 Wojciech Zaremba 后来提到，结束项目有几个原因，其中一个是机器人训练数据太少，教会机械手转魔方之后，换一项任务，又得去找新的训练数据。

2021 年 6 月，Wojciech Zaremba 谈到训练数据时说，“There is actually plenty of domains that are very, very rich with data. And ultimately that was holding us back in case of robotics.”

2024 年重启机器人项目时，OpenAI 先和 Figure 合作，由 Figure 造人形机器人，两家公司一起开发模型。同年 8 月，Rami Al-Rfou 从 Waymo 加入 OpenAI，组建了机器人机器学习小组。他在简历里写，这个小组后来有 8 人，负责制定采数据和评测模型的办法，也在合作公司的机器人上测试模型。

2025 年 2 月，Figure 创始人 Brett Adcock 宣布结束和 OpenAI 的合作。到今年 5 月，Sam Altman 公开招人时，已经提出要把模型和机器放在一起设计，而且在此之前的一年时间里，Aditya Ramesh 带的 world simulation program 逐步变成了 OpenAI robotic。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh3lZnRIDr3PS9fzozxG4kibZ1iaR6o8Ne0vQEeDJvfGabdZwGMj0sJpgcUnw9GxhpjuvpyMY15MXdQer7WLOVHA4MlF9pQL0cFEw/640?wx_fmt=png&from=appmsg#imgIndex=6)

截至 11 月 27 日，我们能看到的 38 名 OpenAI 机器人团队在职成员中，可以明确至少有 9 人做研究，6 人做硬件。但只看今年新加入团队或转为全职的 26 人的话，做硬件的有 5 人，做研究的有 3 人。即使是 11 月 OpenAI 组织调整后，也仍在为造机器、做控制和采集数据补人，目前官网在招的 17 个机器人岗位大多集中在硬件和工程方向。

值得关注的是，OpenAI 补人的同时，原来带队的人也在陆续离开。从公开信息中，至少 8 名参加过 robotic 相关工作的人离开 OpenAI，其中包括 3 位团队负责人：

1.组建机器人 ML 团队的 Rami Al-Rfou 在 1 月离开，后来回到 Google 担任 Principal Scientist。

2.硬件和运营负责人 Caitlin Kalinowski 在 3 月辞职，*The Information* 8 月根据她当时的 LinkedIn 报道她加入了 Anthropic，但目前她在 LinkedIn 上列出的现职是创业公司顾问。

3.Morgan Teachworth 在 1 月接手 robotic 运营和供应链，8 月离开，离职时说打算先陪家人。

另外还有 4 人原来在硬件和产品岗位：早期硬件工程师 Ethan Stark 在 6 月离开，做产品和硬件的 Ashley Kemper 在 9 月离开，做电路和传感器的 Kevin Kemper 在 10 月离开，Dylan Moore 原来在研究人机交互和产品需求，5 月转为全职，9 月离开 OpenAI。他在离职帖中说，自己的岗位被取消了。

除上述 7 名成员之外，OpenAI 研究员王若宸也已离职回国，他曾参与机器人 Omni 模型的联合训练，将加入任少卿创立的具身智能公司，担任核心技术负责人之一。

### Anthropic

*The Information* 在今年 7 月报道，原本在 Anthropic 负责 Alignment 的 Jan Leike 已经在牵头 Anthropic 的机器人项目，Leike 在个人主页上也明确提到，他已不再领导 alignment 研究，正在做一个新项目。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh1YTiag49wiaLibJCAibiaibEwDyjQnJ5UYv8w2UMa3QS4OwN929Kvsq5uEJggzuvrTc5DxAZrzI5TR0PibXOXV4S9kI6VxBrLnicPwTgI/640?wx_fmt=png&from=appmsg#imgIndex=7)

事实上，Anthropic 早已经把有机器人经验的人都用在了 Claude 的研究训练上，比如 pre-training 和 computer use。

今年至少有 9 位从外部直接加入、有机器人或具身研究经历的研究员，公开工作内容的 4 人都和模型 pre-training 有关：

•Carlos Florensa：早年在 Covariant 做仓储机器人，今年 7 月从 OpenAI 转到 Anthropic，做视觉预训练。

•Sedrick Keh：在丰田研究院研究过怎样用一个模型教机器人做多种任务，4 月加入了 Claude 的预训练团队。

•Alexander Sax 在 Meta 做过 SAM 3D Objects，研究怎样从一张照片还原物体的立体形状。他加入 Anthropic 后也做预训练。

•Andrej Karpathy 的工作略有不同。他在入职时说，要组一支团队，用 Claude 加快预训练研究。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh01N7YcibveJTxDXxV3wWwyp2WF96brw2379jd6xbjkqiaGoLKicyRCf08HL3UUM9XzIBPebjbUYlVU7GnpwKu8eUZjEACpicDFPXY/640?wx_fmt=png&from=appmsg#imgIndex=8)

除了这 9 位直接加入的研究员，Anthropic 还通过收购 Vercept 引进了有机器人研究经验的人。Vercept 的三位联合创始人 Kiana Ehsani、Luca Weihs 和 Ross Girshick 曾一起研究怎样让机器人根据摄像头画面在室内找东西。后来，他们做了电脑助手 Vy，让模型看着屏幕操作软件。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh2qpgh4Jvzn4JMB3lELqFaShxDaKJT7HicaiaWLiaR7qRR3o7LehWEUPsSIJB6VmQB5uRTEGfm7SrKmHibVQZADjvczbSiahEewL9Iw/640?wx_fmt=png&from=appmsg#imgIndex=9)

这次收购是在今年 2 月发生的，外部普遍的观点是，这次 acquire-hire 的目的是把团队做 Vy 的经验用到 Claude 的 computer use 上。而值得关注的另外一个细节是，Dario Amodei 在 2 月的访谈里就提过一个想法：模型在屏幕上学会的操作（也就是 computer use 能力），也许能用到机器人上。

Dario Amodei 表示，要让模型学会操纵机器人，一种可能的办法是 “just train them to control computer screens, and they learn to generalize”。

虽然现在 computer use 和 robotic 能力之间到底是什么关系还没有证实，但我们认为，computer use 和机器人操作有相似的地方，是一个值得重视的路线，比如，这两类任务都要求模型根据实际结果来调整下一步动作，因此 robotic 现在可能类似 computer use 发展的早期阶段，速度慢，效果也不好，但未来随着模型和 data 的 scaling，效果可能会变好。

目前 Anthropic 很少公开以机器人团队的名义招人，有具身研究经历的员工至少有 25 人，但据说机器人方向近期也在认真招人。此外，公司也考虑过收购：*The Information* 在 7 月报道称，Anthropic 在春天和 Physical Intelligence 有过初步收购谈判，但双方没有继续推进。

03\.

## 技术路线对比

## 都重视仿真，但并不相同

从技术路线上，仿真也都是二者重要的技术路线选择，比如两家公司都有做过机器人仿真的研究员，但从公开项目看，两家想用仿真解决的问题并不完全相同：

•OpenAI 关心仿真里练的动作能不能用到真机上；

•Anthropic 则把仿真当成重要的模型测试环境。

### OpenAI

OpenAI 出名的机械手魔方实验就是团队一次从仿真到真机的代表性实验：2019 年，OpenAI 让机械手按现成的解法，在模拟器里练习翻转整个魔方、转动指定的一面。研究员把练好的控制程序用到真机上，让机械手单手还原了魔方。

2025 年 6 月，Caitlin Kalinowski 还在 OpenAI 负责机器人和消费硬件时，在访谈里谈到一个行业变化：教机器人做同一个动作，可以把更多练习放在模拟器里，真机就不用试那么多次。她还说，让模拟条件不断变化，比原先想的更有用。11 月重组前的 robotic team 也是从 world simulation 项目发展而来。

在访谈里，Caitlin Kalinowski 和 Maryanna Saenko 聊到教机器人做一个动作还需要多少真机练习。Kalinowski 说，“So there’s more and more and more sim and less and less and less real required.”

仿真也能用来检查单个零件。11 月，OpenAI 介绍公司在机器人和算力基础设施上的硬件工作，工程师 Grace Lam 说，用 Codex 搭建仿真、做有限元分析，省了不少手工操作。

OpenAI 在仿真上的投入也可以从招聘要求上看出来：

•研究员要能让机器人在模拟器里反复试错，练会动作。

•硬件工程师要能用模拟器比较设计，比如换一种夹爪后，同样的东西还抓不抓得住，再决定按哪种设计做样机。

截至 11 月 27 日，虽然 OpenAI 物理仿真工程师的岗位已经下线，但仍在招的机器人控制系统软件工程师，还是要求要和机器学习工程师一起把强化学习模型用到机器人上，在模拟器和真机之间来回调试。

目前 OpenAI 已经有不少有仿真背景的员工，以下是代表性的几位：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh0F4H8p18ZxkjkR4Sr3VicVmjPl8XpcZZuMsWmK7WVatZQrFahhoZJ9YB4BpjMtJO6iaJVA1iaibSmQfxibfpzr1VFibeObHRhTHsAibQ/640?wx_fmt=png&from=appmsg#imgIndex=10)

### Anthropic

Anthropic 则是把仿真当成重要的模型测试环境。这和 Anthropic 在 Bio 领域研究的思路也有些相似。在我们看来，这背后是 Anthropic 接下来的一个重要 bet：让模型在物理世界的开放任务里也能像 coding 类任务一样 close the loop。仿真提供了一个起点。

先看团队，Anthropic 有好几位研究员做过机器人仿真，比如曾在 Google 参与开发 Brax 的 Daniel Freeman，后来直接参与了 Claude 的机器人评测。以下是 Anthropic 比较有代表性的、有仿真背景的员工：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/QUs3kaltEh2XBeesBoZKRtdib3XMAEDloL73E1sNohj0Flt5upvtR4NcwjT2qYAU4iayQ1VkMlptuTibfTd4NUra9lc62PwTTxUEpryzf46NbY/640?wx_fmt=png&from=appmsg#imgIndex=11)

11 月发布 Fable 5.2 时，Anthropic 展示了 Claude 操纵机械臂拧开瓶盖。为了比较两代模型的操控能力，团队还让它们通过同一套接口，在 RoboDojo Sim 里完成相同的双臂操作任务。

在 RoboDojo Sim 上，两代模型通过同一套接口，操纵一对仿真机械臂，完成相同的一组任务。Fable 5.1 和 5.2 的平均任务得分分别为 27.6% 和 64.9%。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh2pTz8dJpUOYJuiciaZ3KG3YLJ5ibB3lkhqsicFj9UNOfLl0wOzLw9qwrZGiadrEOSDdoeUmGuPtRSYiajKlhnnOqOfv8iaIm6u6sYKKQ/640?wx_fmt=png&from=appmsg#imgIndex=12)

Fei Xia 曾参与 Gemini Robotics-ER 的研发。转发 Fable 5.2 的机器人演示时，他把这次结果看作通用模型胜过专用模型的一个例子

在此之前，*Claude Plays Robotics* 作者 Freeman 和 Shmuel Berman 等人在 MuJoCo 里模拟了一只宇树 Go2，除了让 Claude 写程序控制关节，还试了两种办法：

•让 Opus 4.6 直接给关节发指令：它能让已经站着的机器狗短暂保持平衡，却没能让趴着的机器狗站起来。

•让 Claude 教另一个模型控制机器狗：Claude 负责写奖励规则，小模型在模拟器里练习怎样控制四条腿，让趴着的机器狗站起来。

再往前一步，如果换一台机器人、换一个环境，模型还能不能用上已经学会的本领？Dario Amodei 在 2 月接受 Dwarkesh Patel 采访时提到，如果模型有一天学会操纵机器人，一个可能的原因是“we trained the model on a bunch of environments and then generalized”。即模型如果在许多不同的环境里接受过训练，也许就能把学到的能力迁移到操纵机器人这件事上。

## 对硬件和数采的态度差异

从硬件视角，两家公司都招硬件工程师，但对于岗位职能的定义和要交付的东西却相差很远：

•OpenAI 在造人形机器人，或许想把模型和硬件一起改，硬件招聘已经到了电机和执行器这一层，硬件新人也多有人形机器人项目经验；

•Anthropic 的硬件岗更多围绕算力基础设施，没有明确负责设计或制造机器人本体的岗位。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh0ib32Qop45VicRFbPeKUYh6G921QYLfWv26QWvu9ZH9UXWECeUWE2EBxBRmkh7OJG5fGicrCgCCRCpVh5WEHKEcsFYJTB4JqoPyM/640?wx_fmt=png&from=appmsg#imgIndex=13)

在数采上，OpenAI 在各类数据上都有投入，不仅自己采集，还有大量外购；Anthropic 大部分工作都集中在前文所说的仿真领域，官网上也没有专门采集真机数据的岗位。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh3rnIEXRNibvbiaZqU840baIFiaBZyLOIPBsLbkBAzQkQpkyibJj02N1h7hDpJ1sjwpbDxc9xdAIM9tLiaLlepjn0CZSNKT4mjnEotg/640?wx_fmt=png&from=appmsg#imgIndex=14)

### OpenAI

在硬件上，OpenAI 或许想把模型和机器放在一起改。机械手没抓稳杯子，可能是模型选错了抓取位置，也可能是手指合不上、握力不够。要分清原因，得能回看模型当时发的指令，也得有人能拆开机械手检查，改完再拿同一只杯子试。

9 月，Sam Altman 公开表示“I think we’ll have a cool demo in 2027—a great demo.”11 月重组后，OpenAI 研究员 Scott Cory 也表示，OpenAI 有自己的硬件项目，也在做制造。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh2M8iaftAcVzpZqwjeBB5ygxFhFu4vkvBsInjsxrFmv6CdQAPjr8pZSc1QickrUv2mIicBSSIoAEmZicXIdl93hib9ROA1WbtzbGxCk/640?wx_fmt=png&from=appmsg#imgIndex=15)

目前两位做过 Tesla Optimus 灵巧手设计的工程师都加入了 OpenAI。

1.Michael Leddy 曾负责 Tesla Optimus 的五指灵巧手设计，2025 年 5 月加入 OpenAI，今年 6 月出任机器人硬件负责人。

2.Niharika Shukla 也参与过 Optimus 灵巧手的结构设计，现在在 OpenAI 做机器人机械设计。

另外两位工程师做执行器，也就是带动机器人关节的部件。

1.David Kurniawan 在 Meta Robotics Studio 做人形机器人的执行器，到了 OpenAI 继续做执行器设计。

2.Sina Allen 从 Foundation 加入 OpenAI，继续做执行器设计。

还有 Jeff Lai 在 Meta 带了十多年工程团队，今年 3 月宣布加入 OpenAI Robotics，他带来了让硬件设计更便于生产的经验。

目前我们至少找到 9 位今年从外部加入 OpenAI、入职时做机器人硬件、运营或工程项目管理的人。其中至少 5 人上一份工作就在做人形机器人：Tesla Optimus 和 Foundation 各 2 人，Meta Robotics Studio 1 人。

除了 Tesla、Meta，在消费硬件上，OpenAI 还和苹果在争同一批工程师和供应商。11 月 27 日，OpenAI 在反诉中称，苹果用雇佣条款限制工程师跳槽，也向双方共用的供应商施压，要求它们不要接 OpenAI 的硬件项目。但苹果否认了这些说法。

进一步，从硬件岗位要求看，OpenAI 或许在为电机的小批量试制做准备，电路板怎么验收也要由自己的工程师定，以及除了做设计和测试的工程师，OpenAI 还招动手装配的技师和跟进执行器项目进度的人。

截至 11 月 27 日，OpenAI 招聘系统归入 Robotics 部门的 17 个在招岗位中，有 5 个在职位名称里写明了电机或执行器。从 Foundation 转来的 Matt Balisky 在 9 月的入职帖里分享过团队的招聘清单，岗位具体要求包括：

1）电机样机岗要求工程师定下工艺，让技师能按同样的办法做出下一批。技师照图绕线、做绝缘，用了哪一版零件、哪里返过工，都要记下来。如果某台电机出力不对，工程师就能顺着记录查原因。

2）电路板要在实验室和代工厂按同一套办法验收。一块板没通过测试，工程师可以换上性能已知的参考板，查清是板子坏了，还是测试夹具或软件出了错。夹具交给工厂后，同一块板在两边要测出一致的结果，工程师还得教会现场操作员怎么测。

![图片](https://mmbiz.qpic.cn/mmbiz_png/QUs3kaltEh08eNNhQr4dWTEFq9Xpum6UlMtia43J1ge9PxW8g2tRgmLLDBPDcWW4mxH6SQdWa7ycicpHicYq1SfTEVlBvQ1fqA0oK3Fn9KIt30/640?wx_fmt=png&from=appmsg#imgIndex=16)

在数据上，真机数据是 OpenAI 投入最大的一类数据，目前主要靠外包操作员遥操作采集。

外包公司 Apex Systems 在给 OpenAI 招聘 Robotics Operator，工作是按平板上的指引操作机器人，分三个班次，早班和中班时薪 24 美元，夜班 27 美元。如果按每周 40 小时、全年 52 周折算，年收入约 5 万美元，约为官网工程师及工程经理年基本薪酬的 10% 至 25%。

在人员规模上，一名 Operations Lab Coordinator 在履历里表示，他跨多个机器人部门，合计负责有 200 多名操作员。我们也在 LinkedIn 找到 21 份与 OpenAI 有关、提到 Robotics Operator 或 teleoperation 的履历，其中有 4 人明确写了遥操作。在写明入职月份的 15 人中，有 11 人是今年 4 到 6 月加入的。

据 Business Insider 今年 1 月报道，OpenAI 旧金山采集实验室在去年 2 月启用，到报道时规模已是最初的 4 倍多，约有 100 名采集员。公司去年 12 月告诉员工，计划在加州 Richmond 开设第二个实验室。今年 3 月，OpenAI 在当地租下了约 20 万平方英尺的工业仓库，但租约没有写明用途。

采集现场的管理方式接近工厂产线，实验室三班倒，几十个工位全天采集，操作员用 3D 打印的 GELLO 控制器遥操作德国 Franka 的机械臂，按产出的有效训练数据时长（good hours）考核。

GELLO 是伯克利 2023 年开源的遥操作方案，论文作者之一 Xingyu Lin 在 2024 年 8 月加入了 OpenAI 机器人团队。

现场还配有专门的工程和运营岗位：

1.OpenAI 在招的 Robotics Software Engineer 负责扩建数据采集实验室，从硬件选型做到部署，还要为不同形态的机器人做控制接口，搭建策略评测工具和数据质检流程。

2.OpenAI 还招过数据采集运营项目经理，负责采集场地的日常运转，考核指标包括工位利用率、单次采集周期、吞吐量、停机时间、操作员效率和数据质量。

3.JV Hong 2025 年 7 月从 Applied Infrastructure 转入机器人团队，负责数据运营和基础设施；Morgan Teachworth 担任机器人运营负责人时，既管工厂和数据站点的建设，也管日常采集和机队扩张。

在采集任务上，如 OpenAI 的 leadership 所说，OpenAI 希望机器人先用于工业场景，但从已经公开的任务看，旧金山实验室采集的真机数据与这个目标似乎有些错位：据 Business Insider 今年 1 月报道，操作员在用机械臂做叠衣服、把面包放进烤面包机等家务，而在这篇报道前后，管理层都提过让机器人参与数据中心建设。在我们看来，这也有可能是团队是想先借多样化的家务任务，比如抓起会变形的布料、把物体对准狭窄的开口，来积累一些能反复用到的操作经验。

### Anthropic

和实验室、制造商合作时，Anthropic 想先让 Claude 用好客户已经有的机器。这或许也是 Anthropic 强调 MHS 的原因。

Arco Bast 在 HHMI 的 Janelia 研究园区做博士后，他做脑成像实验时，激光器、调焦装置和相机来自不同厂商，没法直接通信。所以 Bast 就写了一套程序，让这些仪器能互相传数据。后来，Anthropic 的 Alek Kemeny 和 Bast 一起，把 Claude 也接进了这套程序。

两人的合作后来发展成 Model Hardware Standard（MHS）：工程师先把仪器能做什么、该怎么调用写进驱动，Claude 就能给仪器发指令，读回测量结果。比如，在一次光路校准中，Claude 调一下光路，看摄像头里的光点往哪边移，再决定下一步怎么调。找到办法后，它把步骤写成脚本，下次校准只要运行一条命令。

从招聘上来看，Anthropic 招的应用工程师也要求既要帮科学家接好仪器，也要把现场发现的问题做成模型测试。

目前 Anthropic 官网上还没看到专门采集真机数据的岗位，也还没有明确负责设计或制造机器人本体的岗位。（职位名称里带 hardware、silicon 或 mechanical 的有 5 个，其中 4 个与算力和数据中心有关，另一个负责硬件采购合同）

04\.

## LLM 做机器人，创业公司还有哪些机会？

OpenAI 要自己分清，一个动作没做好，该改模型还是改机器，Anthropic 要自己判断，换一版 Claude，同样的任务能不能做得更好。因此前者招控制工程师在模拟器和真机之间调动作，后者在伦敦招应用工程师，把科学家操作仪器时遇到的问题带回来考 Claude。那么，随着 LLM 的入场，robotic 创业公司还能做什么？

我们可以从“机器人创业公司还能卖什么”和“换一家客户，有多少工作要重做”这两个角度，来思考这个问题。

## Robotic 创业公司还能卖什么？

我们可以做一个思想实验：如果一年后谁都能用同一个 API 做出今天效果最好的 robotic demo，robotic 创业公司还能卖什么？

•硬件：即使换了上层模型，只要任务对负载和精度的要求没变，合用的机械手就可以继续用，下一批硬件也能沿用原来的生产工艺。比如 Wuji 这类公司就可以把灵巧手单独做成产品，其他团队可以买来装机。

•能和硬件一起优化的小脑：模型能决定拿哪颗鸡蛋，但夹子合多快、用多大力，更多是底层控制程序 system 1 的工作。虽然未来 system 1 模型是否会独立存在仍然是一个争议很大的问题，但 Sunday 这些 robotic 产品公司可以考虑做可靠、响应快的 System 1，并实现硬件、部署、数据一起优化。

•做测评、仿真数据和环境：模型公司越依赖仿真，就越需要贴近真实任务、能准确评分的仿真环境。随着仿真路线重新受到重视，数据供应商可以卖生成好的训练轨迹，也可以卖一套让客户自己试新动作的环境。考虑到 OpenAI 也在自采或者自建，数据公司需要切入 LLM 公司不容易自建的部分，比如带物理接触的精细操作、灵巧手数据等。和芯片设计领域的 RL 环境公司类似，这类公司或许直接承接模型公司的研发预算，收入兑现较快，但天花板受客户数量和交付成本限制，以及 LLM 公司也可能切入这一领域。

## 换一家客户，有多少工作要重做？

换模型时，机器人和工位还可以是原来的。换客户，连设备和验收标准都可能一起变。因此，从这一角度，也会产生初创公司的机会。

1.做部署和集成：

对客户来说，下一单是改几条指令就能开工，还是要工程师再去现场教一遍，成本差别很大。类似 LLM，robotic 领域可能也需要 FDE。

比如就有研究员就认为，即使模型公司提供 API，各个行业仍需要懂现场的人做集成，这个观点的方面是，如果同样的任务，换一款机械臂就要工程师重新教一遍，说明软件跨设备复用的能力还不够强，未来软件能力足够强后，或者更多设备原生支持 MHS，这方面的需求会减少。

2.切入工厂或家庭等不同垂类场景：

工厂里的同一种动作要做得快，还要反复做对，换一条线，即使能沿用抓取程序，也要在新工位上重新验速度和合格率。

做家用场景的特点在于，家务种类多，有些事做错了可以再试。（但也有一种可能的情景是：机器人如果打碎一个碗，用户可能就不愿再让它试了）。场景不同，对模型的要求或许并不相同。

但目前对于 robotic 到底应该是收窄到具体场景，还是保持通用，仍然是一个 open question：

1）如果沿着 scaling law 去想，今天最难的任务，下一代模型可能直接就解决了，过度聚焦具体场景也可能成为未来的“包袱”；

2）但如果站在现实生存的视角，robotic 创业公司靠有限的融资和基模公司比拼通用智能并不明智，应该先明确自己要服务什么需求。
