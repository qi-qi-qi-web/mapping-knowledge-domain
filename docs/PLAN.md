# ED-ConsultKG 构建方案

> 版本：v0.2（M1 进行中）｜更新：2026-12-16｜性质：可行性方案 + 已落地的 M0/M1 增量说明
> 行为准则见 [`Agent.md`](../Agent.md)；变更记录见 [`DEVLOG.md`](../DEVLOG.md)；待办见 [`TODO.md`](../TODO.md)。

---

## 1. 目标与边界

### 1.1 目标

构建**流程感知、来源可审计、可增量扩展**的急诊全流程会诊知识图谱（ED-ConsultKG），覆盖：

- 流程：分诊 → 检查检验 → 鉴别诊断 → 多学科会诊 → 处置 → 转归；
- 临床：主诉、疾病/综合征、症状/体征/红旗、检查、治疗、危险因素、分诊量表；
- 组织：科室、会诊角色、胸痛中心等协作流程、就诊分区、处置去向。

最终支撑智能体在急诊场景中的：分诊候选指标提示、高危鉴别、检查建议、会诊/转诊路径、处置去向，并保证每条知识可追溯到原文。

### 1.2 非目标（当前阶段）

- 不是临床决策系统；所有输出仅供研究，必须由医生复核。
- 不做完整 30+ 病种/10 万实体；当前为 4 个主诉（胸痛、呼吸困难、腹痛、发热）+ ESI 分诊量表。
- 不做中国四级/ESI 五级互相映射、不做 ICD 编码批量对齐（M1-02 仅对 9 个病种逐条映射）、不做 MIMIC 数据。
- 不声称临床验证通过；当前全部事实为 `ai-draft`。

---

## 2. 设计原则

1. **来源优先**：先有可核验来源，再有事实；没有来源的“常识”不进入图谱。
2. **流程感知**：Schema 预留 Visit/CareEvent 与六阶段；M1 起把流程事件实例化，而不是只做疾病分类树。
3. **provenance 一等公民**：每条事实携带来源、定位、原文引文、置信度、审核状态。
4. **静/动分层**：`verified` 静态可信层与 `candidate` 候选层隔离；候选来源不得进入事实。
5. **MVP 优先**：一个主诉、一个闭环、可验证；再逐步增加主诉/病种/规模。
6. **双格式可发布**：JSONL 为规范数据；M1 增加 Neo4j/Cypher 导出，RDF 后续。
7. **评估驱动**：每轮扩展都有质量门（校验、引文审计、抽检、下游查询测试）。

---

## 3. 总体架构

```mermaid
flowchart LR
    A[权威来源<br/>指南/共识/官方手册] --> B[来源登记<br/>sources.json]
    B -->|verified only| C[抽取<br/>人工/受约束 LLM]
    C --> D[事实断言<br/>facts.jsonl + provenance]
    D --> E[校验器<br/>schema/domain/range/source]
    E --> F[引文审计<br/>quote ⊆ source text]
    F --> G[静态知识图谱<br/>entities + facts]
    G --> H[查询/检索<br/>edkg query]
    G --> I[Neo4j/Cypher<br/>M1]
    H --> J[智能体<br/>分诊/鉴别/会诊]
    K[候选来源<br/>candidate] -.禁止进入事实.-> D
    L[LLM 候选抽取] -.必须引文校验.-> C
    M[HITL 临床审核] -.状态升级.-> G
```

### 3.1 数据流

1. 来源进入 `data/registry/sources.json`，先 `candidate`；完成 HTTP/API/人工核验后改 `verified`。
2. 抽取者按章节摘取最短支撑句，写入事实的 `locator`/`quote`。
3. 校验器检查 Schema、domain/range、来源状态、provenance 完整性、重复三元组。
4. 引文审计抓取来源文本，检查 `quote` 是否为原文连续片段；不通过则修正/删除。
5. 通过后进入 `data/kg/`；查询 CLI 只读取通过校验的数据。
6. M1 起导出 Neo4j；M2 起接入 LLM 候选抽取与 HITL 队列。

