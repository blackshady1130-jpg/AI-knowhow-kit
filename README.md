# AI 行业扫描 Notes

我在这里记录读 AI 论文、产品文档和行业文章时的判断，也把它当作和 Agent 一起做研究的工作区。

我把相关材料整理成七篇持续修订的主题文章，讨论模型能力、Agent 工程、产品使用和商业问题。文章中的引用可以展开查看笔记，也可以继续访问原始来源。

**[进入网站，阅读七个主题 →](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#home)**

**[让 Agent 从这里开始](AGENTS.md)** · [检索示例与证据规则](docs/RETRIEVAL.md)

## 从感兴趣的主题开始

| 主题 | 讨论什么 |
| --- | --- |
| [模型推理与训练](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/%E6%A8%A1%E5%9E%8B%E6%8E%A8%E7%90%86%E4%B8%8E%E8%AE%AD%E7%BB%83) | 训练与推理计算如何改善能力，收益和成本怎样比较。 |
| [架构与工程](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/%E6%9E%B6%E6%9E%84%E4%B8%8E%E5%B7%A5%E7%A8%8B) | 上下文、任务状态、权限和失败恢复。 |
| [评测与基准](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/%E8%AF%84%E6%B5%8B%E4%B8%8E%E5%9F%BA%E5%87%86) | 题目、环境和评分方法是否可信，榜单结果能说明什么。 |
| [AI Coding](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/AI%20Coding) | 代码生成的实际收益，以及审核、测试和交付成本。 |
| [AI 产品与交互](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/AI%20%E4%BA%A7%E5%93%81%E4%B8%8E%E4%BA%A4%E4%BA%92) | 需求表达、局部修改、记忆管理和人工接管。 |
| [行业格局与企业战略](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/%E8%A1%8C%E4%B8%9A%E6%A0%BC%E5%B1%80%E4%B8%8E%E4%BC%81%E4%B8%9A%E6%88%98%E7%95%A5) | 推理服务、开放模型、数据和企业交付如何获得收入。 |
| [AI 安全与影响](https://blackshady1130-jpg.github.io/AI-knowhow-kit/#topic/AI%20%E5%AE%89%E5%85%A8%E4%B8%8E%E5%BD%B1%E5%93%8D) | AI 对人的判断、学习、工作和责任的影响。 |

## 文章、笔记和收藏

- **主题文章**：将不同时间的材料放在一起比较，说明目前的判断、依据和仍不确定的地方。适合先了解一个方向。
- **[阅读笔记 notes](notes/)**：保存文章索引、原文或整理稿，以及我的评论。适合追查观点的出处，也能看到当时为什么关注它。
- **[资料收藏 bookmarks](bookmarks/)**：范围更广的阅读资料，供查找背景和补充来源。收录不代表赞同其中的全部观点。

最新源资料以仓库索引为准：[Notes 索引](notes/AI行业扫描_keywords.jsonl) · [Bookmarks 索引](bookmarks/bookmarks_keywords.jsonl)。网站按批次同步，可能暂时少于仓库中的收录；文章复核日期和笔记同步日期分别标注。

## 让 Agent 使用这些资料

我希望问一句“我以前怎么看这个问题”，Agent 能找回当时那段评论。追问“论文真的证明了吗”，它就应该打开对应的原文。这里的 Context Infra 主要解决这两步之间怎样切换，以及什么时候需要再查新证据。

例如，问“给 Coding Agent 多写一份项目说明，能提高成功率吗？”可以从 Notes #179 和 #180 开始。一篇记录了耗时和 token 变化，另一篇看任务是否做对。把两篇分开读，才能看出省了时间能否推到正确率上。

<details>
<summary>使用方法、个人配置与 Skills</summary>

1. **在仓库里工作**。从 [AGENTS.md](AGENTS.md) 开始，也可通过 [Claude](CLAUDE.md) 或 [Cursor](CURSOR.md) 入口使用。按[检索协议](docs/RETRIEVAL.md)查索引，按需打开对应的材料。
2. **复用个人配置**。[个人画像与协作偏好](docs/context/PROFILE.md) 写的是我自己的情况。只查资料可以跳过，搭自己的工作区时请换成自己的信息。也可以单独参考[研究方法](docs/context/DOMAIN_KNOWHOW.md)和[写作规范](docs/context/STYLE_GUIDE.md)。
3. **执行具体任务**。[Skills](skills/) 包含行业情报、评测结论、业务与模型合作、单页汇报、HTML 演示稿和公开图文。选一个任务，读取对应的 SKILL.md。资料更新见[维护手册](docs/MAINTENANCE.md)。

在网页版对话中，先提供索引或相关记录，并确保工具能读取要核对的原文。可以这样问：

> 找出我对 AGENTS.md 的几次评论，按时间列出观点和出处。把实验测了什么、我当时怎么理解、今天还缺哪些证据分开。拿不到原文的地方请标明。

</details>

## 更新与来源

新材料可能补充或改变已有判断。主题文章会据此修订，原始笔记保留当时的评论；阅读旧条目时，请结合材料日期查看原文。

个人评论、访谈观点和研究结果各有适用范围。引用具体数字或结论时，建议回到原始来源核对实验设置、时间和统计口径。

仓库许可见 [CC BY-SA 4.0](LICENSE)。收录材料请同时查看原始来源及其使用说明。

## 关于作者

Yantao Wang / SHADY。关注 AI 如何用于真实工作，以及实际效果如何。

讨论、纠错或交流：[blackshady1130@gmail.com](mailto:blackshady1130@gmail.com)。
