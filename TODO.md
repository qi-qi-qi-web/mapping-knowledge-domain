# TODO

> 状态：`[ ]` 未开始｜`[~]` 进行中｜`[x]` 完成｜`[!]` 阻塞
> 规则见 [`Agent.md`](Agent.md)；方案见 [`docs/PLAN.md`](docs/PLAN.md)；历史见 [`DEVLOG.md`](DEVLOG.md)。
> **当前基线（2026-12-21）**：135 实体 / 177 事实；68 项测试；7 个 verified 文本来源；全部 ED 文本事实 `ai-draft`。M1-05 round 3 为内部智能体团队评审，非临床验证。M2-01 数据集许可审计已完成，PrimeKG 结论为 hold。
> **路线目标（PLAN v0.3）**：M4 达到 **≥100,000 实体 / ≥500,000 唯一关系**（按 PLAN §1.2 去重口径）；M2 起接入许可已核验的开放结构化骨架（首个候选 PrimeKG），同时建设 ED 文本证据层、ED bridge 与流程知识层。计划数字不是当前成果；不得用未核验来源、重复边或 design 关系凑数。

## M0：胸痛最小可行版本（已完成，历史）

- [x] **M0-01** Schema v0.1（15 类实体、21 类关系、provenance、审核状态）— `validate --strict` 0 错误。
- [x] **M0-02** 来源登记（3 verified / 1 access_controlled / 4 candidate；M0 时点）— 事实只引用 verified，candidate 不入事实。
- [x] **M0-03** 胸痛种子图谱（80 实体 / 116 事实）— ≥4 个高危病种，全部有来源/定位/引文。
- [x] **M0-04** 中国四级分诊（级别/颜色/响应时限/分区/关键指标）— 不与 ESI 映射。
- [x] **M0-05** 零依赖工具链（validate/stats/query/CLI）。
- [x] **M0-06** 引文审计与来源核验脚本 — M0 时点 116/116 引文、3/3 开放来源 HTTP 200。
- [x] **M0-07** 单元测试（M0 时点 30 项；当前 68 项）。
- [x] **M0-08** 文档：Agent/PLAN/SCHEMA/MVP/README/DEVLOG/NOTICE/LICENSE。
- [x] **M0-09** 原报告与图复制到 `docs/research/`，加引用警示。
- [x] **M0-10** 提交到远端仓库并验证 — 历史 main `d39f783e72e6d88ae584676ea505576a344a84c9`；CI run `40813253228` success。

## M1：可审计种子（核心 M1-01…M1-05 已完成并冻结为回归基线）

- [x] **M1-01** ESI v4 五级标准抽取 — `scale.esi_v4_2005` + 5 级别 + 8 个 `TriageCriterion`；查询 `--scale esi_v4_2005`；不与四级映射。
- [x] **M1-01b** ESI 危险区年龄分层阈值 — 4 个年龄段；HR/RR 文本引文；SaO2<92% 为 Figure 6-1 图像目视转录（裁剪图 `docs/research/figures/esi_fig6_1_danger_zone.png`）。
- [x] **M1-02** WHO ICD-10 编码核验与填充 — 9 条映射，8 个 `Condition.icd10`；ACS 为 `no_single_code`；WHO 来源 verified/m1、quotes-only；不做批量导出。
- [x] **M1-03** 新增呼吸困难/腹痛/发热 3 主诉 — 9 Condition；来源为 3 份 MSD 页面；当时 135 实体 / 192 事实；ICD-10 不新增。
- [x] **M1-04** Neo4j/Cypher 导出与 10 个查询用例 — 135 节点 / 177 关系（M1-05 修正后）、14 谓词、27 个 CSV；10 个用例离线校验通过；**未在真实 Neo4j 实例执行导入**。
- [x] **M1-05** 质量评估、数据修正与 round 3 内部评审 — 当前 177 事实（167 explicit + 10 inferred），全部 `ai-draft`；round 3 A strict 90% / B 95%，unanimous correct 18/20（90%），κ 0.6429，gate 通过；报告见 `evaluation/m1-05/report.json` 与 `evaluation/m1-05/README.md`。
  - 边界：独立智能体评审者（模式 `agent-team`）是内部知识质量 QA，不是人类盲评或临床验证；样本为覆盖导向 20 条，不能外推全图；历史 round 1/2 均未通过并已归档。
