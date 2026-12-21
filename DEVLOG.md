# DEVLOG

> 追加式变更记录。新条目置于最上方；不改写历史，更正用新条目。
> 每条至少包含：日期、阶段、完成、决策、验证、commit、遗留/阻塞。

---

## 2026-12-21 | M2-01：大规模数据集许可、版本与来源审计（PrimeKG 结论：hold）

### 背景

- 按用户“下一步”进入 TODO M2-01。基线：135 实体 / 177 事实、61 项测试、7 个 verified 文本来源；PLAN v0.3 规定先审计许可与版本，再决定是否导入骨架。
- 此前 PLAN v0.3 的初查记录有两点需要修正：Dataverse 元数据的文件条目是 **11 个**（README 的 20 是上游数据集数，不是文件数）；`sources.json` 中 PrimeKG 的“CC-BY-NC-4.0（报告声称、未核验）”与当前 Dataverse 元数据的 **CC0 1.0** 冲突。

### 完成

- 新增 `data/registry/datasets.json` v0.1.0（2026-12-21 核验）：5 个记录（PrimeKG、UMLS、CMeKG、DDXPlus、TriageAgent）全部为 `candidate`、`used_in=[]`；含治理策略、版本/许可、11 个文件的 ID/大小/MD5/SHA256 状态、20 个上游成分的证据与导入决策。
- 核实 PrimeKG Dataverse 元数据（API HTTP 200；缓存 `data/raw/backbone/primekg/dataset-metadata.json`）：`latestVersion` versionNumber 2 / minor 1 / RELEASED；datasetId 4887685、versionId 326818；许可元数据 `CC0 1.0`（SPDX `CC0-1.0`）；**11 个文件**；README 与论文报告 129,375 nodes / 4,050,249 relationships / 17,080 diseases（文献报告，未从大文件复算）。README `README.txt` 已下载（3,137 bytes，SHA256 `974bf811...46b927`）；其余大文件未下载，SHA256 记 `null`（未计算，不伪造），MD5 均来自 Dataverse 元数据。
- 修正 `data/registry/sources.json` 的 PrimeKG 记录：year 2022；license 改为“CC0 1.0（Dataverse 数据集元数据；上游限制未清）”；redistribution 改为“not_cleared”；`verification` 更新为 2026-12-21 / `dataverse_api+official_terms` / HTTP 200 / 12,458 bytes；仍为 `candidate`、`used_in=[]`。
- 评估其他候选：UMLS → `local_alignment_only`（NLM 协议限制分发 UMLS 或其子集，禁止进入公开产物）；CMeKG → hold（官方站点/GitHub 抓取失败，许可/版本未知）；DDXPlus、TriageAgent → hold（直接访问超时，沿旧记录保持未核验，仅评测候选）。MIMIC-IV-ED 仍 `access_controlled`。
- 同步更新 `docs/PLAN.md` v0.3.1（§5.2、§5.3 修正、§5.5 审计结果）、`README.md`、`Agent.md` v0.2.1、`TODO.md`（M2-01 勾选、B-03 更新）。
- 新增 `tests/test_datasets.py`（7 项）：数据集清单/唯一性、PrimeKG 版本与计数、MD5/SHA256 的“已观察或明确未知”、hold 决策与阻断上游、上游证据状态、其他候选保持 hold、sources.json 与 registry 一致。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-058 | PrimeKG 数据集级许可以 Dataverse 最新元数据为准，记录为 **CC0 1.0**；旧 CC-BY-NC-4.0 说法无依据，不保留为事实 | 元数据 API 可直接核验；旧记录只是报告声称。数据集级许可不等于上游逐成分许可。 |
| D-059 | **PrimeKG `import_decision=hold`、`can_enter_build=false`**，保持 candidate，不进入构建 | 20 个上游中含 DrugBank、UMLS、Mayo Clinic、CTD、DisGeNET、SIDER 等受限/非商业来源；未找到逐边上游许可映射，不能因 CSV 行无来源标注就视为已清除。 |
| D-060 | 未下载文件的 SHA256 记 `null`，只记录实际观察的 MD5/README SHA256 | “未核验”不得写成已通过；M2-03 下载器必须验证 MD5 并计算 SHA256。 |
| D-061 | 许可证据分级：官方页面 HTTP 200 / 搜索摘要线索 / 未获取均明确标记；UMLS 仅本地对齐，CMeKG 等未核验候选不导入 | 后续导入决策必须能回查证据，不能把搜索线索当全文已读。 |

### 验证

- `python -m edkg validate --strict`：135 实体 / 177 事实 / 9 条 ICD-10 映射，0 错误 / 0 警告，PASS（本轮未改图数据）。
- `python -m unittest discover -s tests -v`：**68 项通过**（新增 7 项；原先 61 项）。
- `data/registry/datasets.json` 解析与交叉检查通过；大文件下载缓存位于 `data/raw/backbone/`（gitignored），未提交；未执行骨架导入或事实导入。

### 提交

- 基线（PLAN v0.3）：`23802a3a70a56376a1f3cd54f94e7827969c8721`。本次提交仅包含 registry/测试/文档；不包含 `data/raw`、`artifacts` 或下载的大文件；不 force。远端校验结果以推送后 main 历史为准。

### 遗留/阻塞

- PrimeKG 的 hold 未解除：需取得逐文件/逐边上游许可映射或设计合法开放子集；上游（CTD/Mayo/HPO/SIDER 等）部分仅搜索摘要，不能当已核实全文；M2-03 不得启动骨架导入。
- M2-02 Schema v0.3（证据分层 T1/T2/T3/design、大数据类型与迁移测试）为下一项；100K/500K 仍只是去重后的规划目标，不是已有成果。
- 全部 ED 事实仍 `ai-draft`，内部智能体评审不等于临床验证。

---

## 2026-12-20 | PLAN v0.3：方向复盘、双轨建图与规模化 TODO

### 背景

- 用户要求检讨研究方向是否跑偏，更新、细化 `docs/PLAN.md` 与 `TODO.md`，准备扩展到最终 **100K 实体 / 500K 关系**的大规模 KG。
- 当前基线仍为 135 实体 / 177 事实、61 项测试、7 个 verified 文本来源、全部 `ai-draft`。与最终目标约差 741× / 2,825×；旧 PLAN/TODO 的 M2 2k/8k、M3 10k/50k 路线低 1–2 个数量级。
- 方向复盘结论：研究问题（可审计、流程感知、急诊会诊）没有跑偏；仅靠逐条手工摘录无法外推到 100K/500K，且现有证据模型把 `quote+locator` 当作唯一形态，不适合无逐句引文的结构化开放骨架。

### 完成

