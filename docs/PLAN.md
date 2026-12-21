# ED-ConsultKG 构建方案

> 版本：v0.3.1（规模化路线；补充 M2-01 许可审计）｜更新：2026-12-21｜状态：M1 可审计种子完成；M2-01 完成（PrimeKG 结论为 hold）；M2-02 待启动
> 行为准则：[`Agent.md`](../Agent.md)｜待办：[`TODO.md`](../TODO.md)｜变更：[`DEVLOG.md`](../DEVLOG.md)｜M0/M1 历史见本页 §6
> 本文是**目标与待实施路线**；当前成果仍是 135 实体 / 177 事实，不得把计划数写成已有成果。

## 0. 方向复盘（2026-12-20）

**结论：研究问题没有跑偏；如果继续沿用“逐条手工摘录 → 小样本自检”的路径去逼近 100K 实体 / 500K 关系，实现路线会跑偏。**

### 0.1 做对、应保留的部分

- **来源可审计**：当前 177 条事实 100% 有 provenance，177/177 引文审计通过；来源只引用 `verified`，候选不进入事实。
- **急诊与流程问题真实**：分诊、检查、鉴别、会诊、处置、转归的会诊知识组织仍是值得做的研究问题；不与中国四级/ESI 互相映射、不伪造临床结论等红线正确。
- **先闭环再扩张**：M0/M1 的 4 个主诉、两套分诊量表、ICD-10 9 条逐病种核验、Neo4j 导出、61 项测试和 round 1–3 质量闭环，适合作为**种子回归集、标注参考和抽取质量标尺**。
- **质量结果有边界**：M1-05 round 3 是用户指定的智能体团队内部评审（A 90% / B 95% strict，κ 0.6429，unanimous correct 18/20），不是人类盲评或临床验证；所有 177 条事实仍为 `ai-draft`。

### 0.2 已出现的规模化偏差信号

| 信号 | 当前证据 | 如果不纠正 |
|---|---|---|
| 目标与旧路线不匹配 | 当前 135 实体 / 177 事实；目标 100,000 实体 / 500,000 关系，约 **741× / 2,825×** 差距；旧 PLAN/TODO 的 M2 2k/8k、M3 10k/50k 仍低 1–2 个数量级 | 按旧路线做完仍达不到目标 |
| 手工路径不可外推 | 177 条事实依靠逐条摘录、M1-05 两轮修正与 20 条样本评审；20 条是覆盖导向样本，不能外推全图正确率 | 用几个月增加几百条事实，无法形成大规模知识基础 |
| “全流程/会诊”尚未真正实例化 | `Visit`、`CareEvent` 目前 0 实例；`CareProcess` 仅 1 个；现有事实以主诉—病种—检查/治疗为主 | 规模扩大后仍会被质疑为“主诉知识表”而非全流程会诊图谱 |
| 来源、语言与覆盖不足 | 7 个 verified 文本来源；88/177 条事实来自同一份中文胸痛共识；WHO ICD 仅覆盖 9 条映射；英文 PrimeKG 与中文主诉之间有术语鸿沟 | 100K 实体可能只有英文骨架，中文急诊查询无法使用；或为了数量复制受版权保护文本 |
| 证据模型过窄 | v0.2 用 `quote + locator` 统一承载所有事实；大规模开放骨架是结构化记录，没有逐句原文引文，不能诚实地塞进 `quote` | 要么无法导入结构化骨架，要么伪造引文、破坏审计可信度 |
| 评估规模不匹配 | 20 条样本 / 177 条事实；无下游评测，无真实 Neo4j 导入；全部 `ai-draft` | 规模上去后质量结论不可信，或把导入行数当成 ED 知识贡献 |

### 0.3 战略决策：双轨建图，而不是继续单轨手工堆量

1. **冻结核心底座**：现有 135 实体 / 177 条文本证据事实保留为 ED 文本证据层和回归金标准；不删除、不改写历史指标，不为凑数放宽 `quote`/来源门。
2. **引入开放结构化骨架**：以真实、许可可审计、可版本锁定的大规模生物医学/临床图谱（首个候选 PrimeKG；见 §5）提供实体与关系广度；导入层独立命名空间、独立证据等级，不与 ED 文本事实混称。
3. **保留并强化 ED 特有贡献**：建设 **ED bridge（概念/术语对齐）** 与 **ED 流程知识层**（分诊、检查、鉴别、会诊、处置、转归）；这是“急诊全流程会诊”区别于通用生物医学图谱的研究增量。
4. **规模化靠流水线，不靠手工补条数**：来源与许可登记 → 骨架适配/归一化 → ED 桥接 → 文本抽取候选 → 去重/校验/审计 → 质量抽样 → 发布。
5. **数字门槛不是全部验收**：PrimeKG 的原始量级已超过数字目标（去重后仍须实测）；如果导入即过阈值，也只能称“骨架规模达标”。M4 发布还须同时满足 ED 文本层、证据、许可、质量与可复现构建门槛。
6. **流程知识 ≠ 患者事件日志**：公开图谱记录的是指南/共识中的流程步骤、触发条件与会诊路径；`Visit`/`CareEvent` 不装真实患者记录。需要合成或去标识病例评测时，只放在独立、受控的评测数据集，不进入公开静态层。

## 1. 目标、规模口径与边界

### 1.1 最终目标

构建 **ED-ConsultKG**：以“开放临床/生物医学骨架 + 可审计 ED 文本证据层 + ED 流程知识层”组成的研究级知识图谱，服务急诊分诊候选、鉴别、检查、会诊/转诊和处置知识检索，并为后续 GraphRAG/KG+LLM 实验提供可复现数据。

### 1.2 规模口径（先定口径，再谈达标）

| 指标 | 定义 |
|---|---|
| 实体数 | 最终构建图中**去重后的规范实体节点数**；别名/同义词不另计；不得把同一概念的不同 ID 重复计数。 |
| 关系数 | 最终构建图中**去重后的唯一有类型关系实例** `(subject, predicate, object)`；同一关系的多份证据合并到 `provenance_refs`，不重复计边。源数据无向关系必须规范化（固定方向或显式 `UNDIRECTED`），不得正反各算一次。 |
| 原始行/导入行 | 来源文件行数、归一化前记录数；只作审计报表，不作为最终实体/关系规模。 |
| 骨架层 | 从公开结构化数据集导入的规范化子图；标注来源数据集、版本、记录定位/校验和与 `evidence_tier`。 |
| ED 文本证据层 | 以指南/共识/官方手册的原文短语为证据的急诊事实；继续执行 `source_id + locator + quote` 与引文审计。 |
| 流程知识层 | 记录急诊流程阶段、步骤、条件、会诊/转诊路径的知识节点与关系；不含真实患者标识信息。 |

