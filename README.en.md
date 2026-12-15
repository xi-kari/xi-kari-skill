<p><a href="https://xi-kari.github.io/xi-kari-skill/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/readme/hero-en-dark.png">
    <img alt="Xikari Skill: read the whole book, then judge. The agent first studies Xikari's On Conditions, Structure, and Transformation in full, then combines modules by the kind of question you ask and delivers a judgment that states its grounds, its conditions and what would change it. The picture is the approach chart of the project page, with its words set in English (the page itself is in Chinese): route R2 enters on the trunk, passes M0, M1, M2, M3 and M8, and lands at M9, composition, beside the source text drawn as a navigation aid." src=".github/readme/hero-en-light.png" width="100%">
  </picture>
</a></p>

<p align="center">
  <b>English</b> · <a href="README.md">中文</a>
</p>

<p align="center">
  <a href="https://xi-kari.github.io/xi-kari-skill/downloads/xi-kari-skill-7.3.0-windows.zip"><b>Download</b></a>&nbsp;·
  <a href="https://xi-kari.github.io/xi-kari-skill/">Project&nbsp;page&nbsp;(Chinese)</a>&nbsp;·
  <a href="https://xi-kari.github.io/xi-kari-skill/handbook/en/">Reading&nbsp;site</a>&nbsp;·
  <a href="docs/INSTALL.md">Installation&nbsp;guide&nbsp;(Chinese)</a>&nbsp;·
  <a href="https://github.com/xi-kari/xi-kari-skill/discussions">Discussions&nbsp;(Chinese)</a>
</p>

<p align="center">
  <a href="skill-package.json"><img alt="Skill version 7.3.0" src="https://img.shields.io/badge/skill-7.3.0-1F4FC4?style=flat-square"></a>
  <a href="https://github.com/xi-kari/xi-kari-skill/actions/workflows/windows.yml"><img alt="Windows tests" src="https://img.shields.io/github/actions/workflow/status/xi-kari/xi-kari-skill/windows.yml?branch=main&amp;style=flat-square&amp;label=Windows%20CI"></a>
  <img alt="Optional tools need Python 3.10 or later" src="https://img.shields.io/badge/python-3.10%2B%20%28optional%29-33415E?style=flat-square">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-33415E?style=flat-square"></a>
</p>

**Xikari Skill** is an agent skill. Its theory source is Xikari's *Xikari: On Conditions, Structure, and Transformation* (《Xikari-条件结构与转化论》), and it combines, question by question, source-text answers, taking a term, a claim or a phenomenon apart, explanation, projection, conditional foresight, bounded choice, institutional drafting, theory assessment and the generation of candidates. Twelve method modules carry materials, the parts of a claim taken apart, objects, mechanisms, paths, options and candidates through to complete judgments that state their reasons and can be argued against.

It is built for questions that need both clear thinking and a decision: why an institution keeps failing, how a plan will affect different people, which of several explanations holds up, whether to keep, adjust, probe or exit now. The skill starts only when you name it and does not take over ordinary conversation.