### 3.2 事实生命周期

```mermaid
stateDiagram-v2
    [*] --> ai-draft
    ai-draft --> needs-review: 发现冲突/推断/低置信
    needs-review --> human-reviewed: 人类复核
    human-reviewed --> clinician-approved: 具名临床专家
    ai-draft --> deprecated: 指南更新/纠错
    needs-review --> deprecated
    clinician-approved --> deprecated
```

Agent 只能创建 `ai-draft`/`needs-review`；`clinician-approved` 只能由具名临床专家设置。

---

## 4. Schema v0.2

机器可读定义：[`schema/edkg.schema.json`](../schema/edkg.schema.json)。人读说明：[`docs/SCHEMA.md`](SCHEMA.md)。

### 4.1 三层

| 层 | 实体 | 当前状态 |
|---|---|---|
| 流程事件层 | `Visit`、`CareEvent` | 仅 Schema 预留；不写患者实例 |
| 临床语义层 | `ChiefComplaint`、`Condition`、`Finding`、`Test`、`Intervention`、`RiskFactor`、`TriageScale`、`TriageLevel`、`TriageCriterion` | 胸痛种子 + 两套分诊量表 |
| 组织资源层 | `Department`、`Role`、`CareProcess`、`CareArea`、`Disposition` | 胸痛中心/分区/去向 |

### 4.2 关系（当前使用）

`MAY_INDICATE`、`PRESENTS_WITH`、`HAS_RED_FLAG`、`SUPPORTS`、`DIFFERENTIATED_FROM`、`DISTINGUISHED_BY`、`RECOMMENDED_TEST`、`TEST_YIELDS`、`TREATS`、`TYPICAL_DISPOSITION`、`HAS_RISK_FACTOR`、`CONSULT`、`HAS_LEVEL`、`LEVEL_CRITERION`、`ASSIGNED_TO`、`PARTICIPATED_BY`。

流程关系 `HAS_EVENT`、`NEXT_EVENT`、`USES_SCALE`、`HAS_CHIEF_COMPLAINT` 已定义，当前不实例化。`LEVEL_CRITERION` 的 range 已扩展到 `TriageCriterion`，用于 ESI 的资源/高危/危险区规则。

### 4.3 provenance

每条事实必须有：`source_id`、`locator`、`quote`、`confidence`、`assertion_type`、`review_status`、`extracted_by`、`extracted_at`。可选：`rationale`、`conflict_group`、`valid_from`、`valid_to`、`notes`。

- `quote` 建议 ≤200 字，硬上限 300 字；只保留最小支撑片段。
- `confidence` 是抽取置信度，不是临床概率。
- 当前阶段只允许 `assertion_type=explicit`。

### 4.4 明确不做

- 中国四级 ↔ ESI 五级映射：**不做**；两套量表分别建模、查询分组展示。
- 当前阶段只对 M0 的 9 个胸痛 Condition 做逐条 ICD-10 核验（M1-02：8 个编码 + ACS 无单一码）；不做全量/批量对齐，不做 ICD-11。
- ICD-10 映射只用于知识检索与来源追溯，不用于临床编码/计费；映射未经临床编码员审核。
- 病种级会诊科室：当前只写来源明确的胸痛中心参与科室与转诊条件；专科会诊留给后续。

---

## 5. 数据源策略

### 5.1 已核验、当前可用的来源

