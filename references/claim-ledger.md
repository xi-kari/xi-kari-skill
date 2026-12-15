# 主张台账

用于一个任务里有多项判断需要分别追踪依据、反方与改判条件的场合：结论较多、材料与判断交织，或用户需要跨轮追踪前瞻。先按相应模块完成判断，需要管理时再使用台账；正文写清预测及其时点、条件和依据，也可以保留原判断，不必另建清单。

少量、容易记住的结论可以直接在正文里写清依据。台账的意义在于不让“这项判断到底靠什么成立、什么会推翻它”散落在长文各处。

## 记录什么

每条主张是一个JSON对象，至少包含：

| 字段 | 含义 |
| --- | --- |
| `id` | 稳定标识；修订时用新`id`加`supersedes`保留旧记录，不覆盖 |
| `statement` | 主张本身，用可以判断真假的陈述句 |
| `kind` | `fact`、`structure`、`mechanism`、`forward`、`value`或`interpretation` |
| `status` | `proposed`、`supported`、`contested`、`refuted`、`withdrawn`或`unknown` |
| `theory` | 所依据的原文小节，如`{"section": "4.17"}` |
| `evidence` | 所依据的材料片段：`catalog`、`clip`与`direction`（`supports`/`undercuts`/`context`） |
| `reasons` | 从依据到该主张的实际推理步骤，不是重复结论 |
| `change_conditions` | 出现什么会使该主张改变；承担关键结论的主张必须填写 |
| `counterclaims` | 仍然成立的竞争主张；`status=contested`时必填 |
| `load_bearing` | 是否为关键结论；为真时强制要求`change_conditions`与`counterclaims` |
| `registration` | `kind=forward`时，在结果之前登记的`window`、`baseline`与`criteria` |
| `forecast_ref` | `kind=forward`时关联`forecast.py`里写定的登记：`{"registry":"外部注册表绝对路径","id":"前瞻id"}`；可以替代`registration`摘要 |

`theory` 记录理论小节，`evidence` 记录本题材料。解释原文怎样区分两个概念，可用 `interpretation` 引用相应小节。若只报告某版原文写了什么，原文自身可以作为材料。若断言某地投诉量下降了三成，还要查该地的记录和统计口径。

对已标为 `supported` 且引用了理论的 `fact`，若未登记 `direction=supports` 的材料片段，`check` 会按主张编号提醒复核。`context` 和 `undercuts` 分别表示背景和削弱依据。提示不改写状态，也不要求文本事实另找外部证明。登记支持片段后，作者仍须核对其内容和支持范围。

`references/`把判断与依据分开，`open_questions`保留尚未分清的实质分歧。台账不生成置信度、可靠性分数或“证据充分”的认证。

## 前瞻判断

需要用台账追踪前瞻时，先按[条件前瞻模块](../modules/forecast/MODULE.md)写定预测窗口、基线和判据，再以`forecast_ref`关联登记。`registry`使用外部注册表的绝对路径，`id`指向其中一个固定阶次的前瞻。结果实际到来后由`forecast.py resolve`追加，原判断继续保留。已有`registration`摘要仍可读取；新前瞻使用完整登记。

有`forecast_ref`时，`add`与`check`读取注册表、核对写定记录的完整性与前瞻标识。关联主张标为`supported`时，所指前瞻必须已有最新的`supported`到期结果，并保留主张原有的依据要求；链接存在本身不表示预测成立。未关联完整登记的旧主张仍要求非空`outcome`。结构检查不判断现实来源、目标判定或支持性依据是否充分。

第一、第二、第三阶分别使用前瞻标识；不得把一阶结果当成二三阶的支持。更换目标、期限、范围或路径时，新建前瞻及主张，用`supersedes`保留旧记录。结果从未决转为可判定时继续追加，旧回写保留在原注册表。

## 命令

工具需要Python 3.10以上，仅使用标准库。以下PowerShell命令使用`$skillRoot`表示当前`SKILL.md`所在安装目录，`$taskRoot`表示安装外的用户任务目录，可从任意当前目录调用；路径设置见[宿主接入](host-setup.md)。台账放在任务文件旁，不写入技能目录或全局记忆。

```powershell
python "$skillRoot/scripts/claims.py" --ledger "$taskRoot/主张.json" add --record "$taskRoot/claim-capacity.json"
python "$skillRoot/scripts/claims.py" --ledger "$taskRoot/主张.json" list
python "$skillRoot/scripts/claims.py" --ledger "$taskRoot/主张.json" search "容量 复核"
python "$skillRoot/scripts/claims.py" --ledger "$taskRoot/主张.json" show capacity-1
python "$skillRoot/scripts/claims.py" --ledger "$taskRoot/主张.json" check
```

读取台账和追加主张时都核对完整的修订关系。每个 `supersedes` 必须指向同一台账中的旧主张，不能指向自己或形成循环。条目顺序不影响核对，同一旧主张可以有多个修订分支。恢复备份或合并台账后若缺少旧记录，先从可信副本找回原条目再复查。工具不会自动补写、删去引用或选定分支。

`check` 从磁盘重新读取台账，使用材料工具相同的规则校验材料目录结构，再核对 `theory` 小节是否在原文索引中，以及 `evidence` 片段是否在相应材料目录中。台账本身无法载入（包括修订关系错误）时，以退出码 2 报错。载入成功后，引用检查发现错误时返回 JSON 报告和退出码 1。仅有警告时退出码仍为 0。检查范围限于引用能否解析和已声明结构是否齐全，依据是否充分、来源是否可信和分析是否完成由作者判断。

台账与材料目录配合使用：先用[材料与证据](evidence-work.md)登记材料并保存片段，再在主张里引用片段标识。`check`读取已保存的片段；原文件变化、丢失或提取版本更新，不会使结构合法的旧片段无法解析，也不表示旧片段仍描述当前事实。目录结构和片段引用可解析，不表示片段支持该主张；支持范围由作者在登记片段与写主张时分别声明。材料目录JSON支持UTF-8及可选的BOM。

同一台账同时由一位作者负责写入。工具用同目录独占写锁保护最后的重读、比较和原子提交，拒绝重复标识、不可识别的台账文件、已经变化的旧内容以及所指旧主张不存在的`supersedes`；遇到写锁或版本冲突，重读后重新处理，不静默重放。

## 交付时的用途

- 组装长文时，逐条核对承担关键结论的主张是否都有依据、理由与改判条件，避免结论与依据脱节。
- 主张改变时，沿依赖找出真正受影响的解释、方案、条款与图表，而不是只改一处措辞。
- 跨轮接续时，先读台账恢复“哪些已经成立、哪些仍在争、哪些已撤回”，再决定本轮深入哪里。
- 对外交付时，把`id`还原成读者能用的标题、日期、来源与位置，不把管理字段当引用。

台账是工作材料，不是正文。最终成果仍然完整写出论证；台账只帮助作者不遗漏已有依据和未决分歧。
