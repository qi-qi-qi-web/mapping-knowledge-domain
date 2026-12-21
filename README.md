# ED-ConsultKG

**急诊全流程会诊知识图谱**（Emergency Department full-process Consultation Knowledge Graph）。

当前状态：**M1 可审计种子完成 / 4 个主诉（胸痛、呼吸困难、腹痛、发热）+ ESI v4 五级**；规模化路线按 PLAN v0.3.1 推进，**M2-01 数据集许可/版本审计已完成**（PrimeKG 结论为 `hold`，不进入构建），M2-02 Schema v0.3 待启动。当前 135 实体、177 事实，全部 `ai-draft`，未经临床专家审核；只用于研究与智能体检索实验，**不得用于真实患者诊疗**。

## 这是什么

- 一个**流程感知**的急诊知识图谱 Schema：分诊 → 检查 → 鉴别 → 多学科会诊 → 处置 → 转归；
- 一个**来源可审计**的胸痛/呼吸困难/腹痛/发热种子图谱：每条事实带来源、章节定位、原文短引文、审核状态；
- 一个**零第三方依赖**的工具链：Schema/数据校验、引文审计、来源核验、查询 CLI、单元测试、CI；
- 一份**可持续构建**的治理文档：[`Agent.md`](Agent.md)、[`docs/PLAN.md`](docs/PLAN.md)、[`DEVLOG.md`](DEVLOG.md)、[`TODO.md`](TODO.md)。

## 不是什么

- 不是临床决策系统，不提供诊断/治疗建议；
- 不是“大规模”图谱：当前只有 4 个主诉 + 两套分诊量表；
- 不是 LLM 自动抽取产物：当前为人工按来源抽取，逐条引文审计；
- 不包含 MIMIC/患者数据、不包含指南全文、**不做中国四级与 ESI 五级的互相映射**。

## 快速开始

要求 Python ≥3.10，无第三方依赖。

```bash
# Windows PowerShell 建议先设置 UTF-8
$env:PYTHONUTF8=1

# 校验 Schema/来源/实体/事实
python -m edkg validate --strict

# 查看规模与质量指标
python -m edkg stats

# 查询主诉路径（文本 / JSON）
python -m edkg query --complaint 胸痛
python -m edkg query --complaint 呼吸困难
python -m edkg query --complaint 腹痛
python -m edkg query --complaint 发热
python -m edkg query --complaint 胸痛 --json
# 只看法定量表之一（两套量表独立，不互映射）
python -m edkg query --complaint 胸痛 --scale cn_4level_2018
python -m edkg query --complaint 胸痛 --scale esi_v4_2005

# 测试
python -m unittest discover -s tests -v

# 联网核验来源与引文（发布前；企业 TLS 根不完整时可加 --cafile <PEM>）
python scripts/verify_sources.py
python scripts/audit_quotes.py
```

## 仓库结构

```text
Agent.md                    构建行为准则（数据真实性/审核/提交/DoD）
DEVLOG.md                   变更记录
TODO.md                     分阶段待办
docs/PLAN.md                总体构建方案、路线图、评估
docs/SCHEMA.md              Schema 人读说明
docs/MVP.md                 急诊 4 主诉 MVP 说明
docs/research/              原始研究报告 + 图（设计输入，非数据源目录）
schema/edkg.schema.json     Schema v0.2
data/registry/sources.json  来源登记与核验记录
data/registry/icd10.json    WHO ICD-10 逐病种编码映射（9 条）
data/registry/datasets.json 大规模数据集许可/版本/校验和/导入决策（M2-01，5 个候选）
data/kg/entities.jsonl      实体（135）
data/kg/facts.jsonl         事实（177，带 provenance）
edkg/                       校验/查询/统计 CLI
edkg/quality.py             M1-05 分层抽样、评审校验、指标/gate
edkg/neo4j.py               Neo4j CSV/Cypher 导出
edkg/neo4j_cases.py         10 个 Cypher 用例的 JSONL 参考实现
queries/                    10 个只读 Cypher 用例 + 固定参数/期望结果
neo4j/                      生成的 import CSV、setup/import Cypher
evaluation/m1-05/           round 3 评审样本/包/报告 + round 1/2 历史记录
scripts/                    来源核验、引文审计、Neo4j 导出/校验、质量评估
tests/                      68 项单元测试
.github/workflows/ci.yml    离线 CI
```