| ID | 来源 | 访问 | 许可/再分发 | 当前用途 |
|---|---|---|---|---|
| `src.cn.chest_pain.2019` | 《急性胸痛急诊诊疗专家共识》，中华急诊医学杂志 2019;29(4):413-420，DOI 10.3760/cma.j.issn.1671-0282.2019.04.002 | 开放 HTML，HTTP 200 | 版权归中华医学会；仅短引文，不转载全文 | 胸痛病因、危险分层、检查、治疗、MDT |
| `src.cn.triage.2018` | 《急诊预检分诊专家共识》，中华急诊医学杂志 2018;27(6):599-604 | 开放 HTML，HTTP 200 | 同上 | 中国四级分诊、响应时限、分区 |
| `src.us.ahrq.esi.v4.2005` | AHRQ ESI v4 Implementation Handbook，Pub. No. 05-0046-2 | 开放 PDF，HTTP 200，463,412 bytes | 美国政府作品，公有领域 | M1 已抽取 ESI 五级、资源规则、危险区规则 |
| `src.who.icd10.2019` | ICD-10-WHO Version for 2019 (COVID-19 expanded) | 开放 HTML，HTTP 200，21,878 bytes | WHO 条款；仅短引文 + GetConcept 链接，不批量复制 | M1-02 的 9 条胸痛病种编码映射（8 个编码，ACS 无单一码） |
| `src.msd.dyspnea.2025` | MSD 诊疗手册专业版：呼吸困难（v910882_zh） | 开放 HTML，HTTP 200，571,742 bytes | 版权内容；仅短引文 + 章节定位 | M1-03 呼吸困难病种、表现、检查 |
| `src.msd.acute_abdominal_pain.2024` | MSD 诊疗手册专业版：急性腹痛（v890185_zh） | 开放 HTML，HTTP 200，480,187 bytes | 同上 | M1-03 腹痛病种、表现、检查、处置 |
| `src.msd.fever.2026` | MSD 诊疗手册专业版：发热（v997188_zh） | 开放 HTML，HTTP 200，619,843 bytes | 同上 | M1-03 发热病种、表现、检查、经验性治疗 |

### 5.2 仅登记、当前不用的来源

| ID | 来源 | 状态 | 原因 |
|---|---|---|---|
| `src.physionet.mimic_iv_ed.2.2` | MIMIC-IV-ED v2.2 | access_controlled | 需 CITI/DUA；不得进入公开图谱 |
| `src.github.ddxplus` | DDXPlus | candidate | 许可证未核验 |
| `src.github.triageagent` | TriageAgent | candidate | 无许可证文件 |
| `src.harvard.primekg` | PrimeKG | candidate | 版本/许可未核验 |

### 5.3 报告的处理

`docs/research/大规模急诊全流程会诊知识图谱研究报告.md` 是设计输入，不是数据源目录：

- 报告中的 arXiv/数据集引用**未逐条核验**；
- 不把报告中的数字（如某图谱规模、某模型指标）直接搬进图谱或 README 结论；
- 需要引用时，回到原始指南/登记页核验，并在 `sources.json` 留痕。

---

## 6. M0：胸痛最小可行版本

### 6.1 范围

- 1 个主诉：胸痛。
- 高危：急性冠脉综合征、急性心肌梗死、急性主动脉夹层、急性肺栓塞、张力性气胸。
- 中低危示例：稳定性冠心病、胃食管反流病、急性肋软骨炎、神经官能症。
- 分诊：中国四级标准（Ⅰ–Ⅳ + 非急症）、颜色、响应时限、分区、关键分级指标。
- 组织：胸痛中心 MDT（院前急救、急诊科、心内科）、不具备 PCI/大血管手术/引流能力时的转诊条件。
- 规模：80 实体、116 事实（目标 ≥40/≥60；实际以引文可核验为准）。

### 6.2 已实现内容