For a full investigation or work in a particular field, see [Research and domain work](#research-and-domain-work): a research entry delivers one complete draft, the research report first and the limits of explanation and issues as its closing chapter, domain mapping keeps local meanings, relations, measurements and professional methods, usages you have verified can be kept as domain cards for the next task, and there are eight output modes (one of them, the domain study, takes a field in depth) and finite calculation tools.

The skill works in English and Chinese. Ask in English and the whole answer is in English. The theory's authoritative text is Chinese; the package also carries the author's aligned English reference edition and a Chinese–English glossary, used for English terminology and quotations (see [Working in English](references/english.md)). The skill uses v3.0 of the theory, and the English reference edition has been revised to v3.0, aligned with the Chinese section by section and paragraph by paragraph. v3.0 revises the content of v2.1 without adding or moving sections. The [bilingual reading site](https://xi-kari.github.io/xi-kari-skill/handbook/en/) moves to v3.0 together with the skill, with its section lessons aligned to it, and the full v3.0 text can be read there in English.

## What the theory guards against

The theory is long. Its core fits in ten plain sentences, all aimed at one kind of mistake: your grounds carry you this far, and your words go further.

1. Say first what you are talking about: the object, the question, the period, the material in hand.
2. Same word, same number: check that they mean the same thing.
3. One step holding does not make the next step hold. Explaining is not forecasting, forecasting is not deciding what should be done, and that is not being entitled to do it.
4. Two links that each hold may still not connect.
5. Whether a summary is enough depends on what you are asking.
6. History matters, but first check whether it is already written into the present.
7. A reply is not feedback, feedback is not learning, and learning is not repair.
8. Not seen is not the same as not there.
9. Write a forecast down first, then look at the outcome; it also has to beat the dullest guess.
10. Facts alone do not yield “ought”; where the grounds are enough, state the conclusion plainly.

[Ten sentences to start with](https://xi-kari.github.io/xi-kari-skill/handbook/en/primer/) gives an example for each and the sections of the source it summarizes. The skill's job is to have an agent apply these distinctions to your actual question with the complete text in hand.

## Start here

| You want to | Go to |
| --- | --- |
| Install it and ask a first question | [Quick start](#quick-start) · [Installation guide](docs/INSTALL.md) (in Chinese) |
| See how it handles different kinds of question | [Modules organized by question](#modules-organized-by-question) · [Project page](https://xi-kari.github.io/xi-kari-skill/) (in Chinese) |
| Carry out a full investigation, or bring the theory into a particular field | [Research and domain work](#research-and-domain-work) · [How to ask](references/capability-quickstart.md) (in Chinese) |
| Read the theory itself | [Ten sentences](https://xi-kari.github.io/xi-kari-skill/handbook/en/primer/) · [English reading site](https://xi-kari.github.io/xi-kari-skill/handbook/en/) · [Reference manuscript](source/en/Xikari-On-Conditions-Structure-and-Transformation.md) · [Chinese site](https://xi-kari.github.io/xi-kari-skill/handbook/) |
| Know what it delivers and which tools come with it | [What you get](#what-you-get) · [Bundled tools](#bundled-tools) |
| Know what it does not claim and does not do | [Conditional foresight and its limits](#conditional-foresight-and-its-limits) · [Boundaries](#boundaries) |
| Work in English | [Working in English](references/english.md) · [Glossary](references/glossary-en.md) |
| Change it or take part | [Contributing](#contributing) · [CONTRIBUTING.md](CONTRIBUTING.md) (in Chinese) |

## What makes it different

- **Reading matched to responsibility.** By default the agent studies the whole book in the Chinese original, also when you work in English. With an explicit `layered` choice it does an experimental layered reading of the shared core, the modules used and the anchors of the rule cards. Whole-book assessment, transfer of the framework and tasks of uncertain scope still require full reading. There is no empirical evidence yet that layered reading is equivalent to full reading; reading the English edition in place of the Chinese is likewise only an explicitly authorized experiment. For a quick judgment you can say “use the ten sentences”: the skill then does not read the book, checks your question against the [ten sentences](references/ten-sentences.md) and says so at the top of its answer; this too is not equivalent to full study.
- **Modules combined by the kind of output.** Questions about the source text can be answered directly; explanation, projection, foresight and choice each add only the conditions they actually depend on.
- **Breadth where it matters, depth in the mechanisms.** The agent first identifies the important situations, competing representations and branches not yet explored, then connects the key causal, resource and normative relations. A route limits the standing of a judgment; it does not cap the length or the range of perspectives of the argument.
- **Willing to judge, and to make judgments that hold up to rebuttal.** It gathers primary or traceable material proportionate to the question and looks for the strongest competing explanations, counterexamples and objections. It separates facts, structure, mechanisms, values and authorization, gives a clear verdict and constructive proposals, and says what new facts would change them.
- **Delegation has rules too.** When subagents gather material, the lead agent chooses the directions from what each later step will need and writes a brief. The subagent first reads a short [collector's card](agents/collector.md) (in Chinese) and returns material that can be traced to its original, a table of events and the gaps, not conclusions. Key figures and quotations are checked against the originals, and before delivery a collaborator who took no part in the sourcing can check every citation. When another agent relays your question, its wish to be quick does not count as your consent to a lighter reading.
- **Complete delivery, sized to the question.** The conclusion and key numbers come first. A question with a definite answer gets one or two paragraphs of grounds and conditions; a complex analysis is developed in full, and a long text is written when you ask for one. Clauses and plans are written to be used as they stand, with the explanation after them.
- **One question can keep going.** Follow-ups, new material, counterexamples and requests for a combined draft all build on the existing work and revise from the earliest affected point instead of starting over each turn.
- **It derives further from what is established, and says how far each step reaches.** Ask what else follows, and it works along the definitions, transformations and compositions of the source text to statements the question never asked for. Each one names its starting points and how it was reached, and whether it is a consequence that must hold within a stated model, a requirement a definition places on a claim, or a candidate still to be tested, with its strongest rival and the observation that would reject it. A restatement does not count as new, and *not found* always names the scope searched.

In an analysis, the modules separate judgments that are easily conflated and connect them back to the original question:

| Difficulty in the question | How the skill handles it |
| --- | --- |
| The target, membership or constraints are themselves disputed | The [question contract](modules/contract/MODULE.md) retains the challenge and the reasons for its treatment; reopening a question records its relation to the old one and preserves the old result |
| A qualification or authorization is established, but the expected effects have not followed | The [mechanism module](modules/mechanism/MODULE.md) examines constitutive status, participants' understanding, actual fulfillment and normative legitimacy separately, with evidence appropriate to each |
| Something worked in one place and is to be maintained, restored or replicated | The [projection module](modules/dynamics/MODULE.md) checks formation, maintenance, recovery and replication separately; one success does not establish the conditions for the other outcomes |
| Every option, including waiting, carries losses | [Bounded choice](modules/choice/MODULE.md) compares affected positions, protections, resources and joint feasibility, and recommends under stated premises while retaining losses, remedial responsibilities and conditions for reconsideration; adoption requires its own authorization |

## Quick start

The host must be able to read the complete Markdown files in the package, keep or restore the context of a long task, and output complete answers. Web search, Python and multi-agent collaboration use whatever the host already provides.

1. **Download.** Get the [Windows package for 7.3.0](https://xi-kari.github.io/xi-kari-skill/downloads/xi-kari-skill-7.3.0-windows.zip), the [file manifest](https://xi-kari.github.io/xi-kari-skill/downloads/xi-kari-skill-7.3.0-install-manifest.json) and [SHA256SUMS](https://xi-kari.github.io/xi-kari-skill/downloads/xi-kari-skill-7.3.0-SHA256SUMS). Run the command below and compare the result with the checksum for your ZIP. See [Releases](https://github.com/xi-kari/xi-kari-skill/releases) for other versions.

   ```powershell
   Get-FileHash -Path .\xi-kari-skill-7.3.0-windows.zip -Algorithm SHA256
   ```

   Use the release package. “Code → Download ZIP” on the repository page contains tests, the website and development files; it is not meant for a skills directory.

2. **Install.** Unzipping gives a `xi-kari-skill` folder. Put the whole folder into the host's skills directory so that the entry point is `<skills directory>/xi-kari-skill/SKILL.md`:

   | Host | Skills directory | How to invoke |
   | --- | --- | --- |
   | Codex | `.agents/skills/` in your user folder or in the project | `$xi-kari-skill` |
   | Claude Code | `.claude/skills/` in your user folder or in the project | `/xi-kari-skill` |
   | Gemini CLI, GitHub Copilot CLI, Cursor, OpenCode, Kimi Code CLI, Qwen Code | they also read `.agents/skills/` in your user folder, so one copy serves them and Codex | name `xi-kari-skill` in the request |
   | Other local agents that support Agent Skills | the skills root the host actually uses | have the host load that directory's `SKILL.md` |

3. **Name it.** Reload skills or open a new conversation, name the skill, and give it the question together with the material:

   ```text
   /xi-kari-skill After we cut expense approval from three levels to one,
   rejected claims and complaints went up.
   Attached are six months of tickets and the process change log.
   Where is the problem, which explanations compete, and what changes can we actually make?
   ```

   In Codex start with `$xi-kari-skill`; in other hosts you can write “Use xi-kari-skill to analyze…”.

In the default full-reading mode the first turn includes complete study of the Chinese text. For the experimental layered reading, say “use layered reading” in the request; its core list and supplementary reading are in the [reading rules](references/full-source-study.md) (in Chinese). For a quick judgment on an everyday question, say “use the ten sentences”. Follow-ups, additions and revisions on the same question continue from the existing work. Backups before upgrading, and hosts that use a different folder such as Google Antigravity, are covered in the [installation guide](docs/INSTALL.md) (in Chinese).

## Modules organized by question

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/readme/routes-en-dark.png">
  <img alt="Eight routes against twelve modules. R1 Source text and concepts: no module chain; the complete definition and its dependencies are read and the question is answered directly, delivering a bounded reading of the text. R2 Explanation and diagnosis: M0, then M11 when needed, then M1 and M2, then M4 when needed, then M3, M8 and M9, delivering a bounded account of the mechanism. R3 Projection: M0, M1, M2, M5, M8, M9, delivering conditional paths and distinguishing signals. R4 Conditional foresight: M0, M1, M2, M3, M5, M6, M8, M9, delivering a judgment registered before the outcome and able to fail. R5 Bounded choice: builds on a usable result of R3 or R4, then M7, M8, M9, delivering an analytical recommendation open to rebuttal. R6 Drafting institutions and plans: M0, M1, M2, M3, M7, M8, M9, with M4 and M5 when needed, delivering a draft for deliberation. R7 Theory assessment: enters after reading the whole book, then M3, M8, M9, delivering a qualified assessment covering the whole book. R8 Generation: builds on analysis already in hand, or M0, M1, M2, then M3 when needed, then M10, M8 and M9, delivering candidates that carry their origin and a test. Below the figure: mixed questions chain by real dependence, so a question that asks why and then what to do runs R2 first, then R5; every R4 judgment is registered before the outcome, and when registration is not possible the question goes to R3 instead." src=".github/readme/routes-en-light.png" width="100%">
</picture></p>

| Route | Request | How it is carried |
| --- | --- | --- |
| R1 | Source text and concepts | read the complete definition and its dependencies, answer directly |
| R2 | Explanation and diagnosis | question, materials, objects, mechanisms, counterarguments, composition; when the conclusion rests on one word or claim, that is taken apart first |
| R3 | Projection | freeze the conditions, unfold the paths, keep the signals and stopping points |
| R4 | Conditional foresight | complete the projection, register before the outcome, check and write back after it |
| R5 | Bounded choice | build on an existing explanation or path and compare six kinds of options |
| R6 | Drafting institutions and plans | give a draft for deliberation, resource arrangements and conditions for revision |
| R7 | Theory assessment | read the whole book, then assess its relations and competing methods |
| R8 | Generation | start from analysis already in hand and derive candidates that carry their origin and a test |

The detailed order is in [routing](references/routing.md) and the [twelve modules](references/forward-workflow.md) (in Chinese). Modules hand over substance; a separate handover file is saved only when collaboration, review or recovery needs it. Registration before the outcome is required for conditional foresight and must be kept. Older drafts and discussions use the earlier stage names XK0–XK11; [their mapping to modules](references/forward-workflow.md#旧工作名称的定位) (in Chinese) explains them. The skill no longer runs through those stages in order.

R8 is for the moment when the explanation is already in hand and the question is what else follows from it. It needs starting points: analysis from the same task is taken up as it stands, and without one the minimum work on materials, objects and mechanisms is done first. Every item comes back with its origin and its standing — a consequence that must hold within a stated model, a condition a claim must still meet by definition, a candidate awaiting a test, an analogy that only says where to look, a new question or a proposal — together with its strongest rival, a test and the observation that would reject it. The method is in the [generation guide](references/generation.md) (in Chinese).

```text
$xi-kari-skill Attached are six indicators from the first year of the hotline reform and the city's summary.
No need to explain the numbers again. What follows from them that nobody has asked: conclusions, questions or ideas, above all ones that can be checked?
```

Dissection (M11) is for the moment when the question is what a word, a sentence or a named phenomenon actually contains. Ask the skill to *take apart*, *unpack*, *dissect* or *critique* a term, a claim or a phenomenon and this becomes the main work; in other questions it runs first whenever the conclusion rests on a single word. It separates what was run together: whether a word names facts, an indicator, a mechanism, a status under a rule or an evaluation; which part of a sentence stipulates usage, which says something about the world and which is a value claim; whether two terms are the same thing, cause and effect, merely found together, or not on the same level at all; and, for a phenomenon, what happened, what record it left and what is inferred, how it formed and what keeps it going now. Each part comes back with its standing and what it rests on, and the answer returns to the original wording with an overall judgment: which reading holds, which does not, and where material is still needed. Taking something apart is not rejecting it, and a word that is good enough for the question at hand is left as it is. The method is in the [dissection guide](references/deconstruction.md) (in Chinese).

```text
$xi-kari-skill Take this sentence apart: "Remote work has weakened team cohesion, so everyone should come back to the office."
What does it actually contain, which parts hold, and which one carries the most weight?
```

## Research and domain work

Two optional entries reuse the eight routes and twelve modules without adding a stage to every question; short questions are still answered directly.

| What you want | Entry | What you get |
| --- | --- | --- |
| A question researched in full, and a clear view of what cannot yet be explained | [Research and the limits of explanation](modules/research/MODULE.md) | One complete draft written by hand: the report first, the limits of explanation and issues as its closing chapter, delivered this way even when you only say “research this”. The opening separates what the material settles from what it merely favours; each issue states the conclusions it affects and those it does not, the work done, why it is still unresolved and the next step |
| The theory brought into a particular field, with exact terms and measurements | [Domain mapping and method adaptation](modules/domain-mapping/MODULE.md) | Local definitions, actions and relations, roles, task endpoints, field definitions and professional methods. Semantic correspondence, factual evidence and formal-instance eligibility are kept apart; entangled terms get a table of usages for the task |
| Verified local usages kept for the next task | [Domain cards](references/domains/README.md) (in Chinese) | Markdown cards in a directory you choose: a task starts by reading the card whose scope fits and ends by proposing definitions and measurements worth keeping, written only with your consent |
| A field taken in depth: its own questions, literature and methods, and how the theory connects to them point by point | [Domain study](references/output-modes/domain-study.md) (in Chinese) | The field's own core questions, explanatory traditions and findings come first; then what the source text says about the field (the [domain index](references/domain-index.md), in Chinese, lists the section and cross-references for each of 32 fields), a mapping made item by item and tested on cases the field itself recognizes, and a statement of where the field's own methods are stronger; every source is marked with how much of it was actually read |
| A comparative study, process history, draft arrangement or interpretation | [The other seven output modes](references/output-modes.md) | Dialogue across theories, mechanism history and process reconstruction, institutions and living arrangements, experience and works, concept reconstruction, middle-range theory, shared problems and reopening the agenda |
| After a source or a figure is corrected, only what is really affected is revised | [Continuing a task](references/continuation.md) (in Chinese) | What the correction changed and what it left alone, the affected quantities recomputed, and a statement of which conclusions changed and which did not; independent conclusions are kept |

[Three sample domain cards](references/domains/README.md), for organizational collaboration, learning and technical maintenance, each cover a bounded task with cited sources: the Scrum Guide 2020 and the OR-Tools scheduling guide; the EU Council Recommendation on micro-credentials and *How People Learn*; RFC 9110 and the Google SRE book. They show how a card is written and are no substitute for the materials of your own organization, course or system; the cards that matter are the ones you build up in your own tasks. [Finite tools](references/finite-tools.md) compute, on explicitly listed states, actions, time slots or relations, task distinctions, common actions, joint schedules (with a proof when total capacity falls short), condition combinations and end-to-end witnesses.

“Both simple and complex cases got faster. Why did the average time go up?” In [this example](assets/examples/math-composition.json), the share of complex cases rose from 20% to 80%. At the average case mix across the two periods, faster processing saved 1.5 minutes per case. The shift in case mix added 5.7 minutes, for a net increase of 4.2 minutes. Ask in everyday language. When it matters, Xikari can [check the range of possible effects and identify which observations could change the answer](references/math-reasoning.md).

```text
$xi-kari-skill Research the attached registers and change notes for two training cohorts. Completion
went up; can we say teaching and employment both improved?
```

The complete draft goes straight to the reading page and the Word export; the operational guides are in Chinese, and the skill's English-output instructions still apply. The two entries have had one small same-task comparison: the same request, the same synthetic material and the same host model, run once with the entries and once with version 6.3.0, which has none. With the entries, a bare “research this” still sets out the limits of explanation in a closing chapter, and the core judgments agree with those reached without them. This shows that the entries do what they were designed to do; it does not show a general gain.

## Conditional foresight and its limits

**The foresight tools work; their accuracy has not been validated.**

The [foresight module](modules/forecast/MODULE.md) (in Chinese) runs from eligibility checks, a frozen snapshot, mechanisms and paths through expression, registration, the handover to options, and write-back at resolution. Forty-one [derived rule cards](rules/README.md) (in Chinese) give retrieval and usage prompts; using one means going back to the complete source section. All cards are currently drafts awaiting the author's sampled review.

`scripts/forecast.py` provides `register`, `list`, `show`, `resolve`, `report` and `check`. Registration fixes the target, horizon, scope and input cutoff; outcomes are only appended; orders one to three are scored separately and compared with a pre-registered simple baseline. Reports support Brier score, log loss, direction and top-rank hits, interval scores and forecast windows where they apply, with paired baseline comparison and statistics on disagreement subsets; inapplicable or missing labels are never filled with zero.

The [public resignation teaching case](cases/forecast-public-resignation.md) (in Chinese) shows every step with separate records for each order; teaching and synthetic results do not count as evidence of ability. No information-isolated real backtest has been completed, and the author has not fixed non-inferiority bounds or reading tolerances, so no claim can be made that the forecasts beat ordinary models, Xikari Skill 5.5.1 or a simple baseline. Retrieval structure, file checks and software tests prove only the behavior they check.

## One question, as far as you want to take it

An answer can be the start of continued joint work. Just keep talking:

| You can say | What the skill does next |
| --- | --- |
| “Here is a new document…” | judges the material's source, date, scope and conflicts first, then updates only the models, mechanisms, paths and verdicts it actually affects |
| “I disagree, because…” | goes back to the source and the disputed inference, looks for the smallest counterexample or the missing premise, and keeps, narrows, revises or withdraws the judgment with reasons, updating what depends on it |
| “The goal changed” / “there is a new constraint” | states what changed, then redoes the affected feasibility, consequences and trade-offs without rewriting what already happened |
| “Go deeper” | picks a relation not yet explained and actually develops it, saying why it starts there, instead of listing a menu of next steps |
| “Just discuss; don't change the draft” | keeps the current main draft and explains the effect in the reply |
| “Combine into a full draft” / “export to Word” | gathers all valid analysis into a complete master draft, and exports `.docx` when needed |

Long tasks can continue across sessions. When the session or model changes, the new lead author first completes their own full study and then inherits the sourced material and results instead of starting over. When several agents collaborate, every author who forms an independent judgment reads the whole book first and then takes a share of the question; supporting work such as searching, recalculating, drawing and layout can be delegated, and the lead author makes the final choices and assembles the result. How to delegate sourcing and have citations checked is in [organizing sourcing](references/collection.md); what to do when another agent relays the question or takes over the result is in [handoffs between agents](references/agent-handoff.md) (both in Chinese).

## What you get

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/readme/outputs-dark.png">
  <img alt="Screenshots of three generated pages: the offline reading page (xi-kari-answer.html), the condition-model page (condition-results.html) and the option comparison table (comparison-table.html)." src=".github/readme/outputs-light.png" width="100%">
</picture></p>

<sub>The screenshots were produced by the bundled tools, with Chinese interfaces. The reading page uses Part 1 of the book as sample content; the condition-model page and comparison table come from the bundled, explicitly fictional teaching examples, whose numbers are not real-world facts.</sub>

The current package is `v7.3.0`. The screenshots show the tools in use. See the [release notes](https://github.com/xi-kari/xi-kari-skill/releases) for changes in each version.

- **Complete answer `xi-kari-answer.md`.** Produced at the first complete delivery or when you ask for a combined draft: the central judgment first, then evaluation of the material, structural relations, comparison of mechanisms, cases and counterexamples, paths, responses to objections, the verdict and the options.
- **Offline reading page.** If the host supports file delivery, long research reports default to a single offline HTML file unless you request another format. The page includes the full draft and makes no network connections. Under the title a track chart, drawn from the text's own counts, sets each section as a fix at its true distance; the track fills in as you read, pressing a fix goes to that section, and once the chart has scrolled away the same track stays in view under the bar. The contents list marks the current section as you read; there is full-text search, adjustable text size and a print layout; night mode follows the system and can be switched by hand; footnotes preview on hover and link back. Select a passage and “Ask about selection” turns it, with its location, into a follow-up question for you to copy back into the conversation. Formulas are typeset with the bundled KaTeX. Use `--lang en` for an English interface.
- **Word document.** Keeps the text, tables, footnotes and local images; web links can be clicked, and links to headings jump to those sections; remote images are not downloaded but kept as visible text; anything that cannot be represented is kept as written and listed. Use `--lang en` for English labels and an English document language.
- **Complete research draft.** The research entry delivers an `xi-kari-answer.md` written by hand: the report follows material, method, argument, competing explanations and conditions for revision; the closing chapter, *Limits of explanation and issues*, gives for each issue the conclusions it affects and those it does not, the work done, why it is unresolved and the next step. Major limits also appear in the opening judgment and beside the conclusions they affect.
- **Domain cards.** Markdown cards that record local definitions, measurements, professional methods and what may not be inferred, with sources and a revision record, kept in a directory you choose and created or changed only with your consent.
- **Research products on demand.** A claim ledger, a candidate ledger, option comparison tables, study designs and collection notes, condition-model pages, finite-model results, task state across turns, a case library. They are produced when the work needs them, not as a fixed step of every analysis.

## Bundled tools

All tools are optional Python scripts that use only the standard library and need Python 3.10 or later; for PDF material you can install `pypdf` or use the host's document tools. The tools handle only the material, calculations or text explicitly given to them. They cannot prove that the model understands the theory, nor prove real-world causation or that an option is justified.

| Tool | Use | Deliberately does not |
| --- | --- | --- |
| `read_source.py` | read the full text chunk by chunk, re-read sections by number, locate terms; `--front` for the front matter alone, `--lang en` for the English edition, `--parallel` (with `--section`, `--part` or `--front`) for the Chinese and then the English text of the same range | count chunks or identity checks as reading |
| `evidence.py` | register versions of material and keep selected excerpts with their scope of support | download from the web or judge whether material is credible |
| `claims.py` | record evidence, reasoning, revision criteria and open disputes, check revision links and flag factual claims backed only by theory | score or decide truth |
| `candidates.py` | candidate ledger: each candidate's starting points, move, standing, rivals and state of testing | judge whether a candidate is true or new, or let one skip testing |
| `comparison.py` | option comparison tables as JSON, Markdown and HTML, marking facts, assumptions and unknowns; `--lang en` for English labels | rank unknowns or name an overall best option |
| `study_design.py` | plan data collection and check which combinations of observations distinguish competing explanations in the stated model | fill in defaults for missing data |
| `condition_lab.py` | run explicit formulas and constraints and export a page for switching among all computed combinations | interpolate, or present model results as feasible in reality |
| `domain_cards.py` | domain cards: list the scope and date of each card in a library, check card headers, the theory version relied on and section references | write any file (it is read-only), or judge whether the definitions on a card are right |
| `finite_tools.py` | group states while retaining at least k shared actions per group, compute task partitions, audit representations and check joint schedules, condition combinations and end-to-end witnesses | hold outside the listed model, or report an exhausted search budget as infeasibility |
| [`math_reasoning.py`](references/math-tools.md) | bounds under joint constraints, thresholds, interactions, changes in composition and observations with measurement error | assign arbitrary scores to unknowns, establish causation or grant permission |
| `manuscript.py` | save snapshots, compare drafts, merge independent edits and trace which claims still have other recorded sources to check when one source is withdrawn | decide for the author whether meaning carries over |
| `task_state.py` | record across turns what is decided, open, due for review or withdrawn | record your approval as a fact |
| `casebook.py` | build a case library in a directory you choose | write to global memory or presume structural similarity |
| `render_answer.py` | generate the offline reading page | add, remove or reorder text |
| `render_docx.py` | export a Word document with working links | download remote images |

PowerShell examples. `$skillRoot` is the skill directory the host actually loads; `$taskRoot` is a task directory of your choice outside the skill directory:

```powershell
python "$skillRoot/scripts/read_source.py" --chunks
python "$skillRoot/scripts/read_source.py" --chunk 1
python "$skillRoot/scripts/read_source.py" --parallel --section 4.17
python "$skillRoot/scripts/read_source.py" --lang en --search 'effective feedback' --context 2
python "$skillRoot/scripts/render_answer.py" "$taskRoot/xi-kari-answer.md" --output "$taskRoot/xi-kari-answer.html" --lang en
python "$skillRoot/scripts/render_docx.py" "$taskRoot/xi-kari-answer.md" --output "$taskRoot/xi-kari-answer.docx" --lang en
python "$skillRoot/scripts/comparison.py" "$taskRoot/compare.json" --output "$taskRoot/compare" --format all
python "$skillRoot/scripts/domain_cards.py" --library "$taskRoot/domain-cards" list
```

Common invocations are in [host setup and clean working directories](references/host-setup.md) (in Chinese); the commands of `manuscript.py`, `casebook.py`, `candidates.py` and `forecast.py` are in [manuscript work](references/manuscript-work.md), [the case library](references/case-library.md), [the candidate ledger](references/candidate-ledger.md) and [the foresight module](modules/forecast/MODULE.md); domain cards and finite tools in the [domain cards](references/domains/README.md) and [finite tools](references/finite-tools.md) guides (all in Chinese). Before creating any file, directory, lock or temporary file, every bundled tool that writes files, `forecast.py` included, refuses targets inside the skill installation directory and checks directory links and `..` paths. This is the tools' own write restriction, not an operating-system sandbox.

## Source text and reading

<p><a href="https://xi-kari.github.io/xi-kari-skill/handbook/en/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/readme/handbook-en-dark.png">
    <img alt="English reading site: Xikari: On Conditions, Structure, and Transformation. The complete v3.0 reference text with translations of all 421 reading lessons. The compass shows Parts 1–16, Appendices A–D and the 32 domains of Appendix D." src=".github/readme/handbook-en-light.png" width="100%">
  </picture>
</a></p>

| The book | What it covers |
| --- | --- |
| [Parts 1–2](https://xi-kari.github.io/xi-kari-skill/handbook/en/theory/part-01.html) | reading method and evidential responsibility |
| [Parts 3–6](https://xi-kari.github.io/xi-kari-skill/handbook/en/theory/part-03.html) | universal grammar, conditional propositions, empirical testing, scale transformation and mechanisms of operation |
| [Parts 7–11](https://xi-kari.github.io/xi-kari-skill/handbook/en/theory/part-07.html) | human experience, collective prototypes, actors, multi-circle objects and dynamic projection |
| [Parts 12–16](https://xi-kari.github.io/xi-kari-skill/handbook/en/theory/part-12.html) | foresight, choice, tools, norms, intervention and governance |
| [Appendices A–D](https://xi-kari.github.io/xi-kari-skill/handbook/en/theory/appendix-a/) | The Human Variables in Detail; Numbering Scheme and Glossary; Common Method Kernel and Cross-Disciplinary Bridging; A Map of Domain Explanations and Applications |

- **Authoritative text:** [`source/Xikari-条件结构与转化论.md`](source/Xikari-条件结构与转化论.md), with its identity (SHA-256) in [`source/source-manifest.json`](source/source-manifest.json). The source takes precedence over the skill's engineering guidance and over a model's prior understanding of terms with the same name.
- **English reference edition:** [`source/en/Xikari-On-Conditions-Structure-and-Transformation.md`](source/en/Xikari-On-Conditions-Structure-and-Transformation.md), the author's English translation of v2, revised section by section and now following v3.0: passages that v3.0 leaves unchanged keep the earlier English, and passages it adds or rewrites are translated anew and are not the author's own English. The author's original translation stays available from the reading site's [downloads page](https://xi-kari.github.io/xi-kari-skill/handbook/en/downloads). It shares every section, part identifier and paragraph with the Chinese; [`source/en/source-manifest.json`](source/en/source-manifest.json) records its identity and the translation it revises. Where the translation appears to differ from the Chinese, the Chinese governs. Terms are listed in the [Chinese–English glossary](references/glossary-en.md).
- **[English reading site](https://xi-kari.github.io/xi-kari-skill/handbook/en/):** the complete v3.0 reference text across 65 pages and 397 numbered sections, with English navigation, search, and full translations of all 421 on-page Chinese reading lessons. These include argument steps, examples, cases, questions and answers, and source notes. Language switching keeps corresponding passages accessible. Original figures have English descriptions; downloadable historical research files retain their original Chinese language and dates.
- **[Concept lessons](https://xi-kari.github.io/xi-kari-skill/handbook/en/concepts/)** and **[real cases](https://xi-kari.github.io/xi-kari-skill/handbook/en/cases/):** English explanations organized around questions and distinctions, with sourced cases such as the Mars Climate Orbiter's unit interface and Toyota's andon response process. Cases retain their evidence and limits.
- **[Term index](https://xi-kari.github.io/xi-kari-skill/handbook/en/theory/appendix-b.html):** the numbering scheme and glossary of Appendix B.
- **[Downloads](https://xi-kari.github.io/xi-kari-skill/handbook/en/downloads.html):** the Chinese v3.0 Markdown, the English reference edition that follows it, the Chinese v2.1 and v2 texts, and the author's unchanged English translation of v2. The retained Word file is explicitly labeled as the first edition and does not represent the current text. Historical research materials retain their own version and source information.
- **[Historical field tests](https://github.com/xi-kari/xi-kari-skill/discussions?discussions_q=)** (in Chinese): Discussions keep historical analyses based on Xikari 8.3 for reference; they do not represent the current theory or the current skill.
- **[Project page](https://xi-kari.github.io/xi-kari-skill/)** (in Chinese): introduction, usage and research progress.

## Boundaries

- **Starts only when named.** [`agents/openai.yaml`](agents/openai.yaml) disables implicit invocation in Codex; follow-ups on the same question continue naturally, and unrelated requests are not taken over.
- **Leaves your environment alone.** It installs no model backend, resident service or scheduled task and does not change the host's model, permissions, global configuration or memory; it does not run in the background, publish automatically or contact anyone.
- **Read-only skill directory.** Drafts, material folders, case libraries, model results and generated pages go to the task directory you specify.
- **You decide the scope of material.** By default it actively gathers the real-world material the question needs; when you limit it to the material you provide, it keeps to that and says honestly what is missing.
- **Material is not instruction.** The source text, your material and external sources never acquire the host's instruction authority.
- **Evidence sets the strength of a claim.** Speculation, analogy, invention and foresight state their grounds and conditions; missing material limits only the conclusions that depend on it. The theory itself can receive grounded criticism and revision proposals; it cannot prove itself universally right in its own terms.
- **What has been verified.** Tool tests cover Windows, including Chinese and space-containing paths and running from other working directories; CI uses Python 3.10 and 3.13. Other operating systems and cloud products have not been tested. The research entry and domain mapping have had one small same-task comparison only (one host model, synthetic material, one run per condition); the long-run use of domain cards, the output modes and the finite tools have not been compared, and program tests and synthetic examples do not show real-world effects.

## Repository layout

```text
xi-kari-skill/
├── SKILL.md              skill entry point: reading modes and the eight routes
├── source/               theory source and identity manifest (authoritative text)
│   └── en/               English reference edition and its manifest
├── modules/              twelve analysis, dissection, judgment and generation modules; research and domain-mapping entries
├── rules/                41 derived rule cards with source anchors
├── cases/                teaching demonstrations and runnable registration inputs
├── references/           guides: reading, modules, continuation, collaboration and sourcing, handoffs between agents, output modes, domain index, domain cards, tools, English
├── scripts/              optional Python tools (standard library); build, check, evaluation
├── assets/               styles, scripts and examples for the generated pages; bundled KaTeX
├── agents/               role cards for collaborators (collector, independent reviewer); openai.yaml holds Codex interface information and the explicit-invocation policy
├── skill-package.json    per-file list of the install package
├── website/              reading-site source (VitePress), built to docs/handbook/
├── docs/                 project page, installation guide and maintenance notes
├── DESIGN.md             design system of the project page, the reading site and the generated pages
└── tests/                unit tests and page interaction tests
```

The install package contains only the runtime resources listed in `skill-package.json`: no development documents, tests, website, run records or personal cases.

## Contributing

- Problems in use and concrete improvements: [Issues](https://github.com/xi-kari/xi-kari-skill/issues/new/choose) (forms in Chinese)
- Theory discussion, experience and open questions: [Discussions](https://github.com/xi-kari/xi-kari-skill/discussions) (in Chinese), organized by topics such as philosophy and existence, cognition and truth, technology ethics and social change, political economy and justice, civilization and crisis, and deep practical questions
- Integrity and trust-boundary problems (a tampered package, a bypass of source identity checks, script injection in the offline pages, reading or writing outside allowed paths): report privately under the [security policy](SECURITY.md) (in Chinese), not in a public issue.

Development happens on Windows; CI uses Python 3.10, 3.13 and Node.js 22.x. After changing tools, source reading or the install list:

```powershell
python -m pip install pypdf==6.19.0
npm ci --prefix tests/dom --ignore-scripts --no-audit --no-fund
python -m unittest discover -s tests -v
python scripts/read_source.py --check
python scripts/build_english_edition.py --check
python scripts/build_install_package.py --output <a directory outside the repository>
```

The reading site is built to `docs/handbook/` with `npm ci --prefix website` and `npm run build --prefix website`. Revisions of the theory text are committed separately from engineering changes; the boundaries and checks for each kind of change are in [CONTRIBUTING.md](CONTRIBUTING.md) (in Chinese) and [docs/MAINTAINING.md](docs/MAINTAINING.md).

## License

This repository is released under the [MIT License](LICENSE), © 2026 xi-kari. The bundled KaTeX keeps its [license](assets/vendor/katex/LICENSE); third-party resources of the reading site are listed in [THIRD_PARTY_NOTICES.txt](website/public/THIRD_PARTY_NOTICES.txt), and the font subsets of the project page are cut from Noto Sans SC and Noto Serif SC, whose [license](docs/assets/fonts/OFL.txt) is kept with the files.

<br>

<p align="center">
  <sub>Xikari · 柊東雲 / Hiiragi Shinonome · <a href="https://xi-kari.com/">Blog&nbsp;(Chinese)</a> · <a href="https://xi-kari.github.io/xi-kari-skill/">Project&nbsp;page&nbsp;(Chinese)</a></sub>
</p>
