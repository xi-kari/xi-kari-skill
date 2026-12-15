# 稿件分支、比较与合稿

在长篇成果需要比较分支、保留用户外部编辑或同步多个关联部分时，使用 `scripts/manuscript.py`。它辅助文件处理，不替主作者判断论证是否成立、意见是否已被采纳，也不要求每次分析都创建快照、关系图或差异文件。

## 使用原则

- 修改前读取实际现行稿。共同基线、用户现行稿和候选稿是三个不同角色；不能把较新的用户稿假定为候选稿的共同基线。
- 原稿与基线只读。所有输出路径明确，文件及快照目录必须尚不存在；没有静默覆盖或强制覆盖选项。
- 文件名与目录可以表达方案身份。讨论过或成功合并的分支不自动成为已采纳方案，仍按用户当前选择和已有授权处理。
- 正文保留完整的当前内容，不加入制作过程说明。快照索引、差异、冲突资料和工作关系图放在稿件工作目录，不混入理论原文或正式正文。
- 稿件保存为 UTF-8；支持 BOM、中文与现有换行。文本比较和合并以 LF、CRLF 或 CR 分隔的完整行为单位，换页符、垂直制表符及 Unicode 行分隔字符保留在原行内。工具保留每行原有换行，不统一全稿换行，也不把冲突标记塞进一份声称可交付的文章。

下列PowerShell命令使用`$skillRoot`表示当前`SKILL.md`所在安装目录，`$taskRoot`表示安装外的用户任务目录，可从任意当前目录调用；路径设置见[宿主接入](host-setup.md)。`python` 指宿主已有的 Python 3.10 或更新版本。输出父目录需要已经存在。没有 Python 时，可由主作者直接进行同等范围的比较和新稿写作，不把安装工具变成分析前置条件。

## 保留一个完整分支

重要方案分叉或采纳前，选择继续工作真正需要的主稿、图形和必要上下文。相对路径保留，因此图形仍能与正文一起定位。工具不会递归复制整个工程，也不会自行包含未列出的文件。

```powershell
python "$skillRoot/scripts/manuscript.py" snapshot --root "$taskRoot/现行稿" --file "xi-kari-answer.md" --file "images/机制.svg" --file "xikari-work-context.md" --output-dir "$taskRoot/分支/方案甲"
```

输出目录内的 `.manuscript-snapshot.json` 只记录原目录、所选文件路径、字节数和内容标识，以帮助找到共同基线。它不证明作者完成了学习或稿件已经正确。尚未同步的 HTML 不应作为最新阅读版一起保存；需要保存时明确选择文件，并保持其实际版本身份。

相对文件不得逃出指定根目录。已存在的目标目录会报错；需要新的分支时选择新的明确目录。

## 比较现行稿与候选稿

```powershell
python "$skillRoot/scripts/manuscript.py" compare --current "$taskRoot/现行稿/xi-kari-answer.md" --candidate "$taskRoot/分支/方案乙/xi-kari-answer.md" --output "$taskRoot/工作/甲乙比较.diff"
```

产生包含上下文的逐行差异，保留“文件末尾没有换行”的提示。没有差异时写入空差异文件，并返回 `different: false`。文本差异帮助找到变化，不能直接告诉作者两个不同段落是否表达相同意思，或者删去的限定是否影响远处的结论。

## 保留用户编辑的三方合稿

例如，用户在外部修改了前言，协作者同时修改了另一章。两者都从同一份旧稿出发时：

```powershell
python "$skillRoot/scripts/manuscript.py" merge --base "$taskRoot/分支/共同基线/xi-kari-answer.md" --current "$taskRoot/现行稿/xi-kari-answer.md" --candidate "$taskRoot/分支/协作者稿/xi-kari-answer.md" --output "$taskRoot/工作/合稿候选.md" --conflicts "$taskRoot/工作/合稿冲突.json"
```

`current` 通常是含有用户最新外部修改的现行稿；`candidate` 是另一分支。工具只把基于同一基线、互不重叠的文本修改组合起来，相同修改保留一次。输出永远是新文件，不覆盖两侧输入。

同一处的不同改法、删除与修改重叠、同位置的不同插入、插入落在另一修改的边界等情形，会保守地报告冲突。相邻共同修改和各自修改被识别为重叠段时，也可能需要人工合稿。冲突时退出码为 `2`，不创建合稿文件；JSON 显示基线位置、基线原文及双方改动。未指定 `--conflicts` 时，同样内容输出到终端。位置为从 `1` 开始、结束位置不包含在范围内；插入的起止位置相同。

主作者读取冲突双方和实际上下文，说明需要取舍的实质问题，再写入新的完整候选稿。不得默认以自己的稿替掉用户稿，或把不确定的两个版本机械拼接。即使文本合并成功，不同位置的修改仍可能在意义上冲突；读完整个受影响论证，检查条款、案例、图表和摘要，并按用户选择决定是否采用。

没有可靠共同基线时，不使用三方合并猜测历史；直接比较双方、保留原件，由主作者作有依据的完整合稿。

## 查找已明确登记的影响关系

长稿中只有少数关键关系需要记住时，可以建立一份小型 JSON。示例见 [`assets/examples/manuscript-links.json`](../assets/examples/manuscript-links.json)。示例节点是格式占位，不是实际案例结论。