| 项目 | 位置 | 状态 |
|---|---|---|
| Schema v0.1 | `schema/edkg.schema.json` | 完成，校验通过 |
| 来源登记 | `data/registry/sources.json` | 3 verified / 1 access_controlled / 4 candidate（M0 时点） |
| 实体 | `data/kg/entities.jsonl` | 80 |
| 事实 | `data/kg/facts.jsonl` | 116，全部 `ai-draft`，provenance 100% |
| 校验器 | `edkg/validate.py`、`python -m edkg validate` | 0 错误 0 警告 |
| 查询 CLI | `edkg/query.py`、`python -m edkg query --complaint 胸痛` | 可返回分诊指标、高危鉴别、检查、处置、MDT、证据 |
| 引文审计 | `scripts/audit_quotes.py` | 116/116 通过（2026-10-29） |
| 来源核验 | `scripts/verify_sources.py` | 3/3 开放来源 HTTP 200（M0 时点） |
| 测试 | `tests/` | 30 项通过（M0 时点） |
| CI | `.github/workflows/ci.yml` | 已通过（Actions run 40813253228） |

### 6.3 查询示例

```bash
python -m edkg query --complaint 胸痛
python -m edkg query --complaint 胸痛 --json
python -m edkg query --complaint 胸痛 --finding 类似心脏因素的胸痛
python -m edkg query --complaint 胸痛 --scale cn_4level_2018
python -m edkg query --complaint 胸痛 --scale esi_v4_2005
```

输出结构：分诊候选指标（按量表分组、不自动定级）→ 主诉级检查 → 各病种的表现/红旗/鉴别/检查/治疗/处置/危险因素 → 胸痛中心 MDT → 证据列表（source_id + locator + quote）。

### 6.4 M0 验收

- [x] 80 实体、116 事实，≥4 个高危病种；
- [x] provenance 100%，重复三元组 0；
- [x] 只引用 2 个 `verified` 中文共识；
- [x] 116/116 引文审计通过；
- [x] 查询 CLI 可回答胸痛分诊/鉴别/检查/处置/MDT；
- [x] 未知主诉明确报错；
- [x] 全部事实 `ai-draft`，未声称临床验证；
- [x] 远端 commit 与文档记录（见 DEVLOG）。

### 6.5 M1 增量：ESI v4 五级 + 危险区阈值（2026-11-01 / 2026-11-04）

| 项目 | 结果 |
|---|---|
| M1-01 新增 | 14 实体（1 量表 + 5 级别 + 8 `TriageCriterion`）；13 事实 |
| M1-01b 新增 | 4 实体（4 个年龄分层危险区指标）；4 事实 |
| 当前总量（M1-01b 时点） | 98 实体 / 133 事实 |
| 来源 | `src.us.ahrq.esi.v4.2005`（AHRQ 公有领域 PDF，SHA256 已登记） |
| 覆盖 | 五级定义、高危/意识/疼痛/资源规则、4 个年龄分层危险区阈值（HR/RR/SaO2<92%） |
| 查询 | `--scale esi_v4_2005`；默认与中国四级分组展示，不互映射 |
| 质量门（M1-01b 时点） | validate 0/0；45 项测试；事实 133/133 + ICD 9/9 引文命中 |
| 证据说明 | HR/RR 有 `pdftotext -raw` 文本引文；SaO2<92% 为 Figure 6-1 图像目视转录，裁剪图见 `docs/research/figures/esi_fig6_1_danger_zone.png` |

年龄分层阈值（Figure 6-1, p. 41）：

| 年龄 | HR | RR | SaO2 |
|---|---|---|---|
| <3 月 | >180 | >50 | <92% |
| 3 月–3 岁 | >160 | >40 | <92% |
| 3–8 岁 | >140 | >30 | <92% |
| >8 岁 | >100 | >20 | <92% |

实现要点：

- 新增 `TriageCriterion` 实体，避免把“资源需求”硬塞成症状/体征；
- `LEVEL_CRITERION` 的 range 扩展为 `Condition|Finding|TriageCriterion`；
- `criterion_type` 新增 `algorithm`；`level_value` 新增 `5`；
- 查询对 ESI 显示全部算法指标，对中国四级仍按当前主诉/病种匹配相关指标；
- 明确不生成中国四级 ↔ ESI 五级的对应关系。

### 6.6 M1-02：WHO ICD-10 编码映射（2026-11-09）