- [ ] **M1-06** 病种级专科会诊（种子层 backlog，低优先级；不阻止 M2 启动）
  - 只在指南明确写“应请 XX 科”时添加 `CONSULT`；每条有引文；无来源不写。
- [ ] **M1-07** 低危病种结构化（种子层 backlog，低优先级；不阻止 M2 启动）
  - 稳定性冠心病/GERD/肋软骨炎/神经官能症补表现/检查/处置；有来源才写。

## M2：规模化基座（下一阶段；先从许可与 Schema 起步）

> M2 出口目标：去重后 **≥30,000 实体 / ≥120,000 唯一关系**；至少一个许可已核验的开放骨架完成确定性导入；ED 桥接与流程种子有可审计报告；所有硬门通过。任务按 M2-01 → M2-07 顺序推进；未完成 M2-01/M2-02 前不向主数据导入骨架。

- [x] **M2-01** 大规模数据集许可、版本与来源审计（2026-12-21 完成）
  - 创建 `data/registry/datasets.json`；登记 PrimeKG v2.0（DOI 10.7910/DVN/IXA7BM）版本/许可/文件 MD5/SHA256/记录数/上游来源。
  - 核实并留痕：Dataverse 元数据 CC0 1.0 与旧报告/`sources.json`“CC-BY-NC-4.0 未核验”说法的冲突；审查其上游来源/文件的限制。
  - 评估 UMLS（仅本地对齐候选）、CMeKG、DDXPlus、TriageAgent；未核验前保持 candidate；原始大文件不入 Git。
  - 验收：许可证据可回查；PrimeKG 状态是否可进入导入有明确结论与理由；`sources.json`/docs 的记录一致；无许可不清的数据进入构建。
  - 结果：`datasets.json` v0.1.0 共 5 个数据集，全部 `candidate`、`used_in=[]`；PrimeKG 为 **import decision `hold`、`can_enter_build=false`**——Dataverse latestVersion 2（minor 1）有 11 个文件、20 个上游数据集，数据集级许可为 CC0 1.0，但 DrugBank/UMLS/Mayo Clinic/CTD/DisGeNET/SIDER 等上游限制未清，且无逐边上游许可映射。`sources.json` 已更正旧 CC-BY-NC-4.0 说法并记录 2026-12-21 核验；UMLS 为 local_alignment_only，CMeKG/DDXPlus/TriageAgent 继续 hold。
  - 校验和：11 个文件的 Dataverse MD5、大小与 ID 已登记；仅已下载的 README 计算 SHA256，其余 SHA256 为 `null`（未下载/未计算，不伪造），由 M2-03 下载器补算；大文件不进 Git。新增 `tests/test_datasets.py` 7 项测试覆盖上述约束。
- [ ] **M2-02** Schema v0.3 设计与测试（证据分层是入口）
  - 定义 T1 `text_span`、T2 `structured_record`、T3 `inferred`、`design`；每类的 provenance、断言类型与审计规则；不再要求 T2 伪造 quote。
  - 扩展/映射骨架实体与关系（`Drug`/`Anatomy`/`Exposure`/`BiologicalEntity`；`HAS_INDICATION`/`CONTRAINDICATED_IN`/`HAS_SIDE_EFFECT`/`HAS_PHENOTYPE` 等），保留 ED 层与命名空间。
  - 流程知识候选类型/关系、桥接表示、版本/迁移与 v0.2 兼容；更新 `docs/SCHEMA.md`。
  - 验收：v0.2 的 135/177 种子仍通过迁移/兼容测试；v0.3 正反例测试覆盖 T1/T2/T3/design、引用完整性与去重；未把全部骨架节点压成 ED Condition。
