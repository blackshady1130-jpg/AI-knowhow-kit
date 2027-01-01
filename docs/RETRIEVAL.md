# 从问题找到评论与原始证据

问“我当时怎么想”，看 Notes 的 `why`。问“实验测到了什么”，看对应原文。问“现在还成立吗”，另查后续材料。沿用已确认的 ID，每次追问只补缺的那一层。

## 第一轮怎么搜

在仓库根目录运行[本地检索脚本](../scripts/search.py)。Python 3.9+ 标准库，只读 UTF-8 文件，不联网、不建缓存。以下示例可直接运行。

```powershell
python -B scripts/search.py Manus 评测 --source notes --limit 5
python -B scripts/search.py "#558" --detail
python -B scripts/search.py "Build to Delete" --json
python -B scripts/search.py "bm-000772" --detail
python -B scripts/search.py "https://ysymyth.github.io/The-Second-Half"
python -B scripts/search.py "按结果付费" --source notes
```

**把自然语言拆成短语。** 一个参数是一个连续片段，多个参数取交集，大小写不敏感。用引号包住 `"Claude Code"`，不要把整句提问作为一个短语。只有单独的数字、`#数字` 或 `bm-数字` 才按 ID 精查；PowerShell 中 `#` 要加引号。指定标题可用整段标题，完整标题匹配会优先。单独传入完整 HTTP(S) URL 可跨库查来源。

| 用户的问题 | 优先查什么 | 下一步 |
|---|---|---|
| 我为什么收藏、后来改过看法吗 | [Notes JSONL](../notes/AI行业扫描_keywords.jsonl) 的 `title / keywords / why` | 用 `--detail` 读完整评论，按时间找原判断、反例和修正 |
| 帮我找文章、案例或一个域名 | [Bookmarks JSONL](../bookmarks/bookmarks_keywords.jsonl) 的标题、`llm_keywords / summary / domain` | 用 `--source bookmarks` 单查，再用 URL 跨库查作者判断 |
| 我记得有一段话或一个数字 | 先用作者、产品或论文名加细节词 | 加 `--fulltext always`。核对来源、分母、条件和上下文 |
| 多方比较或争议 | 分别查每个对象，再查反向词 | 找到支持、反例或明确的证据缺口后再写判断 |
| 文章引用或连续追问 | 从 `#ID` 回到原记录 | 沿用已核位置与尚缺的证据。对象或时间变了，重新筛选 |

## 别让第一轮候选决定答案

脚本先对全体匹配记录排序，再截取，默认最多 8 条。标题优先，其次关键词、域名、评论或摘要。原词和标题完全匹配有加分。分数接近时可用 `--source notes` 或 `--source bookmarks` 各跑一遍，防止单库挤满名额。分数相同时先看 Notes，再参考状态、评级权重和月份。排名只供选择材料。

- **太宽。** 搜 `"Claude Code"` 会混入访谈、工具、工程案例。加 `"提示词缓存"` 可缩小到机制。先看 `matches` 命中的是标题、关键词还是顺带一提的评论。
- **太窄。** 先撤去最不确定的条件，再做不同说法的并集。脚本内置少量整词别名，如“按结果付费”可找“结果买单”，“项目说明”可找 AGENTS.md。概念相关但含义不同的词分轮查，如“原有预算”“结果验收”“失败兜底”。同样，问可靠性可分别查 `pass^k`、重复运行、失败恢复，不能混成同一个指标。
- **时间跨度大。** 用 `--since YYYY-MM` 和 `--until YYYY-MM` 分段，两端月份均包含。Notes 取收录月，书签取更新月，缺日期的记录在带日期筛选时跳过。不能用收录日期代替原文发布日期。需要盘点时显式调大 `--limit`，按条目 ID 检查覆盖，避免把前几条当全集。

## 什么时候搜索 Markdown

```powershell
python -B scripts/search.py "Claude Code" 时间戳 --source notes --fulltext always
python -B scripts/search.py Manus 重新加载页面 --fulltext always
python -B scripts/search.py Manus 隐喻率 --fulltext always --json
```

- `auto`（默认）在所选范围内没有完整索引命中时，扫描索引关联的 Markdown，寻找缺少的词。已有一个索引结果即可阻止自动扩展，即使它与问题关系不大。
- `always` 也检查其他候选的原文。将技术细节放在最后，已在索引命中的结果也会尝试定位最后一个短语。索引命中会保留，只有出现 `evidence` 才表示脚本找到正文片段。关键词可能分布在索引和正文中，未必出现在同一句。
- `never` 关闭全文召回，仍检查入选文件状态。精确 ID 和 URL 始终直接定位记录。若已知文件，直接在文件内搜所需段落。

`evidence` 包含相对路径、从 1 开始的行号和短片段。按位置打开相邻段落、表格和脚注。长访谈或全文复核要读完选定的材料。只给模型提供相关正文，不把完整索引和整批文章塞进上下文。

## 核对出处

1. **一条记录可能有多个版本。** `files` 列出全部路径。优先核对原文，翻译和解读另列。`text` 只表示检测到文本，`abstract` 表示识别出摘要页。`empty / blocked / missing / unreadable / invalid` 或空列表不能证明正文内容。状态判断是启发式的，遇到图像、登录提示或截断正文要人工核实。例如 #179 的摘要能核对耗时降幅，具体起止秒数要另查全文。
2. **一篇文章可能被收录多次。** 解析字段里的多个 URL，忽略尾斜杠、锚点和常见追踪参数。单链接同源命中优先展示 Notes，关联书签在 `related` 中，可按 ID 单查。不同时间的个人评论分别保留。多链接条目、镜像与转载仍需人工判同源。重复来源不能作为多份独立证据。
3. **评级只影响候选。** 书签常规检索只看 `active`，定向 ID、URL 或 `--include-hold` 可看到待复核项。A/B/C 的 1.0、0.85、0.6 用于同分优先级。高评级不能替代正文核对，`solid paper` 也不能直接证明泛化能力。
4. **交付保留证据边界。** 标注库名、ID、标题、来源链接，必要时给原文位置。把作者当时的评论、来源说法和本次推断分开。Notes #179 看效率，#180 看成功率，#181 的网页搜索实验不能直接替代代码任务验证。涉及最新事实或冲突时补一手材料；仅限内库时写明缺口。默认不写回记录。

## 没有 Python 时

用可用工具按 UTF-8 逐行解析上面的两个索引，先按实体和机制筛选全部候选再排序。`md_path` 可能是字符串、列表或空。已有库名前缀直接用；`AI行业扫描_md/` 前补 `notes/`，`bookmarks_md/` 前补 `bookmarks/`。只读对应原文目录内的路径。用字面路径处理方括号，不按编号拼文件名。需要时用 `rg -n -i -F --max-columns 240 --max-columns-preview -g '*.md' '时间戳' notes/AI行业扫描_md` 定位行，再回查索引。未关联的文件要注明，不能猜 ID。

## 复测

```powershell
python -B -m unittest discover -s tests
python -B -m tests.test_retrieval
```

[回归测试](../tests/test_retrieval.py)用同一份 Notes 和同一组短语对照旧版按索引顺序取前 8 条的示例与新版。每题预先指定应找回的 ID，全部进入前 K 才算通过。它检查已知材料能否找回，不衡量所有相关结果、回答质量或模型自主选词水平。