| 项目 | 结果 |
|---|---|
| 来源 | `src.who.icd10.2019`，WHO ICD-10-WHO Version for 2019 (COVID-19 expanded)，HTTP 200 |
| 登记 | `data/registry/icd10.json`，9 条 entry；8 个 `Condition.icd10`，ACS 无单一码 |
| 匹配 | `exact` 1、`inclusion` 2、`broader` 2、`narrower` 3、`no_single_code` 1 |
| 追溯 | 每条 entry 含 `concept_url`（GetConcept?ConceptId=…）、`quote`、`locator`、`source_id`、`checked_at` |
| 查询 | JSON 的 condition 增加 `icd10`；文本输出显示编码、匹配类型与来源，并提示不用于临床编码/计费 |
| 质量门（M1-02 时点） | `validate --strict` 0/0；45 项测试；ICD-10 9/9 引文命中；4/4 来源 HTTP 200 |
| 边界 | 不做 ICD-11、不做全量/批量编码；未经临床编码员审核 |

### 6.7 M1-03：呼吸困难、腹痛、发热（2026-11-13）

| 项目 | 结果 |
|---|---|
| 来源 | `src.msd.dyspnea.2025`、`src.msd.acute_abdominal_pain.2024`、`src.msd.fever.2026`；均 verified/m1、HTTP 200、quotes-only |
| 新增 | 3 个 `ChiefComplaint`、9 个 Condition、14 个 Finding、10 个 Test、1 个 Intervention；59 条事实 |
| 呼吸困难 | 4 high（APE、张力性气胸、急性心力衰竭、肺炎）+ 1 medium（哮喘急性发作）；6 条主诉级检查 |
| 腹痛 | 2 high（急性胰腺炎、急性阑尾炎）+ 1 medium（急性胆囊炎）；5 条主诉级检查 |
| 发热 | 3 high（脓毒症、肺炎、脑膜炎）+ 1 low（病毒性上呼吸道感染）；6 条主诉级检查 |
| 当前总量 | M1-03 结束时 135 实体 / 192 事实；来源 7 verified / 1 access_controlled / 3 candidate；事实来源 6 份 |
| 查询 | `python -m edkg query --complaint 呼吸困难/腹痛/发热`；JSON/文本均可用 |
| 质量门 | M1-03 时点：validate 0/0；49 项测试；事实 192/192 + ICD 9/9 引文命中；7/7 来源 HTTP 200 |
| 边界 | 新 Condition 不填 ICD-10；未做病种级专科会诊；全部 `ai-draft` |

### 6.8 M1-04：Neo4j/Cypher 导出与 10 个查询用例（2026-11-16）

| 项目 | 结果 |
|---|---|
| 导出 | `edkg/neo4j.py`：13 类实体、14 个谓词、27 个 CSV；`neo4j/import.cypher` 用 27 条 `LOAD CSV WITH HEADERS`，无 APOC |
| 图模型 | 节点 `:Entity:<Type>` 双标签；关系使用静态谓词类型；provenance/qualifier 作为关系属性 |
| 用例 | `queries/01…10_*.cypher` 10 个只读查询；`queries/cases.json` 固定参数；`queries/expected.json` 离线夹具 |
| 当前结果 | 135 节点 / 177 关系（M1-05 修正后）；用例行数 9/11/5/1/6/11/12/8/19/6 |
| 离线校验 | `python scripts/verify_neo4j_queries.py` 通过：10 个用例与 JSONL 参考实现一致 |
| 环境限制 | 本机无 Neo4j/`cypher-shell`，Docker daemon 未启动，`dist.neo4j.org` 403；**未在真实 Neo4j 实例执行导入** |
| 质量门 | M1-04 时点 57 项测试（当前 61 项）；当前 validate 0/0；事实 177/177 + ICD 9/9 引文命中；7/7 来源 HTTP 200 |
| 边界 | 导出是单向投影，不反向修改 JSONL；未做 Neo4j 性能/生产验证；全部 `ai-draft` |

