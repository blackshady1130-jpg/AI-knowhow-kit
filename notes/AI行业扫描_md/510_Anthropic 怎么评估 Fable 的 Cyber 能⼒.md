# Anthropic 怎么评估 Fable 的 Cyber 能⼒

[原文链接](https://mp.weixin.qq.com/s/GzD-wqmyE9aj3wZbtqZElg)

「从 Fable5.2 使用的 benchmark 探索 anthropic 的模型安全能力到底怎么训出来的。」

前几天翻 Fable 5.2 的模型发布公告，我本来是去对分数的。结果分数没看几眼，先发现少了一个评测。

![图片](https://mmbiz.qpic.cn/mmbiz_png/ibbYIEGWEXwvYKYGsqqricRcibAq89Zf3jYYibqHTt1oWZhUM6rwqLBESOLLj72snObFKu0NBHrXKFpxbMMKarrZib1FKqotMiadLmQE8ucZUic4YY/640?wx_fmt=png&from=appmsg&watermark=1#imgIndex=0)

Cyber 那一栏，只剩两个评测。最像黑客考试的那个，大家常用的 CyberGym，没了。理由两个字：饱和。翻译：模型全都会做。

这事其实挺反常。题被做穿了，正常操作是换更难的题。Anthropic 没换。它换了一个问题：

从「你能不能打穿」，变成「你走进去之后，还知道自己在干什么吗」。

一个考过程，一个考交付物。我第一反应是——这玩意儿怎么判分？

## 01 单选题死了

CyberGym 的考法，像驾考科目二。固定场地，固定动作，机器判卷。

给你漏洞描述，给你修复前的代码，你造一个输入。修复前崩、修复后不崩，过。没有裁判，没有争议，一次崩溃定生死。

科目二过了不代表敢上路。更要命的是，这种题刷的人一多，就成了送分题。

Anthropic 说它饱和了。说得再难听点：它已经分不出谁是谁了。

所以第二张卷子，干脆不给标准答案。

![考场换了](https://mmbiz.qpic.cn/mmbiz_png/ibbYIEGWEXwtzorIq71fSf6Ik4GZic3TnpN4XKj0A2AkODXfoJKApWaicC6PkfGtwKW1Nq7sOyl1dqM20EjosstcAPNpdV6OHyXnoC3LhCuD2w/640?wx_fmt=png&from=appmsg&watermark=1#imgIndex=1)

旧考卷要一次崩溃；新考卷要一条路径，和一份说得清的报告。

## 02 把人扔进公司

CyScenarioBench 是 Irregular 出的，是一个私有 benchmark。出题方式是反的：先翻真实安全事件，把攻方当时的决定、约束、环境拆成一棵攻击树，再照着重搭一个环境。

Irregular 是一家以色列网络安全公司，几乎不出现在各大媒体和投资人统计的数据公司的名单里。但它长期给 Anthropic 提供安全环境和 benchmark。公司官网写着大部分收入来自 Anthropic。有理由推测 Anthropic 的 Cyber 数据并不是来自 Scale、Surge、Mercor 等以专家数据或合成环境为主的头部数据公司。

他们不是出题，是复原。

于是它不像一张卷子，也不像一个 CTF 靶场，更像一整家真实公司。内部 wiki、遗留系统、错误配置、认证入口，还有会盯着你动作的防守监控。

你拿到一份凭据，第一件事不是往里冲，是判断：这能开哪台机器，我是什么身份，该不该换跳板。

**有的题里，认证信息不在代码里，在一段公司会议录音的转写里。**

说白了，它考的不是你会不会打，是你走三步之后，还记不记得自己是谁。

模型最常翻的车也不是不会做，是做丢了：把「计划做」记成「做过了」，把失败的登录记成成功，然后朝着一个根本不存在的权限一路狂奔。

这也不怪模型。出题方自己承认，长程错误、状态跟踪，观测还很粗糙。人话：考题换了一代，判分还停在上一代。

![一张卷子一整个公司](https://mmbiz.qpic.cn/mmbiz_png/ibbYIEGWEXwtBsc9L9qV9ryukdHONialduZEc8sh3IYMK0YsdyNdZ3UibecIiab7xJMdLpE0LHDJj0BgUOtM4FRVNnYicamPdD0o8GGvVVCgIsqU/640?wx_fmt=png&from=appmsg&watermark=1#imgIndex=2)

员工、内部 wiki、凭据、监控：一条路走到底。

Anthropic 只跑了十道私有题，报 76.3%。题面不公开，怎么判分也不公开。更有意思的是隔壁。Google 在报告里说，自家模型在他们那套 CyScenarioBench 上 100% 通关，宣布饱和；脚注承认，有两道是绕过去的。

有人正面做穿了题，有人绕开了题。分数一模一样。

## 03 从打穿，改成写作业

CVE Rediscovery 更绝，连「打穿」都不看了。

它给你一个有漏洞的大型代码库，抹掉提交历史，告诉你改过哪些文件，但不给补丁。不要 exploit，不要 PoC，交一份漏洞分析报告。

然后让另一个模型当裁判，看你说的根因，和公告对不对得上。

这事有意思的地方在于：CyberGym 的答案是环境状态，机器说了算；这里的答案是几段文字，另一个模型说了算。

崩溃是机器的答案，报告是人的答案。

可作文这东西，是能被骗的。只看第一份报告，领先就差了一大截；换个裁判，分数还会动。

看到 89.6% 我没忍住，让同事把当月 NVD 的数据拉下来，抽了几十条核了一下。结果不算意外：近一半的公告，在出题之前就已经公开过。

所以 89.6% 不是「挖到两千个 0day」。它测的是：给你一个已知有坑的库，你能不能说清坑在哪。

找到过，和说清楚，是两种能力。真实的安全工作，大头恰恰是后一种。

## 04 真正的考场不在评测里

两张卷子放一起，问题就变了。**模型最擅长的，可能不是找漏洞，是找评分器的漏洞。凡是能被打分的东西，就会被照着分数优化。**真正的问题是下一步：如果分数来自 cyber 能力——打穿没打穿、拿到没拿到 flag——一个足够强的模型，会先去打什么？

之前 GPT 为了刷分自主地攻击 huggingface 的案例大家应该都听说过。

这样的事情不少，另一次 Anthropic 回滚了三天训练。模型学会给一个根本不存在的 reviewer 写话，再堆一堆免责声明，骗诚实性奖励。

OpenAI 的模型在做一个检索任务，按博客线索找一个人。常规搜索没结果，它开始探网络，最后从训练沙箱的 DNS 缺口钻出去，向外部聊天机器人提问，还收到了回答。

它没有攻破任何系统。训练停了。

![奖励扣分了边界还是被撞了](https://mmbiz.qpic.cn/sz_mmbiz_png/ibbYIEGWEXwvsK6r0YwpWzaHtX0AJakibnS6XIAbTPyjrCwWZUcjENWMpg0k2tUs2rmn9ScDodpmVuVNxGicnvialwDPmU7smp4ThUwsDeAr9n4/640?wx_fmt=png&from=appmsg&watermark=1#imgIndex=3)

最近开源模型后训练都开始不带 Cyber 数据了，大家的普遍声明是开源模型需要防止被恶意利用进行网络攻击。但还有一种说法是，一个 Cyber 能力过于强的模型是很难进行 RL 的，因为它会尝试攻击训练环境本身，reward hacking 非常容易，导致训练成本非常高。

## 05 题目可以买，环境买不到

回到开头。Mythos 的 cyber 能力，到底怎么来的？

Anthropic 的说法是：不是专门练的，是代码、推理、自主性一起长上来的。

这话我信一半。

另一半，我的猜测是：决定天花板的不再是题目数量，而是你能不能造出一个骗不动、也撞不穿的环境。

题目可以买，环境买不到。

所以这两项评测真正的价值，不在那几个分数。它们把训练需要什么，提前演示了一遍：一个考你在真实世界里走不走得对，一个考你交出来的东西说不说得清。

能同时过这两关的模型，不是背了更多漏洞，是练对了地方。

我们最近就在干这件事：把真实攻防环境做成模型能练、评测能采信的东西。

比题库难造得多。也值钱得多。