## 数据真实性

当前登记七份**已核验、可访问**的来源：六份进入事实（三份中文/ESI + 三份 MSD），WHO ICD-10 仅用于编码映射：

| 来源 | 链接 | 用途 |
|---|---|---|
| 急性胸痛急诊诊疗专家共识（2019） | http://mc.cem.org.cn/rhtml/20190402/index.htm | 胸痛病因、危险分层、检查、治疗、胸痛中心 |
| 急诊预检分诊专家共识（2018） | http://mc.cem.org.cn/rhtml/20180606/index.htm | 中国四级分诊、响应时限、分区 |
| AHRQ ESI v4 Implementation Handbook（2005，公有领域） | https://permanent.access.gpo.gov/lps46616/lps46616/www.ahrq.gov/research/esi/esihandbk.pdf | ESI 五级、资源需求、危险区规则 |
| WHO ICD-10-WHO Version for 2019 (COVID-19 expanded) | https://icd.who.int/browse10/2019/en | 9 个胸痛病种的逐条编码映射；仅短引文 + GetConcept 链接 |
| MSD 诊疗手册专业版：呼吸困难 | https://www.msdmanuals.cn/professional/pulmonary-disorders/symptoms-of-pulmonary-disorders/dyspnea | 呼吸困难病种、表现、检查 |
| MSD 诊疗手册专业版：急性腹痛 | https://www.msdmanuals.cn/professional/gastrointestinal-disorders/acute-abdomen-and-surgical-gastroenterology/acute-abdominal-pain | 腹痛病种、表现、检查、处置 |
| MSD 诊疗手册专业版：发热 | https://www.msdmanuals.cn/professional/infectious-diseases/biology-of-infectious-disease/fever | 发热病种、表现、检查、经验性治疗 |

- 只保存**短引文 + 章节定位**，不转载全文/PDF（AHRQ 公有领域，但仍只存抽取事实）；MSD 页面为版权内容，仅保存支撑事实的短引文并注明来源，不转载全文；
- 非 `verified` 来源只登记、**不进入事实**：MIMIC-IV-ED 为 `access_controlled`，DDXPlus/TriageAgent/PrimeKG 为 `candidate`；WHO ICD-10 已核验，仅用于编码映射、不进入事实。M2-01 已建立 [`data/registry/datasets.json`](data/registry/datasets.json)：PrimeKG 数据集级元数据为 CC0 1.0（11 个文件 / 20 个上游数据集），但上游含受限/非商业来源，**导入决策 `hold`、不进入构建**；详见 [`docs/PLAN.md`](docs/PLAN.md) §5.5；
- 报告中的 arXiv/数据集引用未逐条核验，不作为数据源；见 [`docs/research/README.md`](docs/research/README.md)；
- 事实只能引用 `verified` 来源；`python scripts/audit_quotes.py` 逐条回查原文（当前：事实 177/177 + ICD-10 9/9 通过）。
- **中国四级与 ESI 五级分别建模，不互映射**；查询默认分组展示，也可用 `--scale` 只看一套。

## 当前质量指标