实现文件：`edkg/neo4j.py`、`edkg/neo4j_cases.py`、`scripts/export_neo4j.py`、`scripts/verify_neo4j_queries.py`、`queries/README.md`、`neo4j/README.md`。

### 6.9 M1-05：质量评估、修正与 round 3 内部评审（2026-12-16）

| 项目 | 结果 |
|---|---|
| 抽样 | round 3 从 177 条事实中抽 20 条；固定 seed `20261120`；按 predicate 分层（每层 1 条，覆盖 14 个谓词），再从最大层补足至 20 条；最终 shuffle |
| 样本边界 | 覆盖导向，不是按事实总体患病率加权；结论仅对这 20 条负责，不能外推为全图准确率 |
| 评审材料 | `evaluation/m1-05/sample.json`、`sample_manifest.json`（仅审计，评审时隐藏）、`review_packet.md`（含 `assertion_type` 与 `inferred` 的 rationale）、`review_template.csv`、`review_a.csv`、`review_b.csv`、`report.json`；`round-1/`、`round-2/`、`round-3/` 保存历史与当前归档 |
| 工具 | `edkg/quality.py`；`scripts/m1_05_sample.py`；`scripts/m1_05_evaluate.py`；4 项新测试，总 61 项 |
| 指标 | 每位评审 strict/lenient 正确率；observed agreement、Cohen's kappa；A↔B 双向逐类 P/R/F1 与 macro-F1（评审者间一致性，不是外部 gold standard） |
| gate | 两位严格正确率均 ≥0.9，且 unanimous_correct_rate ≥0.9；未过则修数据，不改指标 |
| 历史 | round 1：A 13/7/0（65%）、B 17/3/0（85%），κ -0.0127，gate 未通过；round 2：A 13/7/0（65%）、B 11/9/0（55%），κ 0.7938，unanimous correct 11/20，gate 未通过；旧评分均归档，不得套用到后续样本 |
| round 3 当前状态 | **agent-team 内部评审 gate 通过**：A correct 18/partial 2/error 0（strict 90%、lenient 95%）；B 19/1/0（95%、97.5%）；observed 95%、κ 0.6429、unanimous correct 18/20、双向 macro-F1 0.8198；残余 partial 为 M105-08（仅 A 判 partial）与 M105-20（两人判 partial） |
| 数据修正 | 两轮共 192→177：round 1 删除 4 条低支持关系/处置事实并修正 ESI 引文；round 2 后删除 11 条低支持事实、去除无引文编辑性限定、扩写关键引文；10 条 `HAS_RISK_FACTOR` 改 `inferred` 并附 rationale（167 explicit + 10 inferred） |
| 评审模式与边界 | round 3 由用户指定的两名独立智能体评审者完成（模式 `agent-team`）；不能写成“人类盲评/临床验证”，全部事实仍 `ai-draft`；临床专家审核仍是独立事项 |
| 禁止 | 伪造评审/报告/指标；把合成测试标签当真实评审；把历史分数套到新样本；把内部 AI QA 写成临床验证 |

实现文件：`edkg/quality.py`、`scripts/m1_05_sample.py`、`scripts/m1_05_evaluate.py`、`evaluation/m1-05/README.md`、`evaluation/m1-05/round-1/README.md`、`evaluation/m1-05/round-2/README.md`、`evaluation/m1-05/round-3/`。

---

## 7. 建图流水线（M0 → M2）

### 7.1 M0：人工/受控抽取

- 人工按章节摘取事实与引文；
- 校验器 + 引文审计双门；
- 优点：可审计、可控；缺点：慢。

### 7.2 M1：半自动抽取

1. 以 Schema 生成 JSON 抽取模板；
2. LLM 分块抽取候选三元组 + 原文 span；
3. 规则：quote 必须能在原文匹配；否则丢弃；
4. 归一化：疾病/症状/检查同义词表；ICD/CMeKG 对齐需单独来源核验；
5. 候选进入 `needs-review` 队列，不直接进静态层；
6. 人工抽检 + 冲突检测。