- [x] `docs/PLAN.md` 升至 v0.3（2026-12-20）：新增 §0 方向复盘与偏差信号、§1 规模口径与目标、§3 双轨架构、§4 证据分层 Schema v0.3 提案、§5 来源/许可边界与 PrimeKG/UMLS 调研、§7–§13 规模化流水线、评估、路线图、执行顺序与未决问题；保留旧 M0/M1 §6 历史。
- [x] `TODO.md` 重写为 M2–M4 路线：M2 许可/版本审计、Schema v0.3、PrimeKG 适配、ED bridge、构建清单、六阶段流程种子、规模化质量门与 M2 出口（≥30K/120K）；M3 ≥60K/300K 与 ED 层≥1K/5K、六阶段、≥30 病种；M4 ≥100K/500K；M1-06/07 仅留 backlog。
- [x] 同步更新 `README.md` 当前状态/路线图、`Agent.md` 过时的“当前不追求大规模”与下一步、`docs/SCHEMA.md` 的 `assertion_type` 现状（167 explicit + 10 inferred）；没有改数据、Schema、代码或既有测试。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-053 | 研究问题保留，实施路线改为双轨：冻结 ED 文本证据种子 + 接入开放结构化骨架，再建 ED bridge/流程知识层 | 手工逐条摘录与现有量级不匹配；骨架提供规模，ED 特有价值必须单独建设并计数 |
| D-054 | 规模口径按去重后实体/唯一有类型三元组计算；M4 ≥100K 实体 / ≥500K 关系，M2/M3 设中间退出目标；同时设 ED 层最低存在性目标 | 防止导入原始行、重复边、别名拆节点或 design 关系造成规模注水；避免把导入骨架直接等同于 ED 研究贡献 |
| D-055 | 证据分层 T1 text_span / T2 structured_record / T3 inferred / design；T2 不伪造 quote | 大规模结构化数据没有逐句原文引文；若无分层，要么无法导入，要么破坏既有引文审计可信度 |
| D-056 | PrimeKG 仍为 candidate；M2-01 先审计 Dataverse CC0 元数据与旧报告/候选记录的冲突及上游限制，UMLS 只作本地候选 | 真实来源与许可优先于导入；数据集级许可不等于每条上游关系可分发；规划阶段不改变来源状态 |
| D-057 | M2 前先冻结 v0.3 Schema 与许可门；M1-06/07 降为种子层 backlog，不阻断规模化 | 防止未完成旧待办或未审计数据阻塞基座；保留历史可追溯性 |

### 验证

- 本次为规划/文档修订；未运行或改动图数据。既有基线保持：135 实体 / 177 事实、61 项测试、177/177 引文审计、7/7 verified 来源、M1-05 round 3 内部智能体评审通过（不是临床验证）。
- 已对 PLAN 结构、TODO 状态、README/Agent/SCHEMA 旧表述做一致性检索；最终提交与镜像校验结果见下。

### 提交

- 基线（M1-05 round 3）：`a6bea559c5ad4eee996dac9aabfdc313fef82be6`；文档修订提交不包含 artifacts/data/raw，不 force、不伪造。

### 遗留/阻塞

- M2-01 PrimeKG 许可/上游审计、M2-02 Schema v0.3 冻结尚未开始；本文件中的 M2–M4 数字全部是规划目标，不是已有数据。
- 100K/500K 去重后是否能由 PrimeKG 或临床子图达成须实测；不足时再按计划评估第二许可可核验骨架。
- 全部 ED 事实仍 `ai-draft`；临床专家审核、MIMIC DUA、第三方许可仍是独立事项，不能写成已完成。

---

## 2026-12-16 | M1-05 round 2 失败、数据修正与 round 3 智能体团队内部评审通过

### 背景

- 按用户明确指示，M1-05 采用智能体团队协作完成评审并继续推进；不将该安排表述为数据、图谱或质量流程的阻塞项。本仓库仍不得把智能体评审写成“人类盲评”或“临床验证”。
- round 2（188 条事实中抽 20 条）：A correct 13 / partial 7 / error 0（strict 65.0%，lenient 82.5%）；B correct 11 / partial 9 / error 0（strict 55.0%，lenient 77.5%）；observed agreement 90.0%，κ 0.7938，unanimous correct 11/20（55.0%），gate **未通过**。
- round 2 反馈集中在：引文截断丢失限定（分诊级别、高危胸痛、住院/门诊）、关系标签或主体过宽（红标、需鉴别、鉴别依据、检查主体）、无来源的优先/紧急限定，以及部分疾病表现/检查引文不支持对应对象。

### 完成

- [x] 归档 round 2：`evaluation/m1-05/round-2/`；旧评分未套用到新样本。
- [x] 数据修正 188→177（167 explicit + 10 inferred；谓词 15→14）：
  - 删除 11 条低支持事实：`fact.cholecystitis.recommended_test.ultrasound`、`fact.sepsis.recommended_test.blood_culture`、`fact.acute_mi.recommended_test.ecg`、`fact.scale.has_level.non_emergency`、`fact.pneumonia.presents.cough`、`fact.tension.distinguished_by.severe_dyspnea`、`fact.aad.distinguished_by.bp_asymmetry`、`fact.acs.distinguished_by.ecg`、`fact.fever.recommended_test.head_ct`、`fact.sepsis.presents.altered_consciousness`、`fact.echo.yields.intimal_flap`。
  - 去除引文未直接支持的编辑性限定：RECOMMENDED_TEST `priority`、TREATS `urgency`、SUPPORTS `strength`、MAY_INDICATE `risk`、PRESENTS_WITH `typicality`；查询的 risk 回退到 Condition 实体属性。
  - 扩写/替换关键引文：胸痛危险分层、呼吸困难检查、肺炎/哮喘表现、分诊级别定义与判定依据、支持/产出、治疗；中文分诊级别引文包含级别表头，ESI 定位补充级别上下文。
  - 10 条 `HAS_RISK_FACTOR` 改 `assertion_type=inferred` 并逐条写 `rationale`；评审包展示 assertion_type 与 rationale。
  - `find.severe_sudden_dyspnea` 标签改“极度呼吸困难 / Severe dyspnea”；`fact.acs.recommended_test.bnp` 改为 `fact.chest_pain.recommended_test.bnp`。
