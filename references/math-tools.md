---
{"id":"math-tools","theory_sha256":"0d9e445bcba84380a572d248dad4836013b735d7d33589f29ea0c6f1aeb61c10","anchors":["2.1.2","2.4.2","5.5.1","6.2.1","11.3.1","11.9","12.4","C.6"]}
---

# 数学工具

[条件、权重与区分观察](math-reasoning.md)说明何时值得计算。工具只检验明示的数学关系。读数、误差、单位、因果与现实适用范围均须另有依据。已有状态表只需检查确定性表示的冲突或解码错误，用[有限工具](finite-tools.md)的 `representation_audit` 即可。

## 运行

Python 3.10 以上，标准库。下例的 `$skillRoot` 是技能目录，`$taskRoot` 是安装外任务目录。教学例只读，要改条件时在任务目录另建输入。

```powershell
python "$skillRoot/scripts/math_reasoning.py" --model "$skillRoot/assets/examples/math-groups.json" compute
python "$skillRoot/scripts/math_reasoning.py" --model "$taskRoot/model.json" validate
python "$skillRoot/scripts/math_reasoning.py" --model "$taskRoot/model.json" compute --output "$taskRoot/result.json"
```

| 从哪个问题开始 | 输入示例 | 能核对的结果 |
| --- | --- | --- |
| 各组占比只知道范围 | [三类业务](../assets/examples/math-groups.json) | 平均变化在 −1 至 +2 分钟之间，甲、丙占比差可判断方向 |
| 共同用时能否推出单独作用 | [工时](../assets/examples/math-work.json) | 单做差在 −2 至 +6 小时之间，保留相反答案的读数 |
| 两组都提速，总体为何变慢 | [构成变化](../assets/examples/math-composition.json) | 总体多用 4.2 分钟，组内项 −1.5，构成项 +5.7 |
| 查哪道工序能判断扩容效果 | [串行工序](../assets/examples/math-capacity.json) | 来件充足的三个情形中，查复核上限已足够 |
| 何时读数能区分时延 | [反馈读数](../assets/examples/math-feedback.json) | 第三轮。状态与稳定性按 §6.2.1 另算，工具只比较所给读数区间 |
| 如何区分界面和执行 | [更正记录](../assets/examples/math-records.json) | 核对执行版本可以回答是否采用，仍可能有两种成因 |

## 输入与边界

每份 JSON 都写 `schema_version`（整数 1）、`fictional`（布尔值）、`question`（具体问题）、`scope`（来源、假设、对象、时点、口径与边界）和 `operator`（下列方法之一）。真实资料在范围和各项 `basis` 中回指可核位置，写成 `false` 不会自动得到事实支持。不同机制分开核算，不把互斥假设同时列为条件。

`validate` 检查结构及数值要求，不搜索解。外层 `computed` 表示完成运算，查看 `result` 判断实际结论。保留输入、文件路径、字节数和 SHA-256。仅放入必要且准许使用的资料，分享报告前检查原始记录与路径。默认输出 UTF-8 JSON。指定新文件时使用有限工具的安装目录保护、独占锁和不覆盖写入。

数值可用整数、普通十进制小数和分数字符串，如 `"3/10"`。按有理数计算，报告中非整数分数和输入小数保留为字符串。数字越长不会提高测量精度。整数最多 256 位二进制，数值文本最多 128 字符，JSON 小数的十进制数量级和指数绝对值至多 120。文件上限 512 KiB，报告上限 32 MiB。超限、重复 JSON 键、未知字段、非有限数及混入数值的布尔值均报错。求解预算耗尽不报无解。

### 共同的观察约定

`bounds` 和 `observations` 用 `signals` 声明可查项。每项给出 `basis` 和布尔 `usable`。不可用项不输入个人记录或实际读数。用可选的 `seen` 填入已取得的单个读数或标签。可选 `bundles` 列明已有记录之外可以联合取得的最大组合，含其子集。例如 `[["甲","乙"],["丙"]]` 允许甲乙合看，丙只单看。省略只查单项，空列表关闭补证计算。

已能答题就停止。否则 `minimal_sets` 列出足够回答且不能再删项的观察组合。它们在所有可能读数下都够用，不保证费用最小、现实可得或有权采集。没有足够组合时仍可按实际读数更新。各项读数的允许值按可自由组合处理，不假设概率分布。共享误差可明示为同一个未知量，类别组合受限时可用联合标签。如果只给出更宽的外包区间，重合只表示该界无法排除分歧。

### 连续参数 bounds