### 1.3 目标数字（计划值，不是当前成果）

| 阶段 | 实体 | 关系 | 说明 |
|---|---:|---:|---|
| 当前 M1 种子（已完成） | 135 | 177 | 文本证据事实；68 项测试；全部 `ai-draft` |
| M2 规模化基座（进行中；M2-01 完成，M2-02 待启动） | ≥30,000 | ≥120,000 | 至少接入一个许可核验通过的开放骨架并完成证据/去重门（PrimeKG 当前 hold） |
| M3 ED 桥接与流程 | ≥60,000 | ≥300,000 | 骨架扩大 + 中文/ED 桥接 + 流程知识层形成 |
| **M4 最终发布** | **≥100,000** | **≥500,000** | 数字门槛 + 分层质量门 + 许可/可复现发布 |

**ED 特有层的最低存在性目标（M4）**：ED 文本证据层与流程知识层合计至少 **1,000 个实体 / 5,000 个关系**，覆盖 **6 个流程阶段**（triage、workup、differential、consult、disposition、outcome）、至少 **30 个急诊常见/高危病种**；其中文本证据事实 100% 可回查引文。上表各阶段数字是验收下限，不是预测上限；如果导入骨架使数字提前超过门槛，仍须完成该阶段的证据、许可、融合和质量门才能宣称阶段完成。

### 1.4 非目标与边界

- 不是临床决策系统；不声称临床验证通过；所有 ED 文本事实默认 `ai-draft`，除具名人类审核并留痕外不得升级。
- 不做中国四级/ESI 五级互相映射；不做 ICD 批量编码/计费；ICD 仅作知识检索与来源追溯。
- 不把受版权保护的指南/手册全文作为数据转载；文本层只保留短引文+定位；不提交受限数据集记录。
- 不把 PrimeKG 的基因/蛋白/通路等全部生物学节点宣称为“急诊会诊知识”；规模与 ED 贡献分别报告（见 §1.2）。
- 不用未核验的候选来源、无许可数据、合成数字或重复边凑目标。
- 不将真实患者 `Visit/CareEvent` 写入公开图谱。

## 2. 设计原则

1. **来源优先**：先有可核验来源，再有事实；没有来源的“常识”不进入图谱。
2. **证据分层，而非降低标准**：文本事实有原文引文；结构化骨架有数据集版本+记录定位/校验和；推断有 rationale 与证据引用；三者不能混写。
3. **流程感知是真问题**：流程知识要显式建模阶段、步骤、触发条件、会诊/转诊与处置去向；不再只把 Visit/CareEvent 当作预留占位。
4. **双轨并存**：ED 文本证据层与开放骨架各自保留命名空间、来源和计数；通过 bridge 连接，不静默合并概念。
5. **规模必须有质量门**：100K/500K 是发布目标；100% provenance、0 重复、许可审计、分层抽样与可复现构建同样是门。
6. **许可先于导入**：先确认数据集/上游来源/再分发权限，再触及原始数据；受限资源只做本地映射或评测，不进入公开产物。
7. **唯一规范来源**：Schemas/映射/构建脚本版本化；JSONL/Parquet 为规范中间产物，Neo4j 是投影，不是唯一存储。
8. **可复现**：锁定数据集版本、文件校验和、构建命令和种子；原始大文件不提交 Git，只保留下载/校验 manifest。
9. **不把评测指标当装饰**：内部 AI 评审、人类/智能体团队评审和临床验证分别记录；不把 20 条样本的结果外推到 100K/500K。
10. **先证据流程，后宣传贡献**：无法清楚区分“导入规模”和“ED 新增知识”时，不宣称达到研究目标。

## 3. 总体架构

```mermaid
flowchart LR
    T[指南/共识/官方手册<br/>短引文文本来源] --> R[来源与许可登记<br/>sources.json + datasets.json]
    B[开放结构化骨架<br/>PrimeKG 等] --> R
    R -->|许可/版本/校验和门| S1[文本抽取与候选队列]
    R -->|许可/版本/校验和门| S2[骨架适配器与规范化<br/>ID/类型/关系/去重]
    S1 --> E[ED 文本证据层<br/>T1 text_span]
    S2 --> K[开放骨架层<br/>T2 structured_record]
    K --> M[ED bridge<br/>概念/术语/编码对齐]
    E --> M
    M --> P[ED 流程知识层<br/>阶段/步骤/触发/会诊路径]
    E --> P
    K --> G[校验/引文审计/去重/质量门]
    E --> G
    P --> G
    G --> V[版本化构建产物<br/>JSONL/Parquet + 导出]
    V --> Q[查询/Cypher/GraphRAG 实验]
```

### 3.1 数据流

1. **登记**：文本来源进 `sources.json`；大规模数据集进 `datasets.json`（版本、URL/DOI、许可、文件 MD5/SHA256、获取日期、是否允许再分发、评审人）。
2. **许可门**：数据集级与上游来源级双重检查；无明确许可/再分发结论的只可做本地探索，不导入公开构建。
3. **接入**：骨架适配器把原始节点/边映射为 v0.3 类型与关系，保留 `source_dataset`、原始 ID、原始谓词、证据等级；文本层只接受 `verified` 文本来源和可回查 span。
4. **融合**：以 canonical ID / 外部标识（ICD、UMLS/LOINC/RxNorm 等仅在许可允许时）和别名做 ED bridge；不把仅标签相似的实体自动合并；每个映射有证据和置信度。
5. **流程层**：从指南/共识中抽取流程阶段、步骤、条件分支、会诊/转诊触发；候选先进入候选队列，不直接覆盖显式事实。
6. **质量门**：Schema 校验、域/值域、引用完整性、去重、引文审计（文本层）、记录校验和（骨架层）、许可清单、分层抽样。
7. **发布**：生成确定性的 `graph-release`（JSONL/Parquet + manifests + Neo4j CSV/Cypher）；记录计数、分布、质量报告、限制与版本差异。

### 3.2 何时使用哪种证据

- 问“指南说胸痛高危应做什么检查？”→ ED 文本证据层，返回引文与定位。
- 问“某个药物与哪些疾病/表型/解剖结构有关？”→ 骨架层，返回数据集版本与记录定位；不得伪装成指南原文。
- 问“胸痛患者何时应请某个专科/走什么流程？”→ 流程层 + 文本证据；没有引文时只能标注候选/推断/设计，不能显示为已证事实。

## 4. Schema 演进：v0.2 保留，v0.3 待设计冻结

v0.2 支撑 M0/M1 的 13 类实体/15 个已定义谓词（当前数据使用 14 个）和现有文本事实；**M2-02 起草并测试 v0.3 后才能导入骨架**。以下为 v0.3 设计约束，不是已实现代码。