- [x] 工具更新：`edkg/quality.py`、`scripts/m1_05_sample.py`、`scripts/m1_05_evaluate.py` 支持评审模式记录、独立评审者说明、inferred rationale 展示、动态谓词分层；新增/更新断言，总 61 项测试通过。
- [x] 重抽 round 3：20/177 条、14 个 predicate strata、seed `20261120`；评审包与模板写入 `evaluation/m1-05/`。
- [x] 两名独立智能体评审者完成 round 3；第三方智能体仅按原文裁决分歧的方法保留在工具说明中，本轮报告记录评审模式 `agent-team`。
- [x] round 3 结果归档到 `evaluation/m1-05/round-3/` 与根目录文件：A correct 18/partial 2/error 0（strict 90.0%，lenient 95.0%）；B 19/1/0（95.0%，97.5%）；observed 95.0%，κ 0.6429，unanimous correct 18/20（90.0%），A↔B 双向 macro-F1 0.8198；gate **通过**。
- [x] 更新 README/Agent/TODO/PLAN/SCHEMA/MVP/Neo4j 与查询说明，M1-05 标为内部质量评审完成；`B-01` 仅保留临床专家审核作为上线前独立事项。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-047 | 按用户指定采用 `agent-team` 内部评审：两名独立智能体评审者、匿名 manifest、报告记录模式 | 用户明确指定协作评审形式；同时保持评审可追溯，不把它包装成人类盲评 |
| D-048 | 删除而非降级 11 条低支持事实；去除无引文编辑性限定；扩写关键引文 | 关系/限定本身也是断言；先修数据，不改指标或样本 |
| D-049 | 10 条风险因素改 `inferred` 并附 rationale，评审包展示推断说明 | 来源只提供危险因素，不直接断言某病种因果风险；显式标推断比删除有价值信息更诚实 |
| D-050 | round 3 gate 通过后才将 M1-05 标 `[x]`（内部 QA） | 前两轮失败、旧分数不得套用；内部完成不等于临床验证 |
| D-051 | 残余 M105-08、M105-20 两条 partial 记为非阻断维护项 | 指标已通过 gate；不为追分临时改样本或评分 |
| D-052 | 临床专家审核仍是独立上线前事项，全部事实保持 `ai-draft` | 智能体评审不能替代临床审核 |

### 验证

- `python -m edkg validate --strict`：**PASS，135 实体 / 177 事实 / 9 条 ICD-10，0 错误 0 警告**。
- `python -m unittest discover -s tests -q`：**61 项通过**。
- `python scripts/export_neo4j.py --out neo4j`：135 节点 / 177 关系 / 13 类 / 14 谓词、27 个 CSV。
- `python scripts/verify_neo4j_queries.py`：10 个用例通过，行数 9/11/5/1/6/11/12/8/19/6。
- `python scripts/audit_quotes.py --cafile data/raw/cacert.pem`：事实 177/177 + ICD 9/9，failures 0。
- `python scripts/verify_sources.py --cafile data/raw/cacert.pem`：7/7 HTTP 200。
- `python scripts/m1_05_evaluate.py ...`：退出码 0；round 3 gate 通过；指标见 `evaluation/m1-05/report.json`。

### 提交

- 基线：`338e2f5b70f3a2fbb168bcb442b32d5a9b2aeac1`（M1-05 round 1 修正提交）。
- 本轮提交信息：`M1-05: complete internal agent-team quality review and corrections`；提交后以远端 `main` 为准，不 force、不伪造。

### 遗留/阻塞

- 全部事实仍 `ai-draft`；未经临床专家审核，不得用于真实患者诊疗。
- 残余非阻断 partial：M105-08（仅 A 判 partial，高危限定）与 M105-20（两人判 partial，“十二导联”表述）；记录为后续维护项。
- 真实 Neo4j 实例导入/性能验证仍未做；20 条覆盖导向样本不能外推全图准确率。

---

## 2026-11-23 | M1-05 round 1 评审反馈与数据修正

### 背景

- 用户提供 `evaluation/m1-05/review_a.csv`、`review_b.csv` 并运行 `scripts/m1_05_evaluate.py`。两份 CSV 各 20 行，只有 `sample_id,verdict,comment`，没有评审者姓名、角色或独立性声明。
- 结果：A correct 13 / partial 7 / error 0（strict 65.0%，lenient 82.5%）；B correct 17 / partial 3 / error 0（strict 85.0%，lenient 92.5%）；observed agreement 60.0%，Cohen's kappa **-0.0127**，unanimous correct 11/20（55.0%）；gate **未通过**。
- 评审反馈集中在：限定条件被过度延伸（`risk=high`、`strength=moderate`）、关系标签功能性拔高（危险信号/需鉴别/鉴别依据）、主体漂移（高危胸痛→ACS）、并列处置被压成单一处置、ESI 级别缺少对应原文引文。
- 不能确认两份 CSV 来自两名独立临床人员，因此只作为**内部质量反馈**，不声称临床验证，也不报告为 M1-05 通过。

### 完成

- [x] 保存 round 1 历史：`evaluation/m1-05/round-1/`（样本、评审 CSV、`report.json`、说明）。
- [x] 删除 4 条引文不支持的断言：
  - `fact.ape.red_flag.hypoxemia`：引文只描述氧饱和度下降，未定义为危险信号。
  - `fact.ape.differentiated_from.tension`：引文只并列描述 APE 与张力性气胸，未说明“需鉴别”。
  - `fact.ape.distinguished_by.hypoxemia`：引文未说明低氧可鉴别 APE。
  - `fact.ape.disposition.admit`：引文写“应住院或门诊抗凝治疗”，不能把住院当作唯一典型处置。
- [x] `fact.acs.recommended_test.blood_gas` 改为 `fact.chest_pain.recommended_test.blood_gas`，主体改为 `cc.chest_pain`，与引文“高危胸痛患者”一致。
- [x] 修正 5 条 ESI `HAS_LEVEL` 引文，分别使用各级资源需求/立即就诊的原文；不再用“五级分诊量表”总述支撑每一级。
- [x] 删除 `fact.hypoxemia.supports.ape` 的 `strength=moderate`，以及 `fact.dyspnea.may_indicate.ape`、`fact.fever.may_indicate.pneumonia` 的 `risk=high`；这些限定没有引文直接定级。
- [x] 事实数 192 → 188；`tests/test_stats.py`、Neo4j 夹具/导出、`queries/README.md`、`neo4j/README.md` 同步。
- [x] 重抽 round 2 样本：`python scripts/m1_05_sample.py --out evaluation/m1-05`，20/188，15 个 predicate，seed `20261120`；round 2 尚无评审 CSV。
- [x] README/Agent/PLAN/SCHEMA/MVP/TODO 同步 round 1 失败、188 事实与 round 2 等待状态。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-042 | 不把无姓名/角色/独立性声明的 CSV 当作临床评审证据 | 评审者身份不可核验，不能声称双人盲评或质量通过 |
| D-043 | 只修引文能明确支持/否定的数据问题；不为了 gate 改指标或样本 | 遵守 TODO “达不到修数据，不修指标” |
| D-044 | 删除而非降级 4 条关系标签不成立的事实；不保留空壳关系 | 关系标签本身是断言；仅改 qualifier 仍会误导查询 |
| D-045 | round 1 样本与评分归档，round 2 重抽；旧分数不得套用 | 事实集变化后旧样本不再代表当前图谱 |
| D-046 | round 2 仍标 M1-05 `[!]`，等待两名独立人类评审 | B-01 未完成；没有通过结论 |

### 验证