| 指标 | 结果 |
|---|---|
| Schema 校验（strict） | 0 错误 / 0 警告 |
| 实体 / 事实 | 135 / 177 |
| provenance 完整率 | 100% |
| 重复三元组 | 0 |
| 引文审计 | 事实 177/177 + ICD-10 9/9 命中 |
| 开放来源核验 | 7/7 HTTP 200 |
| Neo4j/Cypher 导出 | 135 节点 / 177 关系 / 14 谓词；10 个用例离线校验通过（未在真实 Neo4j 实例执行） |
| M1-05 质量评估包 | round 3 智能体团队内部评审 gate 通过：A 18/2/0（90%）、B 19/1/0（95%）、κ 0.6429、unanimous correct 18/20；**内部 AI 质量评审，不是临床验证** |
| M2-01 数据集审计 | `datasets.json` 5 个候选全部 hold/local-only；PrimeKG 11 文件 / 20 上游；数据集级 CC0、上游限制未清，**不进入构建** |
| 单元测试 | 68 项通过 |
| CI（GitHub Actions） | [见 Actions](https://github.com/qi-qi-qi-web/mapping-knowledge-domain/actions) |
| 临床审核 | **未做**（全部 ai-draft） |

- Neo4j 导出：`python scripts/export_neo4j.py --out neo4j`；离线校验：`python scripts/verify_neo4j_queries.py`；用例说明见 [`queries/README.md`](queries/README.md)。本机未安装 Neo4j，未在真实实例上执行导入。
- M1-05 质量评估：`python scripts/m1_05_sample.py` 生成 20 条分层样本；两名独立评审者（人类或用户指定的智能体评审团队）完成评分后运行 `python scripts/m1_05_evaluate.py --sample evaluation/m1-05/sample.json --a evaluation/m1-05/review_a.csv --b evaluation/m1-05/review_b.csv --json`。round 1/2 均未通过并归档为历史；round 3 经智能体团队独立内部评审通过，说明与限制见 [`evaluation/m1-05/README.md`](evaluation/m1-05/README.md)。

## 路线图

- **M1（已完成，冻结为回归种子）**：ESI 五级（5 级 / 12 项指标 / 资源规则 / 年龄分层危险区阈值）、WHO ICD-10 9 个病种逐条映射（8 个编码，ACS 无单一码）、呼吸困难/腹痛/发热 3 个主诉、Neo4j/Cypher 导出 + 10 个查询用例（离线一致性校验，未在真实 Neo4j 实例执行）、M1-05 智能体团队内部评审（round 3 gate 通过，**不等于人类盲评或临床验证**）；M1-06/07 为种子层 backlog，上线前临床专家审核仍为独立阻塞；
- **M2（进行中，M2-01 已完成、M2-02 待启动）**：M2-01 已审计 PrimeKG（数据集级 CC0，但 20 个上游中含受限/非商业来源，结论 `hold`，当前不导入）及 UMLS/CMeKG/DDXPlus/TriageAgent；下一步完成 Schema v0.3（T1 文本引文/T2 结构化记录/T3 推断/design 分层），再按许可结论推进骨架适配、确定性构建、ED 桥接种子与六阶段流程种子；出口目标 ≥30,000 实体 / ≥120,000 唯一关系；
- **M3**：ED 桥接与流程规模化、L2/L3 评测，目标 ≥60,000 实体 / ≥300,000 唯一关系；**M4**：去重后 ≥100,000 实体 / ≥500,000 唯一关系 + 发布/论文材料，同时满足 ED 特有层与质量门；详见 docs/PLAN.md v0.3。

详见 [`docs/PLAN.md`](docs/PLAN.md) 与 [`TODO.md`](TODO.md)。

## 许可与免责声明

- 代码：MIT（见 [`LICENSE`](LICENSE)）；
- 原创文档/数据：CC BY-NC 4.0；第三方摘录以来源条款为准（见 [`NOTICE.md`](NOTICE.md)）；
- 本项目仅供科研与教学，不构成医疗建议、诊断或治疗方案；任何面向真实患者的应用须经伦理审查、监管审批与医生全程监督。

## 引用

本仓库的选题与设计输入来自 [`docs/research/大规模急诊全流程会诊知识图谱研究报告.md`](docs/research/大规模急诊全流程会诊知识图谱研究报告.md)。该报告是研究综述，不是经过逐条核验的数据源目录。