### 7.3 M2：HITL 与动态层

- 专家审核界面/表格：逐条接受/修改/拒绝；
- 审核状态与审核人记录；
- 指南更新触发旧事实 `deprecated`；
- 动态候选层与静态可信层物理隔离（不同目录/不同图数据库 label）。

### 7.4 质量门

| 门 | 指标 | M0 | M1 目标 |
|---|---|---|---|
| Schema 校验 | 0 error | 通过 | 保持 |
| provenance | 100% | 100% | 100% |
| 引文审计 | 失败数 0 | 116/116 | 100% |
| 来源状态 | 事实只引 verified | 通过 | 保持 |
| 重复三元组 | 0 | 0 | 0 |
| 质量抽检 | 正确率 | round 1/2 gate 未通过 | 独立评审 gate；当前 round 3 内部 AI 评审通过，不能替代临床审核 |
| 临床审核 | Kappa/通过率 | 未做 | 专家介入后报告 |

---

## 8. 评估方案

### 8.1 L1 建图质量（M0/M1）

- 正确性：分层随机抽 20–100 条事实，两名独立评审者（人类，或用户指定的智能体团队，按 `Agent.md` 记录模式）评“正确/部分正确/错误”；报告 P/R/F1、通过率、Cohen's Kappa。
- 覆盖率：目标主诉/病种/流程阶段是否都有事实；中文术语命中率（后续用 CCKS/CHIP 语料）。
- 一致性：矛盾三元组比例、重复率、孤立实体比例。
- 可追溯性：provenance 完整率、引文审计通过率。

### 8.2 L2 图谱任务（M1）

- 链接预测：MRR、Hits@1/3/10；按时间切片。
- 规则一致性：注入合成矛盾，测校验器/约束检出率。
- 检索质量：概念覆盖率、关系利用率、多跳路径相关性、引用保真度。

### 8.3 L3 下游临床任务（M2/M3，尚未开始）

- 分诊：MIMIC-IV-ED（需 DUA）、KTAS（若可得）、ESI 手册案例；指标 Accuracy/F1/QWK/MSE，另报 ESI-1/2 召回。
- 鉴别诊断：DDXPlus（先核验许可证）、CMB-Clin；指标 Acc@1/3/5、MRR。
- 会诊问答：自建 300–500 例场景（合成/改造病例，标明来源），测科室召回、路径可解释性、引用保真度。
- 对照：无检索 LLM、文档 RAG、通用图谱、MedRAG 等；必须分开报告“图谱收益”与“检索策略收益”。

### 8.4 统计与伦理

- 每组 ≥5 随机种子；配对 t/Wilcoxon；95% CI；多任务 Bonferroni。
- 独立评审盲法（人类优先；用户指定智能体团队时记录 `agent-team` 模式）；Kappa ≥0.6 才采信；内部 AI 评审不等同于临床验证。
- MIMIC 等受限数据只用于评测，不进公开图谱；涉及真实病历须伦理审查。
- 所有系统输出须医生复核；本仓库不提供临床建议。

---

## 9. 路线图

| 阶段 | 目标 | 规模目标 | 验收 |
|---|---|---|---|
| **M0（已完成）** | 治理文档 + Schema + 胸痛 MVP + 校验/查询/审计/CI | 80 实体 / 116 事实 | 本页 6.4 全通过 |
| **M1（进行中）** | ESI 五级 + 危险区阈值、WHO ICD-10 9 条映射、呼吸困难/腹痛/发热 3 个主诉、Neo4j 导出 + 10 个查询用例已完成；M1-05 round 3 智能体团队内部评审通过；待办：专科会诊、低危病种结构化、临床专家审核 | 当前 135 / 177；目标 300+ / 800+ | 两套量表独立可查；ICD 映射可回溯；引文 100%；新增测试；M1-05 仅报告内部 QA 通过，不声称临床验证 |
| M2 | 10 主诉、30+ 高危病种；LLM 候选抽取 + HITL 队列；L1/L2 评估 | 2k+ 实体 / 8k+ 事实 | 抽检通过率 ≥90%；无候选来源进入事实 |
| M3 | 大规模扩展；GraphRAG/路径检索；DDXPlus/MIMIC 评测；论文产出 | 10k+ 实体 / 50k+ 关系 | 可复现实验、DUA/伦理合规、统计方案落地 |