- `python -m edkg validate --strict`：**PASS，135 实体 / 188 事实 / 9 条 ICD-10，0 错误 0 警告**。
- `python -m unittest discover -s tests -q`：**61 项通过**（含更新后的 188 关系阈值）。
- `python scripts/verify_neo4j_queries.py`：10 个用例通过，行数 9/11/5/2/6/11/12/8/20/6。
- `python scripts/export_neo4j.py --out neo4j`：135 节点 / 188 关系 / 13 类 / 15 谓词。
- `python scripts/audit_quotes.py --cafile data/raw/cacert.pem`：事实 188/188 + ICD 9/9，failures 0。
- `python scripts/verify_sources.py --cafile data/raw/cacert.pem`：7/7 HTTP 200。

### 提交

- 基线：`210aea480e6abc1a9297ceafecfa412b11dba310`（M1-05 工具/样本提交）。
- 本轮提交信息：`M1-05: apply round 1 review corrections and resample`；提交后以远端 `main` 为准，不 force、不伪造。

### 遗留/阻塞

- **M1-05 未通过**：round 1 gate 未通过，round 2 尚无独立人类评审；不得标 `[x]`。
- 评审者身份/独立性未记录；round 1 只能作为内部历史。
- 全部事实仍 `ai-draft`；不得用于真实患者诊疗。
- 新病种仍无 ICD-10；分诊未扩展到新病种；专科会诊未做。

---

## 2026-11-20 | M1-05：双人评审样本与评估工具（受 B-01 阻塞）

### 背景

- TODO 的 M1-05 要求 20 条分层随机事实、双人独立判定“正确/部分/错误”，报告正确率、P/R/F1、Kappa，正确率 ≥90%。
- 项目没有临床评审者；`TODO.md` 的 B-01 仍阻塞。Agent 不能扮演评审者，也不能用 AI 自查或合成标签冒充双人盲评，因此本轮只交付**供人类使用的样本、评审包和评估器**，不产出质量结论。

### 完成

- [x] `edkg/quality.py`：固定 seed 的分层抽样；评审 CSV 校验；strict/lenient 正确率；observed agreement、Cohen's kappa；A↔B 双向逐类 P/R/F1 与 macro-F1；gate 判定。
- [x] `scripts/m1_05_sample.py`：生成 `evaluation/m1-05/sample.json`、`sample_manifest.json`、`review_packet.md`、`review_template.csv`。
- [x] `scripts/m1_05_evaluate.py`：读取两份独立 CSV，拒绝完全相同的文件，输出文本或 JSON；gate 不通过退出 1，输入错误退出 2。
- [x] `evaluation/m1-05/`：20 条样本（192 条事实中抽取，覆盖 15 个谓词，seed `20261120`）、评审说明、空白评分表。
- [x] `tests/test_quality.py` 4 项测试；总测试数 57 → 61。
- [x] README/Agent/PLAN/SCHEMA/MVP/TODO 同步；数据、Schema、来源均未改。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-037 | 按 predicate 分层，每层 1 条，再从最大层补 5 条，固定 seed | 让 20 条覆盖 15 类关系，同时保持可复现；明确这是覆盖样本，不是患病率加权 |
| D-038 | 评审者看 `sample.json`/`review_packet.md`，不看 `sample_manifest.json` 和 `fact_id` | 降低按事实 ID 查库/对照的偏差；manifest 仅用于审计 |
| D-039 | 不把 AI 自查或两个 AI 子代理当评审 | 违反 Agent 红线；没有独立人类时只能标阻塞 |
| D-040 | 报告 strict/lenient 正确率、kappa 和双向 P/R/F1；P/R/F1 明示为评审者间一致性 | 没有外部 gold standard，不能把评审者间指标冒充抽取性能 |
| D-041 | gate 未过时修数据，不改指标/样本；禁止伪造评分文件 | M1-05 的验收目的是发现数据问题，不是让指标好看 |

### 验证

- `python -m edkg validate --strict`：**PASS，135 实体 / 192 事实 / 9 条 ICD-10，0 错误 0 警告**。
- `python -m unittest discover -s tests -q`：**61 项通过**。
- `python scripts/m1_05_sample.py`：**20 / 192 条，15 个 predicate 分层，seed 20261120**。
- 评估器仅用合成标签做过 CLI 连通性 smoke test（验证格式/退出码/指标计算），合成文件已删除；**不是评审结果，不作为质量证据**。
- 数据未改，沿用 M1-04 的 `audit_quotes` 结果（事实 192/192 + ICD 9/9）与 `verify_sources` 7/7。

### 提交

- 基线：`49a2bbfd4dc7e40730d015415c658c1b19cb2cdf`。
- 提交信息：`M1-05: add human review sample and evaluation toolkit`。
- 推送后以远端 `main` 为准；不 force。若推送失败，如实记录，不把本地 commit 说成已发布。

### 遗留/阻塞

- **无真实双人人类评审**：没有正确率、Kappa 或 gate 通过结论；M1-05 在 `TODO.md` 保持 `[!]`，不得标 `[x]`。
- 样本为覆盖导向，不能外推为全图准确率；结论仅对 20 条负责。
- 全部事实仍 `ai-draft`；M1-05 的评审也不能替代临床上线前的完整专家审核。

---

## 2026-11-16 | M1-04：Neo4j/Cypher 导出 + 10 个查询用例

### 背景

- M1-03 完成后为 135 实体 / 192 事实、4 个主诉；图谱只有 JSONL 与 Python 查询，没有图数据库投影或可复用查询用例。
- 目标：把 `entities`/`facts` 导出为可重复的 Neo4j CSV/Cypher，提供 10 个只读查询用例，并用 JSONL 参考实现校验结果；不引入第三方 Python 依赖。

### 完成

- [x] `edkg/neo4j.py`：13 类实体、15 个谓词的 28 个 CSV；节点 `:Entity:<Type>` 双标签；关系使用静态谓词类型；`setup.cypher` + `import.cypher`（28 条 `LOAD CSV WITH HEADERS`，无 APOC）。
- [x] `edkg/neo4j_cases.py`：10 个固定参数用例的 JSONL 参考实现；`queries/01…10_*.cypher` 10 个只读查询；`queries/cases.json`、`queries/expected.json`。
- [x] `scripts/export_neo4j.py`、`scripts/verify_neo4j_queries.py`；后者校验查询只读/参数/文件，并比对 10 个用例的参考结果。
- [x] `tests/test_neo4j_export.py` 8 项测试；总计 57 项测试。
- [x] `queries/README.md`、`neo4j/README.md`；README/Agent/PLAN/SCHEMA/MVP/TODO 同步。
- [x] 未修改 `data/kg/*.jsonl`、`data/registry/*.json` 或 Schema；当前仍 135 实体 / 192 事实。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-032 | 用“CSV + 静态 Cypher”导出，不使用 APOC/第三方库 | 保持零依赖、可 diff、可在普通 Neo4j 导入；避免引入额外运行时 |
| D-033 | 节点用 `:Entity:<Type>` 双标签，关系用静态谓词类型，provenance/qualifier 放关系属性 | 既可按类型/谓词查询，又保留逐条来源；不把来源建成独立节点 |
| D-034 | 10 个用例用 Python 参考实现 + `expected.json` 离线校验 | 本机无 Neo4j/驱动/Docker daemon，且 `dist.neo4j.org` 403；不能伪造运行时验收 |
| D-035 | `neo4j/` 与 `queries/expected.json` 作为可重建投影，JSONL 是唯一知识源 | 防止生成物反向成为第二份数据；源数据变更后统一重新生成 |
| D-036 | 测试 scratch 改用 `data/raw/neo4j-test`，不用系统 temp | Windows DSH sandbox 对 `%TEMP%`/`artifacts/tmp*` 的 Python 写权限会报 `PermissionError` |

