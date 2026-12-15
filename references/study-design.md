# 研究设计与采集说明

用于分析走到「还需要什么材料才能区分」这一步的场合：几种解释都说得通，当前材料无法分开它们，需要把尚未解决的实质问题转成别人能接着执行的观察与采集安排。

纯规范争议、文本解释和已有充分材料的问题不需要强行做成研究设计。

## 把分歧变成有用的观察

按[实际研究](research-work.md)先判断当前分歧究竟是什么，再写出能区分竞争解释的观察。暂时找不到区分方法时，保留假设和未决，继续处理已经能够判断的内容；不能因此把一种假设改写为已知事实。

研究说明要让承担者知道看到什么、怎样取得、不同结果会怎样改变判断。需要生成结构化采集说明时才使用下述工具；工具要求填写区分观察，但不判断所填内容是否真的有区分力。

## 缺失保留为缺失

除研究问题与命题本身外，其余字段都可以先不填：

- 观察对象与位置、时间窗、所需材料与字段
- 保持的条件、改变的条件
- 混杂与选择偏差
- 停止条件
- 执行者与权限（由谁在什么权限内完成）

未填写的字段被报告为缺失，并在生成的说明里标注 `（设计未填写，保留为缺失，未补默认值）`。工具不会补 0、不会编造分母、不会生成看起来完整的假数据。缺失项由实际承担研究的人补齐。

工具不判断研究是否值得做、观察是否真实可获得、来源是否可信。这些仍由作者负责。

## 输入格式

```json
{
  "schema_version": 1,
  "question": "这次研究要回答的问题",
  "propositions": [
    {
      "id": "capacity",
      "statement": "一种竞争解释",
      "supports": ["什么观察支持它"],
      "excludes": ["什么观察排除它"],
      "distinguishing": ["什么观察能把它与别的解释分开"]
    }
  ],
  "observation_targets": ["看哪些对象与位置"],
  "time_window": "时间窗与单位",
  "required_materials": ["需要哪些材料与字段"],
  "hold_conditions": ["哪些条件保持不变"],
  "change_conditions": ["哪些条件发生改变"],
  "confounders": ["混杂与选择偏差"],
  "stop_conditions": ["什么情况下停止某项判断"],
  "execution": [{ "who": "由谁完成", "authority": "在什么权限内" }]
}
```

## 命令

工具需要Python 3.10以上，只用标准库，不联网。以下命令使用`$skillRoot`表示当前`SKILL.md`所在安装目录，`$taskRoot`表示安装外的用户任务目录，可从任意当前目录调用；路径设置见[宿主接入](host-setup.md)。

```powershell
python "$skillRoot/scripts/study_design.py" --design "$taskRoot/研究设计.json" validate
python "$skillRoot/scripts/study_design.py" --design "$taskRoot/研究设计.json" render --output "$taskRoot/研究与采集说明.md"
python "$skillRoot/scripts/study_design.py" --design "$skillRoot/assets/examples/study-design-example.json" validate
```

`validate` 只读，打印结构报告与缺失清单，不写文件。`render` 生成一份可交接的《研究与采集说明》，写明要区分哪些命题、看哪些对象、记录什么字段、什么情况下停止。输出必须落在安装目录之外的用户任务目录。

`$skillRoot/assets/examples/study-design-example.json`是一份字段填满的示例，全部为教学占位内容，不含任何现实机构数据。

## 试算哪些观察能区分答案

当命题可以作为一个问题的不同答案时，可把设计与[观察模型](math-reasoning.md)接在一起。先逐项说明哪些情形可以并存、读数从哪里来、哪些测量能同时取得。不能把两种可能并存的机制硬当成互斥答案。若研究的是它们的组合，须把并存等情形纳入答案范围。

下面只做教学试算。假定示例的三种解释互斥且穷尽，并按表中规定的读数出现。把这段 JSON 存为任务目录下的 `观察.json`。

```json
{
  "schema_version": 1, "fictional": true, "operator": "observations",
  "question": "申诉等待上升是复核容量不足造成的，还是入口记录口径改变造成的",
  "scope": "只考察三种单一原因，并假设两份记录可以联合核对",
  "target": {"kind": "tag"},
  "signals": {
    "复核耗时": {"kind": "tag", "usable": true, "basis": "同口径的复核进出时间"},
    "集中提交": {"kind": "tag", "usable": true, "basis": "分渠道原始提交时间"}
  },
  "rows": [
    {"id": "busy", "answer": "capacity", "readings": {"复核耗时": "升", "集中提交": "否"}},
    {"id": "change", "answer": "records", "readings": {"复核耗时": "平", "集中提交": "否"}},
    {"id": "peak", "answer": "intake", "readings": {"复核耗时": "平", "集中提交": "是"}}
  ],
  "bundles": [["复核耗时", "集中提交"]]
}
```

```sh
python "$skillRoot/scripts/study_design.py" --design "$skillRoot/assets/examples/study-design-example.json" distinguish --model "$taskRoot/观察.json"
```

单看耗时，后两种情形重合。单看提交，前两种重合。联合观察才能保证在这三行中区分答案。删去 `bundles` 再试，拿不到联合读数时这一保证消失。若只问耗时是否上升，后两行可以同答，观察要求随之改变。改题要同步修改两份输入，并保留原题的未决部分。

两份 `question` 要相同，设计至少有两个编号不同的命题。模型用 `observations` 和类别目标 `tag`，各行非空的 `answer` 合起来须恰好覆盖全部命题 `id`，同一答案可有多行。已被 `seen` 排除的行也要核对编号。程序不会从观察名称推导读数或自动核实语义。

命令只打印 JSON。看 `result.status` 区分仍有不同答案（`unresolved`）、已能定答（`identified`）、答案资料不全（`incomplete`）与读数和列举情形不相容（`inconsistent`）。未决时用 `current.pair` 追查混淆的两行，`minimal_sets` 给出允许范围内按包含关系最小的补充观察组。未决且列表为空时，保留争议并复查测量与情形范围。即使定答，也只对给定模型成立。

## 结果怎样接回分析

实际取得材料后，新结果按[现实使用与反馈](real-world-use.md)接入受影响的解释、方案与图表；需要长期留用的案例按[案例积累](case-library.md)保存。区分观察显示多个机制并存时，更新各机制的支持范围，而不是强选一个故事；只证实记录口径变化时，先修正比较口径，不能据此认定实际问题没有变化。

失败与不区分的结果同样有内容价值，不要只留下支持预想结论的一次运行。