- [ ] **M2-03** PrimeKG 骨架适配器与小切片→全量导入
  - 下载器/校验器：版本锁定、文件 MD5/SHA256、原始缓存 `data/raw/backbone/` 不入 Git；适配器映射类型/谓词、保留原始 ID/行定位、T2 provenance。
  - 无向关系规范化；唯一 `(s,p,o)` 去重并聚合证据引用；未映射类型/谓词和悬空引用写报告；不得静默丢弃或改名冒充。
  - 先做小切片纵向验证（输入校验→规范化→引用→报告），通过后再扩大；实测原始记录、去重后实体/关系计数。
  - 验收：同版本/同输入重复构建结果一致；每条 T2 边可回查源记录和文件哈希；0 悬空引用/0 重复边；不计入 ED 文本事实。
- [ ] **M2-04** ED bridge（概念/术语/编码桥接）种子
  - 对 18 个种子 Condition 及关键检查、处置概念生成候选 `crosswalk`：exact/close/broader/narrower/no_map；保留匹配依据、来源、置信度、审核状态。
  - 允许并登记 `no_map`；仅 reviewed 且理由完整的桥接进入发布图；不按同名自动合并，不用未许可 UMLS/受限词表公开分发。
  - 验收：每个种子 Condition 有明确桥接状态（含 no_map 说明）；桥接边单独计数/报告；无未审核自动合并；ED 层/骨架层身份保留。
- [ ] **M2-05** 构建流水线与版本化清单
  - 实现计划中的许可检查→骨架规范化→桥接→文本/流程合并→校验→去重→manifest→Neo4j 投影；核心读取保持零第三方依赖（可用 JSONL/JSONL.gz；可选列式仅构建期）。
  - `build_manifest.json` 记录输入哈希、命令/版本、记录计数；输出 license/dedup/unmapped/provenance/quality 报告；从干净 checkout 可重建。
  - 验收：两次构建结果与哈希可复现；Neo4j 投影仅由发布产物生成；不以脚本/图表存在冒充已实现。
- [ ] **M2-06** ED 流程知识层种子（六阶段）
  - 覆盖 `triage`→`workup`→`differential`→`consult`→`disposition`→`outcome`；只有指南/共识/官方手册显式语句或明确标记的 design/inferred 才进入。
  - 流程节点/步骤/触发/会诊路径为知识级，不含真实患者 `Visit/CareEvent`；每条 T1 流程事实有 source/locator/quote；候选 `CareStep`/`DecisionRule` 按 M2-02 冻结。
  - 验收：六阶段均有受来源约束的流程步骤/规则项（首批合计≥30 条候选，其中可转 T1 的通过引文审计）；报告各阶段覆盖与缺口；不造路径。
- [ ] **M2-07** 规模化质量/评估基座与 M2 出口评审
  - 建立分层随机抽样/审核协议（按 evidence tier×predicate×来源；固定 seed；报告样本量与 Wilson 95% CI；关键层≥30 条）。
  - 双人独立评审+分歧裁决；模式逐条记录；确定性硬门、许可/去重/引用/引文审计报告；不把一致性当准确率、不把 20 条种子样本外推。
  - 出口验收：去重后 **≥30,000 实体 / ≥120,000 唯一关系**；至少一个骨架完成可复现导入；T1 引文 100%；T2 记录/哈希 100%；重复/悬空 0；许可清单完整；质量报告按层；ED 桥接与六阶段流程种子可审计；记录下一阶段缺口（如临床子图不足则评估第二许可可核验骨架）。
  - 注：上述验收为 M2 出口目标；当前尚未开始，不得提前勾选。

## M3：ED 桥接与流程规模化（M2 出口后启动）