### 4.1 证据/来源模型（v0.3 必改）

| 证据等级 | 适用 | 必须记录 | 质量动作 |
|---|---|---|---|
| **T1 text_span** | 指南、共识、官方手册的 ED 事实 | 现有 `source_id`、`locator`、`quote`、`assertion_type`、`review_status` 等 | 引文必须原文连续片段；`audit_quotes` 100% |
| **T2 structured_record** | 开放结构化骨架（PrimeKG 等） | `dataset_id`、数据集版本、记录 ID/行定位、文件校验和或行哈希、许可快照、获取时间 | 溯源到具体记录；不要求伪造原文 quote；数据集级许可审计 |
| **T3 inferred** | 由多条证据推理出的事实 | `evidence_refs`、`rationale`、`assertion_type=inferred` | 显式标记；不得自动升级为 T1/T2；保留推断链 |
| **design** | 设计占位/待验证规则 | `rationale` | 不计入 500K 临床关系数，不用于临床回答 |

- `provenance` 从“唯一 quote 结构”升级为按 kind 的可判别结构；兼容 v0.2 的历史事实，不删除旧 provenance。
- 一条规范关系可聚合多条证据；边级 `provenance_refs` 保留全部来源，避免为了“唯一来源”丢失证据。
- 引入 `evidence_tier` 查询字段；默认对 agent/用户展示证据等级，不得混淆 T1 与 T2。
- 结构化导入的 `review_status` 不得显示为 `human-reviewed`/`clinician-approved`；是否需要新增 `source-imported` 等枚举由 v0.3 Schema 评审决定，并在迁移说明中固定。

### 4.2 实体与关系扩展（待 M2-02 冻结）

- 保留 ED 层：`Condition`、`Finding`、`Test`、`Intervention`、`RiskFactor`、`ChiefComplaint`、分诊量表/级别/准则、科室/角色/分区/处置等。
- 为骨架接入增加/映射：`Drug`（或明确的药物子类型）、`Anatomy`、`Exposure`、`BiologicalEntity`（基因/蛋白/通路等仅用于骨架上下文）；**不得把全部骨架节点硬塞进 ED `Condition`**。
- 骨架关系按其原始语义映射/新增，如 `HAS_INDICATION`、`CONTRAINDICATED_IN`、`HAS_SIDE_EFFECT`、`HAS_PHENOTYPE`、`LOCATED_IN`、`HAS_EXPOSURE`、`ASSOCIATED_WITH`；不得把所有 drug-disease 行无差别压成 `TREATS`。
- 流程知识层新增/扩展 `CareStep`、`DecisionRule`（名称由 v0.3 冻结）；候选关系如 `HAS_PATHWAY_STEP`、`NEXT_PATHWAY_STEP`、`TRIGGERS_CONSULT`、`REFERRED_TO`、`OCCURS_IN_STAGE`、`PRECEDES`。
- `Visit`/`CareEvent` 继续保留给独立评测/合成病例，不作为公开静态 KG 的患者实例层。

### 4.3 身份与版本

- 实体 ID 采用命名空间：现有前缀 ID（如 `cond.acs`、`crit.esi.*`）继续兼容；骨架节点如 `pmkg:<原始 ID>`；外部标识放 `external_ids`，不覆盖历史 ID。
- 概念合并需有 `crosswalk` 记录（源 ID → 目标 ID、匹配类型、证据、审核状态）；同义词/别名不产生新实体。
- Schema、数据、映射与构建脚本有独立版本；每次发布可追溯 `graph_version`、源数据快照和变更日志。

### 4.4 必须自动校验的不变量

- 每条边有 `subject`/`object` 存在且类型/值域合法；无悬空引用。
- 每条边有 `evidence_tier` 和对应完整 provenance；T1 引文审计 100% 通过；T2 记录校验和可重算。
- 规范 `(subject,predicate,object)` 重复为 0；无向边不重复计数；T3 必须带 rationale/evidence_refs。
- 任何候选来源/未许可数据集不得进入发布图；所有计数可由构建报告复算。

## 5. 数据源策略与许可边界

### 5.1 已核验、当前可用的文本来源

| ID | 来源 | 访问/许可 | 当前用途 |
|---|---|---|---|
| `src.cn.chest_pain.2019` | 《急性胸痛急诊诊疗专家共识》2019 | 开放 HTML；版权归中华医学会；仅短引文 | 胸痛病因、危险分层、检查、治疗、MDT |
| `src.cn.triage.2018` | 《急诊预检分诊专家共识》2018 | 开放 HTML；同上 | 中国四级分诊、时限、分区 |
| `src.us.ahrq.esi.v4.2005` | AHRQ ESI v4 Handbook | 开放 PDF；美国政府作品公有领域 | ESI 五级、资源/危险区规则 |
| `src.who.icd10.2019` | WHO ICD-10 Version 2019 | 开放 HTML；WHO 条款，仅短引文/链接 | 9 条胸痛病种编码映射 |
| `src.msd.dyspnea.2025` | MSD 诊疗手册：呼吸困难（v910882_zh） | 开放 HTML；版权内容、仅短引文 | 呼吸困难 ED 文本 |
| `src.msd.acute_abdominal_pain.2024` | MSD：急性腹痛（v890185_zh） | 同上 | 腹痛 ED 文本 |
| `src.msd.fever.2026` | MSD：发热（v997188_zh） | 同上 | 发热 ED 文本 |

### 5.2 已登记、当前不用的资源

| ID | 来源 | 状态 | 原因/计划 |
|---|---|---|---|
| `src.physionet.mimic_iv_ed.2.2` | MIMIC-IV-ED v2.2 | access_controlled | CITI + DUA；仅未来评测，不进公开图谱 |
| `src.github.ddxplus` | DDXPlus | candidate | 许可证/版本待核验；未来鉴别评测 |
| `src.github.triageagent` | TriageAgent | candidate | 许可证/版本待核验；未来分诊评测 |
| `src.harvard.primekg` | PrimeKG | candidate（import decision: hold） | 首个骨架候选；数据集级 CC0 元数据已核实，但上游限制未清，M2-01 结论 hold；见 §5.5 与 `data/registry/datasets.json`，当前不导入 |

### 5.3 规模化来源调研记录（2026-12-20 初查；2026-12-21 M2-01 核验修订）