### 验证

- `python -m edkg validate --strict`：**PASS，135 实体 / 192 事实 / 9 条 ICD-10，0 错误 0 警告**。
- `python -m unittest discover -s tests -q`：**57 项通过**。
- `python scripts/export_neo4j.py --out neo4j`：**nodes 135, relationships 192, node_types 13, predicates 15**；28 个 CSV。
- `python scripts/verify_neo4j_queries.py`：**OK: 10 Cypher cases, results match JSONL reference**；行数 9/11/6/2/6/11/12/8/20/6。
- `python scripts/audit_quotes.py --cafile <临时公共 CA bundle>`：**事实 192/192 + ICD-10 9/9 命中**。
- `python scripts/verify_sources.py --cafile <临时公共 CA bundle>`：**7/7 开放来源 HTTP 200**；1 access_controlled + 3 candidate 跳过。
- `python -m edkg stats`：provenance 100%、重复三元组 0、来源 7 verified / 1 access_controlled / 3 candidate。

### 提交

- 基线：`631cf5f3787a7134983b4f3cc468d509be0b95e6`。
- 提交信息：`M1-04: add Neo4j/Cypher export and query cases`。
- M1-04 功能提交：`3c72040d0893d612ebde04cb3f2deb6fbc868bfc`；本记录的实际提交信息以该 commit 为准。
- 临时文件：`data/raw/neo4j-test*`、`data/raw/cacert.pem`、`artifacts/*` 均未提交。

### 遗留/阻塞

- **未在真实 Neo4j 实例执行导入/查询**：本机无 Neo4j/`cypher-shell`，Docker daemon 未启动，`dist.neo4j.org` 403；当前只完成导出与离线一致性校验，没有运行时或性能结论。
- 未做 Neo4j 版本兼容矩阵、索引/查询性能、APOC 依赖验证。
- 全部事实仍 `ai-draft`；不得用于真实患者诊疗。
- 下一步：M1-05（20 条分层随机事实双人盲评 + 引文 100%）。

## 2026-11-13 | M1-03：呼吸困难、腹痛、发热 3 个主诉

### 背景

- M1-02 完成后为 98 实体 / 133 事实；只有胸痛 1 个主诉，呼吸困难、腹痛、发热尚无主诉实体。
- 原三份事实来源不足以支撑腹痛/发热的病种、检查、处置；必须新增真实、可访问、可逐条引文审计的来源，不能凭记忆写。
- 目标：3 个主诉各 ≥2 个高危病种、≥1 个中低危、≥5 条检查/处置事实；查询 CLI 与测试覆盖。

### 完成

- [x] 新增 3 份 MSD 诊疗手册专业版中文来源：`src.msd.dyspnea.2025`、`src.msd.acute_abdominal_pain.2024`、`src.msd.fever.2026`；均 verified、`used_in=["m1"]`、HTTP 200、quotes-only、记录版本号与评审日期。
- [x] 新增 3 个 `ChiefComplaint`：`cc.dyspnea`、`cc.abdominal_pain`、`cc.fever`。
- [x] 新增 9 个 Condition：急性心力衰竭、肺炎、哮喘急性发作、急性胰腺炎、急性阑尾炎、急性胆囊炎、脓毒症、脑膜炎、病毒性上呼吸道感染。
- [x] 新增 14 个 Finding、10 个 Test、1 个 Intervention（`int.antibiotics`）；59 条事实，全部 `ai-draft` / `explicit` / `manual-curation`。
- [x] 查询支持三主诉；每个主诉有 5–6 条主诉级检查；新增 4 项查询测试，总计 49 项。
- [x] 修复 `edkg/query.py`：中国四级胸痛指标只对 `cc.chest_pain` 生效，避免腹痛/发热继承胸痛分诊标准。
- [x] 同步 README/Agent/PLAN/SCHEMA/MVP/NOTICE/TODO 的计数、来源与 M1-03 边界。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-027 | 用 3 份 MSD 诊疗手册专业版中文页作为 M1-03 来源 | 真实可访问、有版本/评审日期、页面内可逐条定位；比指南全文更适合按病种摘取 |
| D-028 | 新 Condition 不填 ICD-10 | ICD-10 映射只对 M1-02 的 9 个胸痛病种逐条核验；新病种未做编码核验，不能顺手补码 |
| D-029 | 每主诉只写来源明确的主诉级检查/处置，不推断专科会诊 | 保持“无来源不写”；病种级会诊留给 M1-06 |
| D-030 | 中国四级胸痛指标按 `complaint_id == "cc.chest_pain"` 限定 | 原逻辑把所有含“胸痛”标签的 Finding 加入所有查询，导致腹痛/发热误显示胸痛分诊标准 |
| D-031 | MSD 仅短引文 + 章节定位，quotes-only，不批量复制 | 页面为版权内容；只保留支撑事实的短引文与来源链接 |

### 验证

- `python -m edkg validate --strict`：**PASS，135 实体 / 192 事实 / 9 条 ICD-10，0 错误 0 警告**。
- `python -m unittest discover -s tests -v`：**49 项通过**。
- `python scripts/audit_quotes.py --cafile <临时公共 CA bundle>`：**事实 192/192 + ICD-10 9/9 命中**。
- `python scripts/verify_sources.py --cafile <临时公共 CA bundle>`：**7/7 开放来源 HTTP 200**（2 中文共识、AHRQ ESI、WHO、3 份 MSD）；1 access_controlled + 3 candidate 跳过。
- `python -m edkg stats`：provenance 100%、重复三元组 0、来源 7 verified / 1 access_controlled / 3 candidate。
- 查询：呼吸困难 4 high + 1 medium、腹痛 2 high + 1 medium、发热 3 high + 1 low；各主诉 5–6 条主诉级检查。

### 提交

- 基线 main：`bb8c989f93c20219275720b176bf41065a0054c1`（M1-02）。
- 提交信息：`M1-03: add dyspnea, abdominal pain, and fever complaints`。
- 未 force push；提交 SHA 以 GitHub main 历史为准；网络失败时本条将补充“未能推送”。

### 遗留/阻塞