- [ ] **M3-01** 扩大骨架/桥接并达到去重后 **≥60,000 实体 / ≥300,000 关系**；优先使用已核验骨架，必要时按 M2-01 流程引入第二许可可核验骨架；拒绝重复计数。
- [ ] **M3-02** ED 文本证据层+流程层达到 **≥1,000 实体 / ≥5,000 关系**；六阶段均有来源引文，覆盖 **≥30 个**急诊常见/高危病种（优先病种均有桥接状态）。
- [ ] **M3-03** L2 图谱任务评测：链接预测 MRR/Hits@K（隔离来源/时间/抽取的 holdout）、路径检索、规则一致性；保留失败案例。
- [ ] **M3-04** 下游任务准备与合规评测：DDXPlus/TriageAgent 仅许可核验后；MIMIC-IV-ED 仅 DUA/伦理合规受控环境；对照无检索 LLM、文本 RAG、通用图谱、ED-ConsultKG；不得用未授权数据。
- [ ] **M3-05** 规模化质量报告与 M3 出口评审；记录分层指标、置信区间、局限和进入 M4 的差额。

## M4：最终发布与研究产出（目标）

- [ ] **M4-01** 去重后达到 **≥100,000 实体 / ≥500,000 唯一关系**；按层报告骨架层、ED 文本层、ED bridge、流程层贡献，数字可复算。
- [ ] **M4-02** 完成全部硬门：许可、Schema、T1 引文、T2 记录/哈希、T3 rationale、0 重复/悬空、分层质量门、ED 最低存在性目标、可复现干净构建。
- [ ] **M4-03** 生成最终发布包与研究报告/论文材料；列明数据/代码/许可边界；所有 ED 事实维持 `ai-draft`，除非有独立具名人类审核记录。
- [ ] **M4-04** 若需声称临床验证，另立经伦理合规的临床研究/专家复核；不把内部 AI 团队 QA 或图谱规模写成临床验证。

## 阻塞/等待

- [!] **B-01 临床专家审核**：上线/临床声明前仍需急诊、心内科及临床编码员独立审核；M1-05 的智能体团队内部评审已完成但不等于临床验证；所有事实保持 `ai-draft`。
- [!] **B-02 MIMIC-IV-ED**：CITI 培训 + PhysioNet DUA；未完成前不使用、不提交任何记录级数据，不进入公开图。
- [!] **B-03 第三方许可证与版本**：M2-01 已完成 PrimeKG 审计，结论为 `hold`/不进入构建：数据集级 CC0 已核实，但 20 个上游中含 DrugBank/UMLS/Mayo Clinic/CTD/DisGeNET/SIDER 等受限/非商业来源，逐边上游许可映射缺失；须先解决上游权利或明确合法开放子集后再复审。DDXPlus、TriageAgent、CMeKG 继续 `candidate`/未核验；UMLS 仅本地对齐候选。未核验不导入。
- [x] **B-04 WHO ICD 编码**：9 条逐病种核验（8 个编码 + ACS 无单一码）；不做全量/批量导出；映射待临床编码员复核。
- [x] **B-05 历史 GitHub git 传输问题**：已有自定义传输记录（见 DEVLOG）；新环境优先常规 git，不改变数据/许可门。

## 维护性待办

- [ ] 每季度重跑 `scripts/verify_sources.py`，更新 `verification.checked_at`；文件哈希/许可变更留痕。
- [ ] 每次指南/数据集更新后检查旧事实/边，标 `deprecated`/`valid_to` 或 `retired`，记录迁移。
- [ ] 补齐 `docs/SCHEMA.md` 与 Schema 的自动一致性检查（M2-02 一并做）。
- [ ] 将现有 `scripts/export_neo4j.py` 纳入 M2-05 构建入口并评估统一导出 CLI；现有 M1-04 脚本与 10 个用例保留回归。
- [ ] 请临床编码员复核 8 条 `Condition.icd10` 与 1 条 `no_single_code`（M1-02 遗留）。
- [ ] M1-05 残余 2 条非阻断 partial（M105-08、M105-20）在后续文本层修订时跟踪；不得将其抹掉或改变历史报告。