```json
{
  "nodes": [
    {"id": "claim.scope", "label": "适用范围判断", "location": {"path": "xi-kari-answer.md", "heading": "适用范围"}},
    {"id": "rule.scope", "label": "相应条款", "location": {"path": "xi-kari-answer.md", "heading": "适用条款"}}
  ],
  "links": [
    {"source": "claim.scope", "dependent": "rule.scope", "reason": "条款采用该范围判断"}
  ]
}
```

`source → dependent` 表示后者依赖前者。每个节点有唯一 `id` 和 `location.path`，还可记录标题 `heading`、锚点 `anchor` 或正整数行号 `line`。相对文件位置以这份关系文件所在目录为参照；工具只返回定位信息，不读取或自动修改这些文件。修改后行号和标题可能过时，应以实际文件为准。

```powershell
python "$skillRoot/scripts/manuscript.py" affected --links "$taskRoot/工作/稿件关系.json" --changed "claim.scope" --output "$taskRoot/工作/影响位置.json"
```

可重复 `--changed`。输出分别列出已改变节点、沿显式依赖可达的其他节点和一条到达路径；多个变化源分别保留。循环会去重遍历，不会无限展开。未知节点、重复节点 ID 或非法定位会报错，避免把写错 ID 当成没有影响。结果不把已经列作变化源的节点再列为待查节点。长链和多个起点会重复列出路径，命令行报告上限为 32 MiB，超限会在写出前报错。按待查结论缩小图时，保留该结论的所有相关前提和本次失效来源。

这份图只覆盖作者明确写出的关系。工具不能发现全部语义依赖、检查关系真实性或给整篇逻辑一致性证明。没有列出的摘要、案例或图也可能需要修改；作者仍要按实际意义传播检查。不要求给每段编号，也不为了使用工具而给简单问题建图。

## 复核已失效的依据

只有作者已确认某个来源不能再承担原来的证明作用时，才用 `--lost`。一般改稿沿用 `--changed`。新材料直接反驳判断、原件暂时取不到、公开范围受限、执行授权终止，分别核对冲突内容、可核验性、公开边界和行动权限，不能一律登记为来源失效。

例如，把以下关系保存为 `$taskRoot/工作/依据.json`。日志与独立复核记录都需要正确的案件对应表，才能说明本案已经采用某项安排。若复核记录只是日志的转录，先登记其对日志的依赖。

```json
{
  "nodes": [
    {"id": "log", "location": {"path": "日志.csv"}},
    {"id": "audit", "location": {"path": "复核.md"}},
    {"id": "key", "location": {"path": "案件对应表.csv"}},
    {"id": "claim.used", "location": {"path": "稿件.md", "heading": "采用情况"},
     "support_routes": [["log", "key"], ["audit", "key"]]},
    {"id": "summary", "location": {"path": "稿件.md", "heading": "摘要"}}
  ],
  "links": [{"source": "claim.used", "dependent": "summary"}]
}
```

节点的 `support_routes` 每组内的前提缺一不可，各组可以替代。每个前提必须指向已列节点，可再有自己的依据。前提关系不得成环，不能填空组、组内重复项或重复路线。前提自动纳入稿件定位，无需再写 `links`。普通 `links` 可成环，只传播复核要求。

```powershell
python "$skillRoot/scripts/manuscript.py" affected --links "$taskRoot/工作/依据.json" --lost log
python "$skillRoot/scripts/manuscript.py" affected --links "$taskRoot/工作/依据.json" --lost log --lost audit
python "$skillRoot/scripts/manuscript.py" affected --links "$taskRoot/工作/依据.json" --lost key --changed log
```

`--lost` 只能指定没有自身依据路线的来源节点。每次都列出本次复核中全部失效来源。它们同时计入定位起点 `changed`，另以 `lost` 单列。仅用 `--changed` 时只定位。使用 `--lost` 时，`support_review` 以节点编号为键，列出所有已声明路线的节点及其他被波及的位置。路线按声明顺序从 1 编号。

| 标记 | 需要复核的内容 |
| --- | --- |
| `review_with_route` | 前提受影响，`available_routes` 仍有候选。只失去日志时，检查第 2 路能否独立承担原句，删改“两路互证”等表述。 |
| `review_no_route` | 所列路线均已中断。两份记录均失效或共同对应表失效，均需重找依据或收窄原句，不能由此推断实际没有采用。 |
| `review_only` | 一般修改或普通关联提示核对原文。示例中的摘要需重读，未声明路线时 `available_routes` 为 `null`。 |
| `unaffected` | 本次变动未触及所列关系。仍需另查未登记的依赖。 |

同一判断可直接用[主张台账](claim-ledger.md)的编号作节点 `id`。需跨轮复核时，作者核实后在[任务状态](task-state.md)的 `revisit` 写明判断及原因，`ref` 指向任务状态中已存在的条目或轮次。工具不读写两份台账，也不根据剩余路线确认主张成立。

## 三种典型用法

1. **用户与协作者同时改稿。** 保存共同基线，比较最新现行稿与候选稿，三方合并独立修改；遇到冲突就读取双方观点、完成有理由的人工合稿，保留用户编辑。
2. **关键前提发生变化。** 用小型关系图找回已经登记的条款、案例和图形，再读实际文本，辨认哪些仍成立、哪些需要扩大检查。完成新全文后重新生成受影响阅读版。
3. **两个方案尚未选定。** 保留两份完整分支和必要共同材料，比较条件、取舍及后果。用户选定后再进行语义整合；文件合并成功本身不代表选择成立。

命令成功退出 `0`；三方合并存在冲突退出 `2`；输入无效、路径被占用或文件错误退出 `1`。这些是文件操作结果，不是分析完成凭证。