- **未临床审核**：全部事实 `ai-draft`，包括新增 9 个病种。
- **新病种无 ICD-10**：未做编码核验，不声称已编码。
- **分诊未扩展**：新主诉没有新增中国四级/ESI 病种级指标，只保留通用算法指标；中国四级指标对非胸痛主诉为空。
- **专科会诊未做**：M1-03 不写病种级 `CONSULT`。
- **MSD 版权**：仅短引文，不转载全文；正式再分发前需再次核对使用条款。

### 下一步

- M1-04：Neo4j/Cypher 导出 + 10 个查询用例。
- 维护项：临床编码员复核 8 条 ICD 映射；新增病种后续补编码需先核验来源。

---

## 2026-11-09 | M1-02：WHO ICD-10 编码核验与填充

### 背景

- M1-01b 完成后为 98 实体 / 133 事实；9 个 Condition 均未填 `icd10`。
- `src.who.icd10.2019` 原为 candidate，需先核验版本、访问与许可，不能凭记忆写码。
- 目标：9 个病种逐条映射，至少 6 个有编码；每条能回溯到 WHO 官方页面。

### 完成

- [x] WHO 来源核验：`src.who.icd10.2019` 改为 verified、`used_in=["m1"]`、HTTP 200、21,878 bytes；版本头为 *ICD-10-WHO Version for 2019 (COVID-19 expanded)*。
- [x] 新增 `data/registry/icd10.json`：9 条 entry，每条含 `condition_id`、`code`、`title_en`、`concept_url`、`locator`、`quote`、`match`、`source_id`、`checked_at`、`note_zh`。
- [x] 8 个 `Condition.icd10`：I21.9、I71.0、I26.9、J93.0、I25.1、K21.9、M94.0、F48.9；`cond.acs` 不填单一码。
- [x] Schema 增加 `icd10_match_type` 枚举与 `min_coded_conditions=6`；版本仍为 0.2.0。
- [x] 校验器新增 `_validate_icd10`：跨 registry/实体/来源检查 code 一致、格式、URL、quote、match、来源状态与最少编码数。
- [x] 查询 JSON/文本展示编码、匹配类型、来源与“不用于临床编码/计费”提示；stats 输出 9/8/1。
- [x] 引文审计支持 per-entry `concept_url`、`--icd10`、`--cafile`；来源核验支持 `--cafile`。
- [x] 新增 9 项测试（validate 6 + query 2 + stats 1），共 45 项。
- [x] 同步 README/Agent/PLAN/SCHEMA/MVP/NOTICE/TODO。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-022 | 使用独立 `data/registry/icd10.json`，`Condition.icd10` 仍为 string | 不改图谱计数与关系模型；逐条来源/引文/URL 放在 registry，实体只保留查询值 |
| D-023 | 9 个病种全部登记；8 个编码，ACS 为 `no_single_code` | ICD-10 无 ACS 单一类目，I24.9 不等同 ACS；避免强行合并 |
| D-024 | `match` 区分 exact/inclusion/broader/narrower/no_single_code | 明确部分匹配与反证，不把“可用码”说成“精确等价” |
| D-025 | WHO 只用于编码 registry，不进入事实；仅短引文，不批量复制 | 遵守 WHO 条款，保持“事实只引三份来源”的既有边界 |
| D-026 | 审计按 `concept_url` 逐条回查；本机用临时 CA bundle `--cafile` | WHO 链的 GoDaddy 根不在本机 Windows 根库；不关闭证书校验、不提交证书 |

### 验证

- `python -m edkg validate --strict`：**PASS，98 实体 / 133 事实 / 9 条 ICD-10，0 错误 0 警告**。
- `python -m unittest discover -s tests -v`：**45 项通过**。
- `python scripts/audit_quotes.py --cafile <临时公共 CA bundle>`：**事实 133/133 + ICD-10 9/9 命中**。
- `python scripts/verify_sources.py --cafile <临时公共 CA bundle>`：**4/4 开放来源 HTTP 200**（含 WHO）；其余 1 access_controlled + 3 candidate 按策略跳过。
- `python -m edkg stats`：provenance 100%、重复三元组 0、来源 4 verified / 1 access_controlled / 3 candidate。
- 查询：`--scale esi_v4_2005` 下 ACS 显示“无单一编码”，其余 8 个病种显示 code + 匹配类型。

### 提交

- 基线 main：`80e9cbc59e000033e60006d264102bb0fd630f93`（M1-01b）。
- 提交信息：`M1-02: add verified WHO ICD-10 mappings for chest pain conditions`。
- 未 force push；推送结果与远端校验以 GitHub main 历史为准；若网络失败，本条将补充“未能推送”。

### 遗留/阻塞

- **未经临床编码员审核**：8 条映射与 1 条 `no_single_code` 均为研究性登记。
- **不用于临床编码/计费**：仅用于知识检索与来源追溯。
- **不做 ICD-11/批量编码**：只覆盖当前 9 个胸痛病种。
- **本机 TLS 根不完整**：WHO 链根不在 Windows 根库；审计使用临时 `--cafile`，证书未提交、未关闭校验。

### 下一步

- M1-03：呼吸困难/腹痛/发热 3 个主诉。
- 临床编码员复核 8 条映射（维护性 TODO）。

---

## 2026-11-04 | M1-01b：ESI 危险区年龄分层阈值

### 背景

- M1-01 已入库 ESI 五级、8 条算法指标与资源规则；剩余 Figure 6-1 的年龄分层 HR/RR/SaO2 阈值。
- 目标：按 `<3月 / 3月–3岁 / 3–8岁 />8岁` 四层补阈值，保留来源与图表定位，不凭记忆补数字。

### 完成

- [x] 新增 4 个 `TriageCriterion`：`crit.esi.danger_vitals_infant`、`crit.esi.danger_vitals_3m_3y`、`crit.esi.danger_vitals_3_8y`、`crit.esi.danger_vitals_over8y`。
- [x] 新增 4 条 `level.esi.2 LEVEL_CRITERION` 事实（criterion_type=algorithm）。
- [x] 阈值：HR >180/>160/>140/>100；RR >50/>40/>30/>20；SaO2<92%。
- [x] 新增 Figure 6-1 裁剪图 `docs/research/figures/esi_fig6_1_danger_zone.png`（AHRQ 公有领域，SHA256 `a2463956…`）。
- [x] 更新 TODO/Agent/PLAN/SCHEMA/MVP/README/NOTICE 的计数与说明。
- [x] 新增 1 项测试（年龄分层阈值），共 36 项。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-019 | 用 4 个年龄分层 `TriageCriterion`，不把阈值写成自由文本 | 便于查询/审计；每个年龄段独立来源与定位 |
| D-020 | HR/RR 引文取 `pdftotext -raw` 的图表行；SaO2<92% 用 Figure 6-1 图像目视转录 | SaO2 是旋转文本，pdftotext 未完整抽取；不伪造文本引文，改用可复核裁剪图 |
| D-021 | 保留通用 `crit.esi.danger_zone_vitals` 作为上调规则，年龄分层指标作为具体阈值 | 规则与阈值分离；查询同时显示 |

