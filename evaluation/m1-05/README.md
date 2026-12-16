# M1-05 质量评估包

状态：**round 3 智能体团队内部质量评审已完成并通过 gate；这是内部 AI 质量检查，不是临床验证。** 当前图谱为 135 实体 / 177 事实，全部 `ai-draft`。本轮评审按用户明确指示由两名独立智能体评审者完成，模式记录为 `agent-team`；不能表述为“人类盲评”或“临床验证通过”。

## 当前结果（round 3，2026-12-16）

- 当前样本：`sample.json`，从修正后的 177 条事实中分层抽取 20 条，固定 seed `20261120`，覆盖 14 个谓词；方法为每个谓词至少 1 条，再从最大层补足至 20 条，最终 shuffle。
- 评审 A：correct 18、partial 2、error 0；strict 90.0%，lenient 95.0%。
- 评审 B：correct 19、partial 1、error 0；strict 95.0%，lenient 97.5%。
- 评审者间一致性：observed agreement 95.0%，Cohen's kappa **0.6429**，unanimous correct 18/20（90.0%），disagreements 1；A↔B 双向 macro-F1 均为 0.8198。
- **Gate 通过**：最低 strict accuracy 90.0% ≥ 90%，unanimous correct rate 90.0% ≥ 90%。报告见 `report.json`。
- 非阻断的残余 `partial`：M105-08（`fact.anticoagulation.treats.ape`，评审 A 指出来源限定“高危肺栓塞”，B 判 correct）；M105-20（`fact.chest_pain.recommended_test.ecg`，两名评审认为“十二导联”未被该时间窗引文直接支持）。这些是后续数据维护项，本轮未为追分而改动评审或指标。

测试：`python scripts/m1_05_evaluate.py --sample evaluation/m1-05/sample.json --a evaluation/m1-05/review_a.csv --b evaluation/m1-05/review_b.csv --json` 退出码 0。

## 当前文件（round 3）

- `sample.json`：177 条事实中抽取的 20 条评审样本；含 `assertion_type` 与推断说明，不含 `fact_id` 与置信度。
- `sample_manifest.json`：`sample_id -> fact_id` 审计映射，评审期间不得展示。
- `review_packet.md`：评审包说明与 20 条待评事实（含引文、定位、限定条件和推断说明）。
- `review_template.csv`：空白评分表，列为 `sample_id,verdict,comment`。
- `review_a.csv`、`review_b.csv`：两名独立评审者的 round 3 评分。
- `report.json`：round 3 指标与 gate 结果。
- `round-3/`：round 3 完整归档（样本、评审包、两份评分、报告）。
- `round-2/`、`round-1/`：历史轮次归档；旧评分不得套用到当前样本。

## 历史轮次

### round 1

评审 A：correct 13、partial 7、error 0（strict 65.0%、lenient 82.5%）；评审 B：correct 17、partial 3、error 0（strict 85.0%、lenient 92.5%）。observed 60.0%，kappa -0.0127，unanimous correct 11/20（55.0%），gate 未通过。评分没有可核验的独立人员身份记录，只作内部质量反馈和历史记录。报告见 `round-1/report.json`。

### round 2

对 188 条事实抽取 20 条，评审 A：correct 13、partial 7、error 0（strict 65.0%、lenient 82.5%）；评审 B：correct 11、partial 9、error 0（strict 55.0%、lenient 77.5%）。observed 90.0%，kappa 0.7938，unanimous correct 11/20（55.0%），gate 未通过。该轮反馈未确认独立临床人员身份，只作为内部反馈；报告见 `round-2/README.md` 与历史评审文件。

## 数据修正摘要（round 2 后 188 → 177）

- 删除 11 条引文不支持其关系标签、主体或对象细节的事实（胆囊炎→超声、脓毒症→血培养、急性心梗→心电图、非急症独立级别、肺炎→咳嗽、张力性气胸→极度呼吸困难鉴别、AAD→血压不对称鉴别、ACS→心电图鉴别、发热→头颅CT、脓毒症→意识改变、超声心动图→内膜片）。
- 删除引文未直接支持的全部编辑性限定：RECOMMENDED_TEST 的 `priority`、TREATS 的 `urgency`、SUPPORTS 的 `strength`、MAY_INDICATE 的 `risk`、PRESENTS_WITH 的 `typicality`。
- 扩写/替换关键引文（胸痛危险分层、呼吸困难、肺炎、哮喘、检查、治疗、分诊级别定义与判定依据、支持/检查产出）；中文分诊级别引文包含级别表头，ESI 级别定位补充级别上下文。
- 10 条 `HAS_RISK_FACTOR` 改标 `assertion_type=inferred` 并逐条写明推断 rationale；当前为 167 条 explicit + 10 条 inferred，全部仍为 `ai-draft`。
- `find.severe_sudden_dyspnea` 的标签改为“极度呼吸困难 / Severe dyspnea”，保留 id 兼容；`fact.acs.recommended_test.bnp` 改为 `fact.chest_pain.recommended_test.bnp`（主体为胸痛）。
- 复核与导出：`validate --strict` PASS 135/177/9；`audit_quotes` 177/177 + ICD 9/9；61 项测试通过；Neo4j 导出 135 节点 / 177 关系 / 14 谓词、27 个 CSV，10 个查询用例离线一致。

## 评审模式与边界

- 当前 round 3 的评审模式是 **agent-team**：两名独立智能体评审者分别只读自己的评审包与评分模板，独立给出 verdict/comment；不从 manifest 或原始事实索引取信息，不互相讨论。评审意见和报告已归档。`reviewer-c` / `reviewer-d` 作为 A/B 的内部角色标识记录。
- 评审者的判定为 `correct`（主体、关系、客体、限定条件均被引文支持且无重大歧义）、`partial`（核心成立但限定/表述不精确或仅间接支持）、`error`（引文不支持或主客体/关系错误）。`inferred` 事实按引文 + rationale 判断，不把推断误当原文直述。
- 本包是覆盖导向的分层样本，不是按事实总体患病率加权；结论仅对这 20 条负责，不能外推为全图准确率。P/R/F1 是两个评审者之间的一致性指标，不是外部 gold standard 上的抽取性能。
- 内部评审通过不等于临床验证；全部事实保持 `ai-draft`，临床专家审核仍是独立事项。当前没有真实 Neo4j 实例参与本评估；M1-05 不评估图数据库性能。
- gate 未过时必须修数据，不得改指标、改样本或伪造评分；历史评分不得套用到后续样本。