| 资源 | 已核实事实/限制 | 在规模化路线中的角色 | 决策 |
|---|---|---|---|
| **PrimeKG v2.0**（Harvard Dataverse，DOI 10.7910/DVN/IXA7BM；论文 Scientific Data 2023） | Dataverse API latestVersion 为 2（minor 1）、**11 个文件条目**、**20 个上游数据集**；README/论文报告 17,080 diseases、4,050,249 relationships、129,375 nodes、10 类节点。Dataverse 数据集级许可元数据为 **CC0 1.0**；旧“CC-BY-NC-4.0”说法无当前元数据支持，已修正。11 个文件中仅下载并计算 README 的 SHA256，其余文件的 MD5 已登记、SHA256 为未计算（不伪造）；上游含 DrugBank/UMLS/Mayo Clinic/CTD/DisGeNET/SIDER 等限制，缺少逐边上游许可映射。 | 首个生物医学骨架候选；提供远大于 500K/100K 的基数，但含基因/蛋白/通路且面向精准医学，不是急诊图谱。 | **M2-01 结论：hold，不进入构建；`sources.json` 与 `datasets.json` 均为 candidate。** 先解决上游权利/许可映射，再谈导入；不把“导入 PrimeKG”当 ED 研究完成。 |
| **UMLS Metathesaurus**（NLM） | NLM 许可；禁止分发 UMLS 或其子集（除协议允许的计算机应用集成等有限情形）；某些源词表还有额外类别限制；需注册。 | 仅作本地概念对齐/术语规范化/评测的候选；不把原文或整表复制进公开仓库/发布图。 | 候选；先核验许可与发布边界；不得默认纳入公开产物。 |
| **WHO ICD-10/ICD-11** | 现有 `src.who.icd10.2019` 仅 9 条逐条核验；WHO 条款限制批量复制。 | 分类/编码桥接标识，不是 100K 实体来源；ICD-11/中文标签需要另立核验。 | 保留现有用途；未核验前不批量导入。 |
| **CMeKG** | 报告曾列为中文临床图谱候选；本次网络抓取官方站点/GitHub 原始文件失败，许可证、版本和数据的可再分发状态未核实；不能把报告数字当已核实数据。 | 可能的中文临床术语补充候选。 | 保持 candidate；未核验前不导入、不计数。 |
| **MSD / 中文共识** | 开放 HTML 可核验；受版权保护，只允许短引文+定位（按现有 NOTICE 规则）。 | ED 文本证据层、流程抽取语料（只做短引文）。 | 继续使用；不得抓取全文批量入库。 |
| **MIMIC-IV-ED / DDXPlus / TriageAgent** | MIMIC 需 DUA；其余许可证/版本待核验。 | M3/M4 的下游评测，不是公开建图骨架。 | 只做受控评测；不进入公开图。 |