规模是路线图目标，不是当前成果；不得用未核验数据凑数。

---

## 10. 仓库结构

```text
README.md                 项目入口
Agent.md                  行为准则
DEVLOG.md                 变更记录
TODO.md                   待办
LICENSE / NOTICE.md       许可与第三方声明
docs/
  PLAN.md                 本文件
  SCHEMA.md               Schema 人读说明
  MVP.md                  急诊 4 主诉 MVP 说明
  research/               原始报告 + 图 + 引用警示
schema/edkg.schema.json   机器可读 Schema
data/registry/sources.json  来源登记
data/registry/icd10.json    WHO ICD-10 逐病种编码映射
data/kg/entities.jsonl    实体
data/kg/facts.jsonl       事实
edkg/                     零依赖工具链（loader/validate/query/stats/neo4j/quality/CLI）
queries/                  10 个只读 Cypher 用例 + 参数/期望结果
neo4j/                    生成的 import CSV、setup/import Cypher
evaluation/m1-05/         round 3 样本/评审包/报告 + round 1/2 历史记录
scripts/                  来源核验、引文审计、Neo4j 导出/校验、质量评估
tests/                    单元测试与负例
.github/workflows/ci.yml  离线 CI
```

---

## 11. 风险与对策

| 风险 | 影响 | 对策 |
|---|---|---|
| 无临床专家 | 不能声称验证通过 | 全部 `ai-draft`；专家审核列 TODO 阻塞项；输出免责声明 |
| 指南版权 | 不能转载全文 | 只存短引文+定位；NOTICE 声明；不提交 PDF |
| LLM 幻觉 | 错误事实 | Schema 约束 + 原文引文 + `audit_quotes` + HITL；候选层隔离 |
| 报告引用不实 | 误导选题/数据 | 报告只作设计输入；回到原始来源核验；候选源不使用 |
| 分诊量表混用 | 错误分级 | 两套量表分开建模，禁止映射 |
| 规模压力 | 用未核验数据凑数 | 质量门优先；规模目标与当前成果分开写 |
| GitHub 传输受限 | 无法提交 | 优先 git；不可用时用 GitHub API；凭据不落盘；失败则停止并报告 |
| 许可证不明 | 法律风险 | `candidate` 隔离；使用前核验；不进入事实 |

---

## 12. 近期执行顺序

1. 保持校验/测试/引文审计为每次提交门禁。
2. M1-02（已完成）：WHO ICD-10 核验，9 个胸痛病种逐条映射，8 个编码，ACS 无单一码。
3. M1-03（已完成）：新增呼吸困难/腹痛/发热 3 个主诉，逐病种补来源；M1-03 结束时 135 实体 / 192 事实。
4. M1-04（已完成）：Neo4j/Cypher 导出 + 10 个查询用例；离线与 JSONL 参考结果一致；未在真实 Neo4j 实例执行。
5. M1-05（已完成内部质量评审）：round 1/2 gate 未通过并归档；两轮修正 192→177 后，round 3 由用户指定的两名独立智能体评审者完成，模式 `agent-team`，A 90%/B 95%、κ 0.6429、unanimous correct 18/20，gate 通过；报告见 `evaluation/m1-05/README.md`。该结论是内部 AI 质量检查，不是人类盲评或临床验证。
6. M2 起再考虑 LLM 抽取、HITL 与下游评测；任何一步都不得绕过 `Agent.md` 的红线。