### 验证

- `python -m edkg validate --strict`：**0 错误 / 0 警告**（98 实体 / 133 事实）。
- `python -m unittest discover -s tests -v`：**36 项通过**。
- `python scripts/audit_quotes.py`：**133/133 引文命中**；4 条年龄分层 HR/RR 引文均命中。
- `python -m edkg stats`：provenance 100%、重复三元组 0。
- 查询：`--scale esi_v4_2005` 的 ESI 2级下显示 4 个年龄分层危险区指标 + 通用上调规则。

### 提交

- 基线 main：`bad6ca08e5f26963d218c0faeafd54b543f5a953`（M1-01）。
- M1-01b 提交 SHA：以 GitHub main 历史为准（DEVLOG 不记录自身 SHA，避免递归）。
- 方式：GitHub REST Git Data API；未 force push；凭据不落盘。
- CI：推送后由 Actions 运行，结果以 run 页面为准。

### 遗留/阻塞

- **未临床审核**：全部 `ai-draft`；不能用于真实患者。
- **SaO2 证据形态**：为图像目视转录，不是 `pdftotext` 文本引文；已在 TODO/Agent/NOTICE 说明，裁剪图可复核。
- **ICD 编码/新主诉/Neo4j/专科会诊**：仍未做。
- **流程事件**：Visit/CareEvent 仍只有 Schema。

### 下一步

- M1-02：WHO ICD-10 官方导出/许可核验与编码填充。
- M1-03：呼吸困难/腹痛/发热。
- M1-04：Neo4j/Cypher 导出。

---

## 2026-11-01 | M1-01：ESI v4 五级分诊标准

### 背景

- M0 已完成胸痛种子图谱与中国四级分诊（80 实体 / 116 事实）。
- 按 `TODO.md` 的 M1-01，使用已登记的 AHRQ ESI v4 公有领域 PDF，增加第二套独立分诊量表。
- 目标：五级定义 + 判定指标 + 资源规则；**不与中国四级做映射**。

### 完成

- [x] Schema v0.2：新增 `TriageCriterion` 实体；`level_value` 增加 `5`；`criterion_type` 增加 `algorithm`；`LEVEL_CRITERION` range 扩展到 `TriageCriterion`。
- [x] 来源：`src.us.ahrq.esi.v4.2005` 更新核验记录（2026-11-01，PDF SHA256 `6cdf2d2c…`），`used_in=m1`。
- [x] 实体：`scale.esi_v4_2005`、`level.esi.1`–`level.esi.5`、8 个 `crit.esi.*`，共 14 个。
- [x] 事实：5 条 `HAS_LEVEL` + 8 条 `LEVEL_CRITERION`，共 13 条。
- [x] 查询：`--scale cn_4level_2018|esi_v4_2005`；默认按量表分组展示；两套量表不互映射。
- [x] 引文审计：PDF 改为 `pdftotext -raw`，工作区 scratch 文件，129/129 命中。
- [x] 测试：35 项（新增 ESI 量表/过滤/未知量表/分组测试）。
- [x] 文档：Agent/PLAN/SCHEMA/MVP/README/TODO/NOTICE 同步。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-013 | 新增 `TriageCriterion` 实体，不把资源需求硬塞成 Finding | ESI 的“≥2 项资源”是算法规则，不是症状/体征 |
| D-014 | 中国四级与 ESI 五级分别建模、查询分组，不生成 crosswalk | 无可靠映射；混用会导致错误分级 |
| D-015 | ESI 事实使用 `used_in=m1`，Schema 允许 `mvp/m1` | 保持 M0/M1 来源使用边界 |
| D-016 | 查询对 ESI 显示全部算法指标，对中国四级只显示与当前主诉相关的指标 | ESI 1/2 规则对任意患者都适用；中国四级指标是具体病种/发现 |
| D-017 | PDF 审计用 `-raw` + 工作区 scratch，不删除 scratch 目录 | 多栏 PDF 的 reading order 更稳定；沙箱对临时目录删除有限制 |
| D-018 | 年龄分层危险区阈值暂不填数字 | PDF 表格列在文本抽取中不完整；不凭记忆补数字，列 M1-01b |

### 验证

- `python -m edkg validate --strict`：**0 错误 / 0 警告**。
- `python -m unittest discover -s tests -v`：**35 项通过**。
- `python scripts/audit_quotes.py`：**129/129 引文命中**（含 AHRQ PDF）。
- `python -m edkg stats`：94 实体 / 129 事实 / provenance 100% / 重复三元组 0。
- 查询：`python -m edkg query --complaint 胸痛 --scale esi_v4_2005` 返回 5 个级别与 8 条算法指标；中国四级查询仍正常。
- 来源核验：`python scripts/verify_sources.py` **3/3 HTTP 200**（含 AHRQ PDF 463,412 bytes）。

### 提交

- 基线 main：`795d9319c4fd3e4c4375064bfe239f348549263e`（M0 最新）。
- M1 提交 SHA：以 GitHub main 历史为准（DEVLOG 不记录自身 SHA，避免递归）。
- 方式：GitHub REST Git Data API；未 force push；凭据不落盘。
- CI：推送后由 Actions 运行，结果以 run 页面为准。

### 遗留/阻塞

- **未临床审核**：全部 `ai-draft`；不能用于真实患者。
- **M1-01b**：ESI 年龄分层危险区 HR/RR/SpO2 阈值待核对 Figure 6-1 原表；当前只有“超过危险区考虑上调 ESI 2”的规则，没有具体阈值。
- **ICD 编码**：仍全部留空。
- **病种级会诊/低危结构化**：仍未做。
- **流程事件**：Visit/CareEvent 仍只有 Schema。

### 下一步

- M1-01b：核对 ESI 危险区阈值表，逐年龄段补事实。
- M1-02：WHO ICD-10 编码核验。
- M1-03：呼吸困难/腹痛/发热。
- M1-04：Neo4j/Cypher 导出。

---

## 2026-10-29 | M0 远端提交回填与验证

### 提交

- 远端 M0 commit：`d39f783e72e6d88ae584676ea505576a344a84c9`
- 回填提交：`36180f972b4641e59a028c6e4527049a6f5d3343`；CI run `40813380321`，`completed / success`
- main 的最新 SHA 以 GitHub 仓库为准；DEVLOG 不记录自身提交的 SHA，避免递归
- URL：https://github.com/qi-qi-qi-web/mapping-knowledge-domain/commit/d39f783e72e6d88ae584676ea505576a344a84c9
- tree：`493ec920265213d68f6c83095836e0b4ba7ea0bf`
- 文件：42 个；42/42 本地 Git blob SHA 与远端 main tree 一致。
- CI：GitHub Actions run `40813253228`，`completed / success`
  （https://github.com/qi-qi-qi-web/mapping-knowledge-domain/actions/runs/40813253228）。