> 研究记录只用于规划，不改变当前 `data/registry/sources.json` 的候选状态；M2-01 必须把许可证据写入 registry 后才能改状态。PrimeKG 的引用 URL：[Dataverse 元数据 API](https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/IXA7BM)、[数据集 DOI](https://doi.org/10.7910/DVN/IXA7BM)、[Scientific Data 论文](https://www.nature.com/articles/s41597-023-01960-3)。UMLS 许可：[NLM Metathesaurus License Agreement](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)。

### 5.4 许可与数据治理规则

- 原始大文件（PrimeKG `kg.csv`/`edges.csv` 等级别）只放构建缓存（如 `data/raw/backbone/`），**不提交 Git**；只提交下载器、版本锁、校验和、许可证据与派生的小型 manifest。
- PrimeKG Dataverse 的 **数据集级 CC0** 结论不自动替代其上游来源/文件的逐源审查；M2-01 必须记录上游成分、是否可再分发、是否只能本地映射。
- UMLS/SNOMED/其他受限词表默认只用于内部对齐或评测；未经许可审查不得进入公开图或发布包。
- 发布物中带第三方内容的许可/NOTICE 单独列出；对外发布前从干净 checkout 重建并核对校验和。

### 5.5 M2-01 数据集许可、版本与来源审计结果（2026-12-21）

- 新建机器可读登记 [`data/registry/datasets.json`](../data/registry/datasets.json)（v0.1.0）：5 个数据集记录全部为 `candidate`，`used_in=[]`；与 [`data/registry/sources.json`](../data/registry/sources.json) 中 PrimeKG 记录一致，旧“CC-BY-NC-4.0 未核验”已更正。
- **PrimeKG**：Dataverse 元数据（2026-12-21 HTTP 200，缓存 12,458 bytes，SHA256 `65b781b5...7f857f7b`）确认版本 2（versionNumber 2 / minor 1，RELEASED）、CC0-1.0、**11 个文件**（不是 20 个文件；20 是 README/论文所列的上游数据集数）、文件列表及 MD5；`README.txt` 3,137 bytes，SHA256 `974bf811...46b927`。论文/README 的 129,375 nodes / 4,050,249 relationships 仍为文献报告，未从大文件复算；7 个大型数据文件未下载，其 SHA256 为 `null`，由 M2-03 下载器补算/校验。
- 许可证据入口：Dataverse 元数据 API（[链接](https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/IXA7BM)）、[DrugBank Terms](https://trust.drugbank.com/drugbank-trust-center/terms-of-use)（非商业/不转载）、[UMLS License](https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html)（限制分发）、[DisGeNET plans](https://disgenet.com/plans)、[DrugCentral privacy](https://drugcentral.org/privacy)（CC BY-SA 4.0）；CTD/Mayo/其他上游的证据状态、URL 与未复核标记逐项在 `datasets.json` 的 `upstream_components`。
- **PrimeKG 导入决策：`hold`，`can_enter_build=false`**。数据集级 CC0 不自动清除 DrugBank、UMLS、Mayo Clinic、CTD、DisGeNET、SIDER 等上游限制，且未找到逐边上游许可映射；必须完成逐文件/逐边上游权利审计，或设计并记录仅使用已核验开放子集的合法方案，重新审计后才能改变状态。当前没有任何 PrimeKG 节点/关系进入 seed、发布图或事实。
- **其他候选**：UMLS 仅在本地对齐候选（`local_alignment_only`）；CMeKG 官方站点/GitHub 原始文件抓取失败、版本/许可未核实（hold）；DDXPlus/TriageAgent 直接访问超时，沿旧记录保持未核验候选（hold，评测用途）；MIMIC-IV-ED 仍为 `access_controlled`，不在公开图。不得把研究线索（如某些上游的开放许可搜索摘要）当作已核实许可。
- 验收对应测试：[`tests/test_datasets.py`](../tests/test_datasets.py) 检查版本/许可/11 文件/20 上游/校验和“已观察或明确未知”/hold 决策/来源记录一致性。

## 6. M0/M1 可审计种子：历史基线

以下保留已完成的 M0/M1 记录；它们证明种子质量与方法可行，不代表规模化目标已实现。路线目标以本页 §0/§1/§9 为准。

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
| 质量门 | M1-04 时点 57 项测试（当前 68 项）；当前 validate 0/0；事实 177/177 + ICD 9/9 引文命中；7/7 来源 HTTP 200 |
| 边界 | 导出是单向投影，不反向修改 JSONL；未做 Neo4j 性能/生产验证；全部 `ai-draft` |

实现文件：`edkg/neo4j.py`、`edkg/neo4j_cases.py`、`scripts/export_neo4j.py`、`scripts/verify_neo4j_queries.py`、`queries/README.md`、`neo4j/README.md`。

### 6.9 M1-05：质量评估、修正与 round 3 内部评审（2026-12-16）

| 项目 | 结果 |
|---|---|
| 抽样 | round 3 从 177 条事实中抽 20 条；固定 seed `20261120`；按 predicate 分层（每层 1 条，覆盖 14 个谓词），再从最大层补足至 20 条；最终 shuffle |
| 样本边界 | 覆盖导向，不是按事实总体患病率加权；结论仅对这 20 条负责，不能外推为全图准确率 |
| 评审材料 | `evaluation/m1-05/sample.json`、`sample_manifest.json`（仅审计，评审时隐藏）、`review_packet.md`（含 `assertion_type` 与 `inferred` 的 rationale）、`review_template.csv`、`review_a.csv`、`review_b.csv`、`report.json`；`round-1/`、`round-2/`、`round-3/` 保存历史与当前归档 |
| 工具 | `edkg/quality.py`；`scripts/m1_05_sample.py`；`scripts/m1_05_evaluate.py`；M1-05 完成时 61 项，当前 68 项（M2-01 新增 7 项数据集审计测试） |
| 指标 | 每位评审 strict/lenient 正确率；observed agreement、Cohen's kappa；A↔B 双向逐类 P/R/F1 与 macro-F1（评审者间一致性，不是外部 gold standard） |
| gate | 两位严格正确率均 ≥0.9，且 unanimous_correct_rate ≥0.9；未过则修数据，不改指标 |
| 历史 | round 1：A 13/7/0（65%）、B 17/3/0（85%），κ -0.0127，gate 未通过；round 2：A 13/7/0（65%）、B 11/9/0（55%），κ 0.7938，unanimous correct 11/20，gate 未通过；旧评分均归档，不得套用到后续样本 |
| round 3 当前状态 | **agent-team 内部评审 gate 通过**：A correct 18/partial 2/error 0（strict 90%、lenient 95%）；B 19/1/0（95%、97.5%）；observed 95%、κ 0.6429、unanimous correct 18/20、双向 macro-F1 0.8198；残余 partial 为 M105-08（仅 A 判 partial）与 M105-20（两人判 partial） |
| 数据修正 | 两轮共 192→177：round 1 删除 4 条低支持关系/处置事实并修正 ESI 引文；round 2 后删除 11 条低支持事实、去除无引文编辑性限定、扩写关键引文；10 条 `HAS_RISK_FACTOR` 改 `inferred` 并附 rationale（167 explicit + 10 inferred） |
| 评审模式与边界 | round 3 由用户指定的两名独立智能体评审者完成（模式 `agent-team`）；不能写成“人类盲评/临床验证”，全部事实仍 `ai-draft`；临床专家审核仍是独立事项 |
| 禁止 | 伪造评审/报告/指标；把合成测试标签当真实评审；把历史分数套到新样本；把内部 AI QA 写成临床验证 |

实现文件：`edkg/quality.py`、`scripts/m1_05_sample.py`、`scripts/m1_05_evaluate.py`、`evaluation/m1-05/README.md`、`evaluation/m1-05/round-1/README.md`、`evaluation/m1-05/round-2/README.md`、`evaluation/m1-05/round-3/`。

---

---

## 7. 规模化建图流水线（M2–M4）

> 本节是**待实施设计**。在 M2-01 完成许可审计、M2-02 冻结 Schema v0.3 之前，不向主数据导入任何大规模骨架，也不得把调研数字写成当前图数据。

### 7.1 来源治理：数据集登记与许可门

新增 `data/registry/datasets.json`（M2-01 创建）作为大规模来源的**唯一登记处**；`sources.json` 继续管理文本来源，二者通过 `dataset_id`/`source_id` 关联。

每条数据集登记至少包含：

- `dataset_id`、标题、发布方、版本/发布日、持久标识（DOI/URL）、获取日期；
- `license`、`license_url`、许可证据（官方页面/API 快照或原文引用）、`license_reviewed_by`/`license_reviewed_at`；
- `upstream_sources` 及逐源限制；`redistribution`（可再分发/仅本地/禁止）；`allowed_use`；
- 文件清单：文件名、字节数、MD5、SHA256（如可得）、记录数、下载 URL；
- 状态：`candidate` → `license_verified` → `imported` → `retired`；只有完成许可审查的版本（`license_verified` 及其后的 `imported`）才能进入构建；`candidate` 不得进入构建，`retired` 不得新增导入；
- 原始文件放 `data/raw/backbone/`（忽略提交），仓库只保留下载器、版本锁、校验和、许可证据和派生 manifest。

**PrimeKG 入口门（M2-01，2026-12-21 已完成）**：已核实并留痕数据集级 CC0 元数据、旧报告中 CC-BY-NC-4.0 说法的冲突以及上游限制；结论为 **hold**（`can_enter_build=false`），`src.harvard.primekg` 仍是 `candidate`，详见 §5.5 与 `data/registry/datasets.json`。在 hold 解除前不得进入构建；数据集级 CC0 不等于上游每一条关系都可无条件再分发，也不等于可直接作为 ED 临床知识使用。

**其他候选**：UMLS 只作本地概念对齐/术语规范化候选，未经许可审查不进入公开图；CMeKG/DDXPlus/TriageAgent 许可证与版本未核验前保持 candidate；MIMIC-IV-ED 仅在 DUA 与伦理合规前提下单独用于评测，不进入公开图谱。

### 7.2 Schema v0.3：证据分层与骨架类型

M2-02 负责起草、测试并冻结 v0.3；v0.2 的 135/177 种子与历史测试保持可读、可复现。

**证据分层（必须可判别）**：

| 等级 | 适用对象 | 核心 provenance | 审计方式 |
|---|---|---|---|
| **T1 text_span** | 当前 ED 文本事实与新增文本事实 | `source_id`、`locator`、`quote`、`assertion_type`、`review_status` | 原文连续引文审计 100% |
| **T2 structured_record** | PrimeKG 等开放骨架的节点/关系 | `dataset_id`、数据集版本、原始 ID/行号、文件校验和或行哈希、许可快照 | 逐条可回查源记录；不伪造原文 quote |
| **T3 inferred** | 由文本/骨架推理出的桥接或推断关系 | `evidence_refs`、`rationale`、`assertion_type=inferred` | 显式标记，不自动升级；不得只凭标签相似合并 |
| **design** | 流程/规则设计占位 | `rationale` | 不计入 500K 临床关系，不用于临床回答 |

- 边可聚合多条 `provenance_refs`；不能为了“单一来源”丢失证据。
- 所有查询/导出结果必须携带 `evidence_tier` 与来源标识；T2 不显示为“指南原文”。
- `review_status` 不得把导入数据标为 `human-reviewed`/`clinician-approved`；结构化数据的审核状态由 v0.3 Schema 明确冻结。

**骨架实体/关系（M2-02 冻结，不预设最终命名）**：

- 新增或映射：`Drug`、`Anatomy`、`Exposure`、`BiologicalEntity`（基因/蛋白/通路等仅作为骨架上下文）；不得把全部骨架节点硬塞入 ED `Condition`。
- 关系按原始语义映射/新增候选：`HAS_INDICATION`、`CONTRAINDICATED_IN`、`HAS_SIDE_EFFECT`、`HAS_PHENOTYPE`、`LOCATED_IN`、`HAS_EXPOSURE`、`ASSOCIATED_WITH`；不得把所有 drug-disease 行压成 `TREATS`。
- 流程知识候选类型：`CareStep`、`DecisionRule`；候选关系：`HAS_PATHWAY_STEP`、`NEXT_PATHWAY_STEP`、`TRIGGERS_CONSULT`、`REFERRED_TO`、`OCCURS_IN_STAGE`、`PRECEDES`。最终名称以 v0.3 冻结为准。
- `Visit`/`CareEvent` 不装公开真实患者记录；未来受控评测/合成病例使用独立数据集和命名空间。

**身份**：骨架 ID 采用独立命名空间（如 `pmkg:<原始 ID>`）；外部标识进入 `external_ids`，不覆盖历史 ID；同义词/别名不是新实体；桥接/合并必须有 `crosswalk` 记录（源 ID→目标 ID、匹配类型、证据、审核状态）。

### 7.3 骨架适配与规范化导入（M2-03）

计划新增 `scripts/build_backbone.py`（名称可随 M2-02 冻结；当前尚未实现），适配器必须：

1. 读取本地已校验的已许可数据文件，校验文件字节数/MD5/SHA256 与许可快照；校验失败即中止。
2. 输出规范节点/关系记录：规范 ID、类型、标签/别名、原始 ID、原始谓词、数据集版本、记录定位（行号/主键）、T2 provenance。
3. 明确类型与关系映射表；未映射的原始类型/谓词进入 `unmapped_report`，不得静默丢弃或改名后冒充已理解。
4. 无向关系执行规范化（固定方向或显式 `UNDIRECTED`）；同一 `(subject,predicate,object)` 合并 `provenance_refs`，不重复计边；自环和悬空引用单独报告。
5. 原始行数/规范化记录数/去重后节点数/唯一关系数分别写入构建报告；不从记录数推算“知识质量”。

### 7.4 融合、ED bridge 与别名（M2-04 / M3）

- 第一阶段只做**可解释、可回退**的候选桥接：原始编码（如已核验的 ICD-10）、外部标识、标准标签/同义词；没有证据时允许 `no_map`，不可强配。
- 每个桥接记录保留：源实体 ID、候选骨架节点、匹配类型（exact/close/broader/narrower/no_map）、匹配依据、来源 URL/引文、置信度、审核状态。
- 仅 `reviewed` 且 rationale 完整的桥接进入发布图；未审核候选不自动合并为同一实体；ED 层/骨架层各自计数，并单独报告“ED bridge 关系数”。
- M2 目标：对当前种子 18 个 Condition 和关键检查/处置概念形成首轮桥接覆盖报告；M3 要求至少 30 个优先病种全部有明确桥接状态（包括 `no_map` 的说明）。
- UMLS/其他受限词表只在许可允许的本地对齐中使用；不把 UMLS 子集或原始表复制进仓库/发布图。

### 7.5 ED 流程知识层（M2-06 / M3）

“会诊知识”不能只停在主诉—病种—检查表。M2 起把流程作为独立知识层：

- 六个阶段：`triage`（分诊）、`workup`（检查检验）、`differential`（鉴别）、`consult`（会诊/转诊）、`disposition`（处置/去向）、`outcome`（转归/复诊）。
- 流程节点/步骤须来自 `verified` 指南/共识/官方手册的显式语句或明确标注的 design/inferred；每条 T1 事实保留 `source_id + locator + quote`。
- 流程节点用于描述**知识级路径**（触发条件、步骤顺序、会诊/转诊触发、处置去向），不是实际患者事件日志。
- M2 种子目标：六阶段均有受来源约束的候选步骤/规则登记；M4 前 ED 文本证据层+流程知识层合计≥1,000 实体/5,000 关系、覆盖≥30 个常见/高危病种；其中 T1 事实引文审计 100%。
- “会诊”关系只在来源明确写“应请/建议 XX 科”时进入 explicit；无法回查语句的只能候选 rationale，不进入临床关系计数。

### 7.6 构建、版本化与发布（M2-05 / M2-07 / M4）

- 规范中间产物建议为 JSONL 或 JSONL.gz；如使用 Parquet/性能工具只作为构建依赖，不破坏 `edkg` 核心零第三方依赖的读取路径。
- 构建流水线（计划新增，未实现）：`license check → backbone normalize → bridge join → process/text merge → schema/domain validation → dedup/reference audit → quality gates → release manifest → Neo4j projection`。
- 每次发布生成：`build_manifest.json`（版本、输入哈希、命令、环境、记录数）、`dedup_report`、`unmapped_report`、`provenance_coverage`、`license_report`、`quality_report`、变更日志。
- Neo4j 是投影而非唯一存储；发布以 JSONL/发布包为准，Cypher 导入脚本由构建产物重新生成。
- 发布标签：`edkg-v0.3`/后续版本；人工临床验证仍单独标注，内部 AI QA 不写成临床验证。

### 7.7 计数控制与规模报告（每个发布必须输出）

| 计数 | 用途 |
|---|---|
| 原始节点/关系行数 | 来源审计；不作为最终规模 |
| 规范化去重后的实体数 | 对照 100K 目标的实体口径；按层/类型/来源拆分 |
| 唯一有类型关系数 `(s,p,o)` | 对照 500K 目标的关系口径；按层/谓词/证据等级拆分 |
| 证据引用数/`provenance_refs` | 说明多来源合并，不能重复计入关系数 |
| ED 文本证据层与流程层实体/关系 | 证明 ED 研究增量，不与骨架总量混报 |
| 桥接关系数 | ED bridge 覆盖率与质量 |

每个阶段同时报告**骨架层 / ED 文本层 / ED bridge / 流程层**贡献，不能只报一个总数。若去重后不足目标，只允许增加已核验来源或完善抽取，不得复制边、拆分别名、把同一概念重复塞入不同类型或把 design 计入临床数量。

---

## 8. 评估、质量门与研究评测

### 8.1 确定性硬门（每次构建必须 100% 通过）

- Schema/域/值域校验 0 error；引用完整性 0 dangling；重复 `(subject,predicate,object)` 0；无向边重复 0。
- 所有 T1 事实：`source_id` 为 `verified`、引文审计 100% 通过；`assertion_type` 与 rationale/引文约束符合 Schema。
- 所有 T2 边：有 dataset/version/记录定位/文件校验和/许可快照；不能编造 `quote`。
- 所有 T3 边：有 rationale 与 evidence_refs；所有 design 排除在临床关系计数之外。
- 许可清单完整；候选/受限来源无发布边；原始大文件不在 Git；同一版本的输入哈希可重算。
- 现有种子回归：当前 68 项测试、177 事实的引文审计和历史 M1 结果不被新流水线破坏（新增 Schema 兼容测试）。

### 8.2 内容质量抽样（不能只沿用 20 条）

- 抽样按 `evidence_tier × predicate × dataset/来源` 分层随机，固定 seed 并记录；报告样本数、抽样框、置信区间（Wilson 或等价），不把插值当总体真值。
- M2/M3：每个关键发布层至少 30 条可审核样本；M4：每个高风险层/主要来源至少 50 条并做跨层加权汇总。样本不足的层必须标“未评估”，不得用其他层成绩替代。
- 评审保持双人独立 + 分歧裁决；模式（agent-team/human/clinical）逐条记录。智能体团队评审是内部 QA，不是人类盲评或临床验证；临床专家审核继续单独管理。
- 质量门建议：确定性门全过；内部 QA 总体 strict 正确率≥90%，高风险层不得低于 85%，所有 error 项必须修复/降级并留痕；具体抽样协议由 M2-07 定稿。阈值是计划目标，不是已达成结果。
- 每个报告同时给出评审者间一致性（observed agreement、kappa、逐类 P/R/F1 macro）与局限；不加权、不隐藏分层差异、不将一致性等同于准确率。

### 8.3 图谱任务与下游评测（M3–M4）

- L2 结构任务：链接预测 MRR/Hits@K（保留时间/来源隔离的 holdout）、路径检索、规则一致性、查询正确率。
- L3 下游任务：分诊/鉴别/会诊/处置辅助评测；DDXPlus/TriageAgent 等仅在许可证核验后使用；MIMIC-IV-ED 仅在 DUA/伦理合规的受控环境使用，绝不进入公开图。
- 对照至少包括：无检索 LLM、文本 RAG、通用图谱、ED-ConsultKG；指标与数据版本固定，报告失败案例和泄漏风险。
- 临床安全边界：所有 ED 事实保持 `ai-draft`，除具名人类审核留痕外不得改写为临床已验证；不用于真实患者诊疗、计费或自动分诊。

### 8.4 发布报告最小集合

`license_report`、`build_manifest`、`count_report`（分层）、`validation_report`、`quote_audit`、`dedup_report`、`unmapped_report`、`quality_report`、`eval_report`、`known_limitations`。报告必须能从版本化输入重建；没有重建证据的数字不进入对外摘要。

---

## 9. 路线图：分阶段规模目标

| 阶段 | 实体目标 | 关系目标 | 必交付与退出门 |
|---|---:|---:|---|
| **M1 种子（已完成，冻结）** | 135 | 177 | 文本证据可审计种子；M1 完成时 61 项测试（当前 68 项）；round 3 内部 AI QA 通过；全部 `ai-draft`。不得改写为大规模已验证图谱 |
| **M2 规模化基座（进行中；M2-01 完成）** | ≥30,000 | ≥120,000 | M2-01 许可审计（PrimeKG hold、不导入）；M2-02 v0.3 Schema；M2-03 PrimeKG 适配器/导入演示（须先解除 hold）；M2-04 桥接种子；M2-05 构建/清单；M2-06 六阶段流程种子；M2-07 质量门；所有硬门通过 |
| **M3 ED 桥接与流程规模化** | ≥60,000 | ≥300,000 | ED bridge 覆盖≥30 优先病种（有状态）；ED 文本+流程层≥1,000 实体/5,000 关系；六阶段均有用引文支撑的流程知识；L2/L3 评测初版 |
| **M4 最终发布** | **≥100,000** | **≥500,000** | 去重后达标；许可/来源/证据/质量硬门；ED 层最低存在性目标达标；可复现发布包、质量报告、论文/研究材料；仍标注非临床验证 |

补充规则：

- 目标数字是**验收下限**，不保证由 PrimeKG 原始量直接得到；必须按 §7.7 去重后实测。若临床子图不足 100K/500K，M2-04 结束后另立任务评估第二个许可可核验骨架；不得用未核验来源凑数。
- PrimeKG 全量节点/关系原始规模已是 129,375/4,050,249（Dataverse 版本 2.0 发布说明/论文口径）；这只能证明候选骨架的量级，不等于 ED 图谱完成或质量通过。
- M1-06（病种级专科会诊）和 M1-07（低危病种结构化）保留为种子层 backlog，不阻止 M2 启动；如完成须继续遵循 T1 引文门并纳入种子回归。
- 临床专家审核、MIMIC DUA、第三方许可仍是独立阻塞项；不因路线升级而视为完成。

---

## 10. 仓库结构（目标，随 M2 任务落地）

以下为现有路径与 M2 计划新增路径的对照；带“计划”的路径尚不存在：

```text
data/
  registry/
    sources.json              # 现有：文本来源登记（当前 7 verified / 1 access / 3 candidate）
    icd10.json                # 现有：9 条逐病种 ICD-10 映射
    datasets.json             # 现有（M2-01）：结构化数据集/版本/许可/校验和/导入决策
  kg/                         # 现有：135 实体 / 177 事实（v0.2 种子）
  raw/backbone/               # 计划 M2：原始骨架缓存，忽略 Git
  build/                      # 计划 M2：规范化中间产物与 manifest
schema/edkg.schema.json       # v0.2；M2-02 起草 v0.3（兼容迁移）
edkg/                         # 现有：loader/validate/query/stats/neo4j/quality
scripts/                      # 现有审计/验证/导出/抽样脚本；M2 增加构建/桥接脚本
queries/ neo4j/               # 现有 M1 用例与投影；由发布构建重新生成
evaluation/                   # 现有 M1-05 评审档案；M2 增加规模化 QA 报告
tests/                        # 现有 68 项（含 test_datasets.py）；M2 增加 Schema/适配器/去重测试
docs/research/                # 原始报告与图（带引用警示）
```

目录/文件名将在 M2-01/M2-02 任务中冻结；本表不表示相应功能或数据已实现。

---

## 11. 风险与对策

| 风险 | 触发信号 | 对策 |
|---|---|---|
| 许可判断错误 | PrimeKG 报告声称与 Dataverse 元数据冲突；上游来源限制不清 | M2-01 逐项核验并保存证据；未核验不导入/不发布；UMLS 等受限资源只做本地候选 |
| 规模增长但 ED 价值未增长 | 只报导入行数；ED 文本/流程层为空 | 分层计数；ED 层最低存在性目标；M4 发布门检查 ED 贡献 |
| 实体合并/桥接错误 | 仅按同名合并；bridge 无证据 | 保留命名空间；crosswalk 记录 + 人工/AI 审核；`no_map` 允许；不自动合并 |
| 边数注水 | 重复边、正反各算、别名拆节点、把设计关系计入临床 | 唯一三元组去重、固定无向规范、身份去重、design 排除、构建报告复算 |
| 证据形态被破坏 | 给 T2 编造 quote；把推断当 explicit | Schema v0.3 判别证据等级；T1 引文审计、T2 哈希、T3 rationale；禁止证伪 |
| 质量评估不可信 | 20 条样本外推 100K；只看一种指标 | 分层随机抽样、样本量与 Wilson CI、双人独立+裁决、报告局限；保留种子回归 |
| 临床安全/边界滑移 | 把内部 AI QA 写成临床验证；引入真实患者记录 | 全部 ai-draft；具名人类审核才升级；患者数据只进受控评测层；公开图无患者实例 |
| 规模实现工程瓶颈 | 10万/50万数据在内存/导入中超时 | M2 先做小切片纵向演示；流式/批处理；JSONL.gz/可选列式产物；Neo4j 仅投影 |
| 来源漂移/不可复现 | 版本/URL 变更、文件哈希不符 | 版本锁、SHA256/MD5 清单、下载器和许可快照；定期 `verify_sources`；失败即停 |
| 路线再次被旧 TODO 拉回手工 | 继续只做几十条手工事实，M2 无进展 | 本页 v0.3 与 TODO M2 为准；旧 M1-06/07 仅 backlog；每个阶段设退出门 |

---

## 12. 执行顺序（优先队列）

1. **M2-01 许可与数据审计（2026-12-21 完成）**：`datasets.json` 已创建；PrimeKG 数据集级 CC0、11 文件/20 上游；上游限制未清 → **hold**。无此门不碰原始数据。
2. **M2-02 Schema v0.3 冻结**：证据分层、骨架类型/关系、流程类型、命名空间与迁移测试。
3. **M2-03 骨架适配器 + 小切片导入**：验证 T2 provenance、记录定位、去重与报告；再扩大全量。**前置：先解除 PrimeKG 的 hold 或改用已完成许可核验的来源。**
4. **M2-04 ED bridge 种子**：对 18 个种子 Condition 与关键检查/处置做候选桥接；不放宽匹配。
5. **M2-05 构建流水线与发布清单**：输入哈希→规范化→校验→去重→清单；实现确定性构建。
6. **M2-06 六阶段流程知识种子**：先补有引文的流程步骤，不造路径。
7. **M2-07 规模化评估/质量门与 M2 出口评审**：分层抽样协议、报告、30K/120K 退出门。
8. **M3**：在 M2 出口后扩展桥接/流程/评测至 60K/300K；补下游实验。
9. **M4**：100K/500K 去重后达标 + 全部门禁 + 发布/论文材料。

---

## 13. 调研证据、决策与未决问题（2026-12-20 初查；2026-12-21 M2-01 核验修订）

### 13.1 已核验的规划证据

- **PrimeKG**：官方 Dataverse API `https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/IXA7BM` 元数据（2026-12-21 核验）显示 latest version 2（minor 1）、license CC0 1.0、**11 个文件条目**、20 个上游数据集、17,080 diseases、4,050,249 relationships；论文 `https://www.nature.com/articles/s41597-023-01960-3` 报告 129,375 nodes / 4,050,249 relationships、10 node types。文件校验和/大小/证据与 hold 决策已正式登记在 `data/registry/datasets.json`（M2-01）。
- **UMLS**：NLM License Agreement `https://www.nlm.nih.gov/research/umls/knowledge_sources/metathesaurus/release/license_agreement.html` 禁止未经允许分发 UMLS 或其子集；部分源词表类别 1–4 还有额外限制。仅作本地候选，不进公开图。
- **CMeKG**：官方站点 `https://cmekg.pcl.ac.cn/` 本次请求 DNS 失败，GitHub 原始文件连接超时；旧报告的 6.2 万实体/37.4 万关系及许可/可再分发状态未核实，保持 candidate，不进入任何计划数字。
- **当前本地基线**：`python -m edkg stats` 实测 135 实体 / 177 事实 / 11 来源；7 个 verified 文本来源，88/177 条事实来自胸痛共识；当前 68 项测试与 177 条引文审计通过（见 M1 基线及 M2-01 测试）。旧 PLAN/SCHEMA 中“当前只允许 explicit”等陈旧表述由 v0.3 修订纠正。

### 13.2 尚未解决、必须由后续任务关闭的问题

1. PrimeKG 数据集级 CC0 与旧报告/仓库候选记录的许可冲突，以及其上游来源/文件的再分发限制（M2-01）。
2. 全量导入去重后的实际实体/关系数，以及临床子图是否足够达到 100K/500K；如不足是否需要第二个许可可核验骨架（M2-03/04）。
3. 结构化骨架的审核状态枚举、T2 provenance 的字段细节与 v0.2→v0.3 兼容迁移（M2-02）。
4. ED bridge 的匹配标准、术语/编码覆盖和误合并控制（M2-04）。
5. 流程层六阶段的来源可用性、步骤/规则 Schema 与规模达标路径（M2-06/M3）。
6. 大规模分层的抽样规模、评审者组织和外部临床复核安排（M2-07；临床验证仍是独立事项，所有事实保持 `ai-draft`）。
7. UMLS/CMeKG/DDXPlus/TriageAgent/MIMIC 的有效许可证、版本和受控使用方式；未核验前不进入公开构建或评测。

> 本计划版本：**v0.3（2026-12-20）**。M0/M1 数字是历史基线，M2–M4 数字是目标；不得把规划目标、候选数据集的原始行数或内部 QA 结果写成已完成的 ED 知识或临床验证。