- `parameters` 将参数名映射到单位。完整互斥的总体占比用 `role="shares"`，单位写 `"1"`，自动施加非负与合计为 1。一般作用量用 `"coefficients"`，默认允许正负且无界，其他限制由材料明确。
- `form` 是参数名到已知系数的映射。未列项的系数为零。每条 `constraints` 含唯一 `id`、`form`、`unit`、`basis`，以及至少一个闭界 `low`、`high`。两界相等为等式。零条约束用空列表。
- `target` 含 `form`、`unit`。默认 `rule="range"`，可给非负绝对容差 `tolerance`，默认零。`at_least` 与 `at_most` 须给 `threshold`，均含等号。可用记录还要写 `form`、`unit`、绝对误差上限 `error`。实际读数 r 增加区间 [r − error, r + error] 的约束。
- 最多 6 个连续实参数、20 条约束、6 项观察、64 个声明组合。采用两阶段单纯形法，每阶段最多 5000 次迭代。未知量相乘、离散排程和反馈更新要另用适合的模型。工时例里的交互项可用，是因为批次数量已知，只有每对工作的联动系数未知。

`lower/upper` 与 `lower_at/upper_at` 给范围及实现端点的参数例。无有限界时相应端点为 `null`，方向见 `unbounded`。门槛可达时给 `boundary_at`。范围题返回 `identified`（唯一）、`within_tolerance`（容差内）或 `unresolved`（未决）。门槛题返回 `yes`、`no` 或 `unresolved`。无相容情形时为 `inconsistent`，并给出一组不可再删项的冲突条件 `conflict`。这未必是唯一冲突，不能据此认定哪个来源出错。

检验补证时，取两组合乎约束的参数 x、y。使每个读数中心之差满足 |s(x) − s(y)| ≤ 2·error，就能在上述误差假设下读到相同记录。范围题求目标差的最大值。允许回答任意实数、用最坏绝对误差时，跨度至多两倍容差即可。门槛题统一写成 q ≥ t，令 q(x) ≥ t，求 q(y) 的最小值。若可严格小于 t，就有跨门槛的同读数反例。见 `checks` 中的 `counterexample`。

单项门槛观察另给真、假两侧各自可能出现的读数 `possible_readings`。在连续线性模型中各侧投影成区间。严格不等式一侧先取闭包求界，再逐端点核实能否取到。`reading_regions` 列出互斥读数区间，`low_closed/high_closed` 表示是否含端点。区间外的读数与假设冲突。多项记录同时到达须放入 `seen` 重算。

### 列举情形 observations

`target` 的 `kind` 为 `tag`（类别）或 `scalar`（标量，须有 `unit`，可给 `tolerance`）。`signals` 的每项也写 `kind`，标量写单位。每个 `rows` 条目有唯一 `id`、本题答案 `answer` 及所有可用项的 `readings`。可能的记录可以是单值、闭区间的两个端点、标签或非空标签列表。最多 256 个情形、12 项观察、4096 个声明组合。

记录为 `null` 时按可能与任何记录重合处理。答案缺失时用 `null`，相容情形中仍有未知答案则返回 `incomplete`，保留已知答案和已成立的反例 `known_conflict`。没有相容情形时返回 `inconsistent` 和排除理由。只对列出的情形成立，有限试算不能证明连续范围的结论。

对每对不同答案，找出哪些观察能使两者的记录不再重合。类别题要求分开所有不同答案。数值题按附录 C.6 的实数输出和最坏绝对误差口径，取仍能共用读数的最大答案差的一半。在 `current`、`single` 中，`pair` 给出达到最大差异的一对情形。仅当 `sufficient` 为假时，这一对才是材料不足的反例。最坏误差不降也可能分开部分情形。无足够组合时，`best_numeric_sets` 只保留能严格缩小最坏跨度且达到最小跨度的不可再删组合。

### 同口径的直接计算

以下三种方法另写结果单位 `unit` 与对象 `input`。检查组别、基线和共同实施条件后再算。

| operator | input 字段 | 结果含义 |
| --- | --- | --- |
| `contrast` | `y00, y10, y01, y11` 分别是基线、单改甲、单改乙、一起改 | 给出各自和联合差，交互项为 y11 − y10 − y01 + y00。未知用 `null`，只影响依赖项 |
| `mixture` | 两组变化量 `a, b`，第一组占比上下界 `low, high` | p·a + (1−p)·b 的范围和零点。`both_signs` 要求同时存在正值和负值 |
| `decompose` | `before, after, shares_before, shares_after` 四张同名组别表，最多 256 组 | 按两期平均占比加权组内变化，按两期平均组值加权占比变化，两项合计等于总体变化。另给两种固定构成下的结果 |

交互差依赖尺度。构成分解采用对称算术约定，前后口径须可比，缺失组均值不得补零。算式无法确定现实成因、责任分摊或规范优先级。