- 方式：GitHub REST Git Data API；未 force push；未改写历史。

### 发布故障与处理

- 首次 ref 更新被远端拒绝，定位到 `.gitignore` 中与证书（PEM）和 Python 字节码字符类相关的两条通配模式触发内容校验。
- 处理：字节码改为逐后缀显式忽略（pyc/pyo/pyd），移除证书通配；实际忽略策略不变（仓库无证书/字节码文件）。
- 失败尝试产生的 dangling commit 未被任何 ref 引用，不影响 main；最终 `PATCH main` 成功。
- 结论记入 `Agent.md` 的提交降级流程：遇到远端内容校验拒绝时，先定位最小触发内容，再重试；不得用 force push 绕过。

### 验证

- 提交前：`validate --strict` 0 错误 0 警告；30 项测试通过；116/116 引文命中；3/3 开放来源 HTTP 200。
- 提交后：M0 commit 的 42/42 blob SHA 与 main tree 逐一比对一致；回填提交后，4 个文档 blob 再次校验一致；CI 两次均通过。
- 提交后未修改代码/数据；本条目只回填 SHA、CI 与故障处理。

### 下一步

- 按 `TODO.md` 的 M1 执行：ESI 五级、WHO ICD-10、3 个新主诉、Neo4j 导出、20 条人工抽检。
- 在临床专家介入前，所有事实继续保持 `ai-draft`。

---

## 2026-10-29 | M0 仓库初始化与胸痛 MVP

### 背景

- 阅读并拆解 `docs/research/大规模急诊全流程会诊知识图谱研究报告.md`（170 行，8 张图）。
- 目标：先把“真实来源 + 可审计事实 + 可查询最小闭环 + 可持续治理”落地，而不是直接追求大规模。
- 计划经用户批准后执行；本条目记录实际完成情况。

### 完成

- [x] `Agent.md`：数据真实性五条、来源准入、事实生命周期、提交规范、DoD。
- [x] `schema/edkg.schema.json`：Schema v0.1（15 类实体、21 类关系、provenance/审核状态/约束）。
- [x] `data/registry/sources.json`：8 个来源登记（3 verified / 1 access_controlled / 4 candidate）。
- [x] `data/kg/entities.jsonl`：80 实体。
- [x] `data/kg/facts.jsonl`：116 事实，全部 `ai-draft`，provenance 100%。
- [x] `edkg/`：loader、validator、query、stats、CLI；零第三方依赖。
- [x] `scripts/verify_sources.py`、`scripts/audit_quotes.py`。
- [x] `tests/`：30 项单元测试（含 9 项负例）。
- [x] `docs/PLAN.md`、`docs/SCHEMA.md`、`docs/MVP.md`；原报告与图复制到 `docs/research/`。
- [x] `README.md`、`LICENSE`、`NOTICE.md`、`.gitignore`、`.gitattributes`、`pyproject.toml`、CI。

### 决策

| 编号 | 决策 | 理由 |
|---|---|---|
| D-001 | M0 只做胸痛一个主诉 | 来源完整、临床价值高、可在小规模验证闭环 |
| D-002 | 数据格式用 JSON/JSONL，零第三方依赖 | 环境无 PyYAML/pytest；可移植、CI 简单 |
| D-003 | M0 只用两份中文共识；ESI/ICD 留 M1 | 避免未核验映射/编码；先保证来源真实 |
| D-004 | 中国四级与 ESI 五级分别建模，不做映射 | 无可靠 crosswalk；防止错误分级 |
| D-005 | 全部事实 `ai-draft`，不声称临床验证 | 无临床专家参与；安全底线 |
| D-006 | 只存短引文+定位，不存全文/PDF | 版权限制；`NOTICE.md` 声明 |
| D-007 | 候选来源（MIMIC/DDXPlus/PrimeKG/ICD 等）只登记不使用 | 许可证/访问未核验；隔离风险 |
| D-008 | 事实必须过 `validate` 与 `audit_quotes` 双门 | 防 LLM/人工幻觉；可追溯 |
| D-009 | 代码 MIT；原创文档/数据 CC BY-NC 4.0 | 研究/非商业；第三方条款优先 |
| D-010 | 报告仅作设计输入，不搬其数字 | 报告引用未逐条核验 |
| D-011 | 优先 git；本机 git 传输不可用时用 GitHub API 提交 | 网络限制；API 提交仍是真实 commit |
| D-012 | M0 不实例化 Visit/CareEvent | 避免把患者记录写入公开图谱；流程层 M1 再做 |

### 验证（2026-10-29）

- `python -m edkg validate --strict`：**0 错误 / 0 警告**。
- `python -m unittest discover -s tests -v`：**30 项通过**。
- `python scripts/verify_sources.py`：3/3 开放来源 HTTP 200；AHRQ PDF 463,412 字节与登记一致。
- `python scripts/audit_quotes.py`：**116/116 引文命中**（HTML 去标签、归一空白后逐条比对）。
- `python -m edkg stats`：80 实体 / 116 事实 / provenance 100% / 重复三元组 0；仅引用 `src.cn.chest_pain.2019`（95 条）与 `src.cn.triage.2018`（21 条）。
- 查询：`python -m edkg query --complaint 胸痛` 可返回分诊候选指标（Ⅰ/Ⅱ/Ⅲ级）、高危鉴别、检查、治疗、处置、胸痛中心 MDT 与证据列表。

### 提交

- 仓库：https://github.com/qi-qi-qi-web/mapping-knowledge-domain
- 基线：`c730aa2f26c7b06afeeddd9898b312647dd7803a`（Initial commit，仅 README）
- 本次提交：`d39f783e72e6d88ae584676ea505576a344a84c9`（见上方回填条目）
- 方式：GitHub REST Git Data API（本机 `github.com` git 传输不可用）；凭据只在进程内读取，未落盘/未打印。

### 遗留/阻塞

- **临床审核未做**：全部 `ai-draft`；需要急诊/心内科专家双人盲评（TODO 阻塞项）。
- **ESI 五级未做**：AHRQ PDF 已登记，M1 抽取；不做四级/五级映射。
- **ICD 编码为空**：待 WHO 官方导出/许可核验。
- **低危病种结构化不足**：稳定性冠心病/GERD/肋软骨炎/神经官能症目前只有主诉关联。
- **病种级会诊未做**：M0 只有胸痛中心参与科室与转诊条件。
- **流程事件未实例化**：Visit/CareEvent 只有 Schema。
- **CI 状态**：已通过（Actions run 40813253228，见上方回填条目）。

### 下一步

- M1-01：ESI v4 五级标准抽取（独立量表，不做映射）。
- M1-02：WHO ICD-10 编码核验与填充。
- M1-03：呼吸困难/腹痛/发热 3 个主诉。
- M1-04：Neo4j/Cypher 导出 + 10 个查询用例。
- M1-05：20 条人工抽检 + 引文复核。
