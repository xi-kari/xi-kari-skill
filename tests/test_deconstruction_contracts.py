import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lint = load('lint_derived')
metrics = load('answer_metrics')

INSTRUCTIONS = (['SKILL.md', 'AGENTS.md', 'CONTRIBUTING.md', 'agents/reviewer.md', 'agents/openai.yaml']
                + sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / 'references').rglob('*.md'))
                + sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / 'modules').glob('*/MODULE.md')))
CUTS = [('拆词', '分所指'), ('拆词', '分角色'), ('拆词', '找折叠'), ('拆词', '查专门条件与强度'), ('拆词', '查来路'),
        ('拆关系', '定关系种类'), ('拆关系', '定依赖与条件'), ('拆关系', '对齐尺度与位置'),
        ('拆现象', '分三件事'), ('拆现象', '排结构位置'), ('拆现象', '分过程'), ('拆现象', '分版本与分项'),
        ('拆现象', '分人与责任')]
IDENTITIES = ['用法规定', '事实描述', '因果说法', '模型内关系', '规则下的地位', '价值主张', '行动要求', '比喻或类比']


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def table_rows(text, heading):
    block = text.split(heading + '\n', 1)[1].split('\n## ', 1)[0]
    return [line for line in block.splitlines() if line.startswith('| ')][2:]


def section(text, heading):
    match = re.search(r'^#+ ' + re.escape(heading) + r'\s*\n(.*?)(?=^#{1,3} |\Z)', text, re.M | re.S)
    if match is None:
        raise AssertionError(f'missing section: {heading}')
    return match.group(1)


def cut_rows(module):
    return [line for line in section(module, '步骤与判断').splitlines() if line.strip().startswith('| ')][2:]


class RouteAndModuleTests(unittest.TestCase):
    def test_entry_lists_twelve_modules_and_the_last_is_dissection(self):
        modules = table_rows(read('SKILL.md'), '## 十二个方法模块')
        self.assertEqual(len(modules), 12)
        link = re.search(r'\[M(\d+) ([^\]]+)\]\(([^)]+)\)', modules[-1])
        self.assertEqual((link.group(1), link.group(2), link.group(3)), ('11', '解构', 'modules/deconstruct/MODULE.md'))
        meta = lint.metadata(read(link.group(3)))
        self.assertEqual((meta['id'], meta['title']), ('M11', '解构'))

    def test_explanation_route_takes_the_module_and_other_routes_call_it_in_prose(self):
        skill = table_rows(read('SKILL.md'), '## 八条问题路由')
        routing = table_rows(read('references/routing.md'), '## 八条路线')
        self.assertIn('M0 → M11（需要时）→ M1 → M2', skill[1])
        self.assertIn('M0 → M11（按需）→ M1 → M2', routing[1])
        for rows in (skill, routing):
            for index in (0, 2, 3, 4, 5, 6, 7):
                self.assertNotIn('M11', rows[index])
        for text in (read('SKILL.md'), read('references/routing.md')):
            self.assertRegex(text, r'R7 比较两套理论时，同一个词在两边指的是不是同一个对象')

    def test_dissection_keeps_its_work_apart_from_neighbouring_work(self):
        skill, routing = read('SKILL.md'), read('references/routing.md')
        for term in ('走 R2，以 M11 为主要工作', 'M0 → M11 → M8 → M9', '拆开不等于否定', '仍走 R1', '用领域映射',
                     '用概念重构', '承重的词'):
            self.assertIn(term, skill)
        for term in ('走 R2，以 M11 为主要工作', 'M0 → M11 → M8 → M9', '是 R1', '是领域映射', '是概念重构', '是 R8',
                     '用词对当前任务够用时不运行', '现象在取得材料之后拆'):
            self.assertIn(term, routing)

    def test_no_instruction_still_counts_eleven_modules(self):
        for path in INSTRUCTIONS:
            with self.subTest(path=path):
                self.assertNotRegex(read(path), r'十一个(?:方法)?模块|十一个基础方法|十一个 `modules|M0—M10(?!、)')

    def test_neighbouring_modules_know_about_dissection(self):
        for path, term in (('modules/contract/MODULE.md', '走 R2 并以 M11 为主要工作'),
                           ('modules/evidence/MODULE.md', '按各部分分别取材'),
                           ('modules/object-state/MODULE.md', '分清所指，再界定对象'),
                           ('modules/mechanism/MODULE.md', '承重的总括词'),
                           ('modules/critique/MODULE.md', '有没有把拆开当作否定或把拆出来当作成立'),
                           ('modules/compose/MODULE.md', '拆法名称不进正文'),
                           ('modules/generate/MODULE.md', 'M11 拆出的各部分'),
                           ('modules/domain-mapping/MODULE.md', '不凭来源确定本地用法'),
                           ('modules/research/MODULE.md', 'M0—M11'),
                           ('agents/reviewer.md', '有没有把拆开写成否定，或把拆出来写成成立'),
                           ('references/forward-workflow.md', '被拆出来不等于成立，也不等于不成立'),
                           ('references/task-routes.md', 'M0—M11 是十二个基础方法入口'),
                           ('references/continuation.md', 'M11 保留原话'),
                           ('references/critique-and-invention.md', '先按[解构指南](deconstruction.md)拆开'),
                           ('references/problem-exploration.md', '[解构指南](deconstruction.md)'),
                           ('references/output-modes/concept-reconstruction.md', '[解构指南](../deconstruction.md)'),
                           ('references/full-source-study.md', '按 M11 的“分人与责任”'),
                           ('AGENTS.md', '八条路由与十二个模块')):
            with self.subTest(path=path):
                self.assertIn(term, read(path))


class ModuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = read('modules/deconstruct/MODULE.md')
        cls.meta = lint.metadata(cls.text)

    def test_module_has_the_shared_sections(self):
        self.assertEqual(re.findall(r'^## (.+)$', self.text, re.M),
                         ['用途与输入', '步骤与判断', '交接物与模板', '停止与降级',
                          '教学例，不作经验证据', '常见误用', '工具与相关指南'])
        self.assertLessEqual(len(self.text.splitlines()), 300)

    def test_every_cut_names_the_source_distinction_it_uses(self):
        rows = cut_rows(self.text)
        self.assertEqual([(row.split('|')[1].strip(), row.split('|')[2].strip()) for row in rows], CUTS)
        for row in rows:
            with self.subTest(cut=row.split('|')[2].strip()):
                anchors = lint.references(row.split('|')[4])
                self.assertTrue(anchors)
                for anchor in anchors:
                    self.assertTrue(any(anchor == declared or anchor.startswith(declared + '.')
                                        for declared in self.meta['reading']),
                                    f'§{anchor} is cited by a cut but not in the module reading')

    def test_identities_and_the_discipline_of_the_steps_are_stated(self):
        steps = section(self.text, '步骤与判断')
        for label in IDENTITIES:
            self.assertIn(label, steps)
        for term in ('不先改写', '不替说话人削弱或加强', '不逐项走完', '只用于人类事务', '补读第七部分全文',
                     '不由原话的语气决定', '并列保留', '有独立依据的部分不随之降级', '拆开不等于否定',
                     '普通用法仍然有效的，明确作此判断', '按 M8 实际攻击一次'):
            self.assertIn(term, steps)
        intro = self.text.split('## 用途与输入', 1)[0]
        for term in ('只是操作称呼，不是新的理论概念', '仍由它自己的依据决定'):
            self.assertIn(term, intro)

    def test_module_says_when_not_to_take_things_apart(self):
        limits = section(self.text, '停止与降级')
        for term in ('再拆下去不改变当前任务的答案时停下', '用领域方法', '先让活动完成', '拒绝不记为对他不利的证据',
                     '拆的是说法，不是说话的人', '保持待查', '都不提高任何一部分的支持'):
            self.assertIn(term, limits)
        use = section(self.text, '用途与输入')
        for term in ('仍走 R1', '领域映射', '概念重构', '现象在 M1 取得材料之后拆', '写明这些用法是设想的'):
            self.assertIn(term, use)

    def test_teaching_example_is_marked_and_does_not_assert_an_outcome(self):
        example = section(self.text, '教学例，不作经验证据')
        for term in ('设为', '用法规定', '事实描述', '因果说法', '价值主张', '同一回事说了两遍', '待查',
                     '规定不能代替这份记录', '在总时长确实下降之外还须有比较', '哪一部分都不能写成'):
            self.assertIn(term, example)


class GuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = read('references/deconstruction.md')
        cls.meta = lint.metadata(cls.text)
        manifest = json.loads(read('source/source-manifest.json'))
        cls.units = lint.source_units(read('source/' + manifest['source_file']))

    def test_every_cut_has_method_yield_and_idle_form(self):
        for family, label in CUTS:
            with self.subTest(cut=label):
                body = section(self.text, label)
                for term in ('做法', '产出', '空转'):
                    self.assertIn(term, body)
        self.assertEqual(re.findall(r'^## (拆.+)$', self.text, re.M), ['拆词', '拆关系', '拆现象', '拆到哪里为止'])

    def test_guide_cites_what_the_module_cites(self):
        for row in cut_rows(read('modules/deconstruct/MODULE.md')):
            label = row.split('|')[2].strip()
            for anchor in lint.references(row.split('|')[4]):
                with self.subTest(cut=label, anchor=anchor):
                    self.assertTrue(any(declared == anchor or declared.startswith(anchor + '.')
                                        or anchor.startswith(declared + '.')
                                        for declared in self.meta['anchors']))

    def test_identity_table_uses_the_module_vocabulary(self):
        identities = [row.split('|')[1].strip() for row in table_rows(self.text, '## 八种身份')]
        self.assertEqual(identities, IDENTITIES)

    def test_literal_quotations_carry_the_discipline(self):
        quotes = lint.original_quotes(self.text)
        cited = {anchor for quote in quotes for anchor in quote['anchors']}
        self.assertLessEqual({'2.2', '1.10', '5.10.2', '4.17.1', '14.1', '2.8', '16.14', '3.5.5', '2.3', '3.4',
                              '1.8', '3.6', '6.10.1', '7.2', '2.4.3', '1.5.2'}, cited)
        for quote in quotes:
            with self.subTest(quote=quote['text']):
                compact = lint.compact_whitespace(quote['text'])
                self.assertTrue(any(compact in lint.compact_whitespace(self.units[anchor])
                                    for anchor in quote['anchors']))

    def test_guide_refuses_rejection_by_dissection_and_judging_the_speaker(self):
        for term in ('拆开不是否定', '不指任何一个哲学流派的方法', '只组织用法', '不是每句话都该拆',
                     '拆的是说法，不是说话的人', '不造新词替换旧词', '不强求每次都有批评',
                     '不替说话人挑一种最容易驳倒或最容易成立的', '拆出的部分数量、层数和术语都不提高任何一部分的支持',
                     '不能写成“志愿者没有责任心”', '也不能写成“与热情无关”'):
            self.assertIn(term, self.text)

    def test_gaps_found_in_trial_use_stay_closed(self):
        for path, terms in (
                ('SKILL.md', ('用户没有说明时看材料', '是拆词和拆说法的顺序', '前后各做一次')),
                ('references/routing.md', ('M11 头部 `reading` 的全部小节', '是拆词和拆说法的顺序', '前后各做一次',
                                           '只给了一个词或一句话的先交付拆解')),
                ('modules/deconstruct/MODULE.md', ('两样都拆', '在 M1 前后各做一次', '这次攻击对准拆解本身',
                                                   '用户点名要求拆解时照常进行', '一句不知道谁在什么场合说的话',
                                                   '只描述谁在做、谁离开、哪个位置空着时，不必补读')),
                ('references/deconstruction.md', ('两样都拆', '不另设一种身份', '用户点名要求拆解时照常拆',
                                                  '规定不代替记录，记录不代替比较'))):
            text = read(path)
            for term in terms:
                with self.subTest(path=path, term=term):
                    self.assertIn(term, text)

    def test_guide_says_how_criticism_names_its_standard(self):
        body = section(self.text, '用于批判')
        for term in ('对方自己的前提', '评价者另行采用的前提', '事实材料', '外部评价', '站得住'):
            self.assertIn(term, body)


class PackagingTests(unittest.TestCase):
    def test_new_resources_ship_and_every_listed_file_exists(self):
        files = json.loads(read('skill-package.json'))['files']
        for name in ('modules/deconstruct/MODULE.md', 'references/deconstruction.md'):
            self.assertIn(name, files)
        self.assertEqual(len(files), len(set(files)))
        for name in files:
            with self.subTest(file=name):
                self.assertTrue((ROOT / name).is_file())

    def test_english_working_notes_name_the_module_and_its_vocabulary(self):
        text = read('references/english.md')
        for term in ('| M11 解构 | M11 Dissection |', 'stipulated usage', 'causal claim', 'value claim',
                     'load-bearing word', 'everyday sense'):
            self.assertIn(term, text)
        for family, label in CUTS:
            self.assertIn(label, text)
        for label in IDENTITIES:
            self.assertIn(label, text)

    def test_module_code_counts_as_an_internal_code(self):
        found = metrics.measure('先按 M11 拆开，再交 M2。M12 不是模块。')['internal_codes']
        self.assertEqual(found, ['M11', 'M2'])


if __name__ == '__main__':
    unittest.main()
