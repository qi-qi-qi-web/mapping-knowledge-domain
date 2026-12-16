# M1-05 双人独立评审包

- 生成日期：2026-12-16
- 抽样总体：177 条事实
- 样本量：20
- 随机种子：20261120
- 抽样方法：predicate-stratified: one fact per predicate stratum, then 6 additional facts from the largest strata; within-stratum random selection; item order shuffled

## 评审说明

请两名评审者各自独立完成，不要互相讨论，也不要查看 `sample_manifest.json`。
评审者可以是人工评审者或团队指定的智能体评审者；两者都只依据本包给出的来源、定位、引文和推断说明核验。
每条事实只判断三选一：`correct`（正确）、`partial`（部分正确）、`error`（错误）。
依据页面给出的来源、定位和引文判断；不要用自身记忆补全引文未支持的内容。
`assertion_type=explicit` 表示引文直接支持该事实；`assertion_type=inferred` 表示这是明确标注的推断，应结合引文与 `rationale` 判断推断链是否合理。
不要因为事实是推断就自动判错；也不要将被标注为推断的结论当作引文原话。
评审者 A 填 `review_a.csv`，评审者 B 填 `review_b.csv`；不要交换或覆盖文件。

## 待评事实

### M105-01

- 事实：急性冠状动脉综合征（`cond.acs`） --表现为--> 胸部闷痛、压迫感或憋闷感（`find.chest_pressure`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.2 症状
- 引文：> ACS症状主要包括发作性胸部闷痛、压迫感或憋闷感，甚或濒死感，部分患者可放射至上肢、后背部或颈部，劳累、情绪激动、气候骤变等均可诱发，持续数分钟至数十分钟，休息或硝酸甘油可缓解，持续时间超过20min未缓解，需考虑急性心肌梗死的可能性
- 断言类型：explicit

### M105-02

- 事实：胸痛中心（`proc.chest_pain_center`） --参与角色--> 急诊科（`dept.emergency`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§6 胸痛中心建设
- 引文：> 院前急救、急诊科和心内科是胸痛中心建设的主要参与者
- 断言类型：explicit

### M105-03

- 事实：急性肺栓塞（`cond.ape`） --表现为--> 晕厥（`find.syncope`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.2 症状
- 引文：> APE常伴呼吸困难或咯血，常同时合并氧饱和度下降，甚或晕厥、猝死
- 断言类型：explicit

### M105-04

- 事实：ESI 5级 需0项资源（`level.esi.5`） --级别判定依据--> 预计不需要资源（`crit.esi.resources_0`）
- 来源：Emergency Severity Index, Version 4: Implementation Handbook（`src.us.ahrq.esi.v4.2005`）
- 定位：ESI level-5 criteria; Chapter 5, Expected Resource Needs
- 引文：> patients who are expected to consume no resources are classified as level 5
- 断言类型：explicit
- 限定条件：`criterion_type`=algorithm

### M105-05

- 事实：急性冠状动脉综合征（`cond.acs`） --危险因素--> 冠心病家族史（`risk.family_history_chd`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.1 病史
- 引文：> 是否有高血压病、糖尿病、血脂异常、吸烟史、冠心病家族史等心血管危险因素
- 断言类型：inferred
- 推断说明：源文列出胸痛患者的心血管危险因素；将其归并到急性冠脉综合征属于上下文推断。

### M105-06

- 事实：Ⅳ级 亚急症（`level.cn4.4`） --归属--> 普通诊疗区（`area.general`）
- 来源：急诊预检分诊专家共识（`src.cn.triage.2018`）
- 定位：§4 急诊分级分区管理；表 2
- 引文：> Ⅳ级患者在普通诊疗区顺序就诊
- 断言类型：explicit

### M105-07

- 事实：直接经皮冠状动脉介入治疗（`int.pci`） --治疗--> 急性冠状动脉综合征（`cond.acs`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§5.1.1 急性ST段抬高型心肌梗死
- 引文：> 明确STEMI的患者可根据现实条件选择合适的再灌注策略[24]，包括直接PCI（primaryPCI，PPCI）、转运PCI或静脉溶栓治疗
- 断言类型：explicit
- 限定条件：`context`=STEMI再灌注

### M105-08

- 事实：抗凝治疗（`int.anticoagulation`） --治疗--> 急性肺栓塞（`cond.ape`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§5.3 急性肺栓塞
- 引文：> 对于高危肺栓塞患者，应尽快完成床旁超声检查，尽快进行抗凝治疗
- 断言类型：explicit

### M105-09

- 事实：呼吸困难（`cc.dyspnea`） --推荐检查--> 脑钠肽/氨基末端脑钠肽前体（`test.bnp`）
- 来源：呼吸困难（`src.msd.dyspnea.2025`）
- 定位：诊断（其他检查）
- 引文：> 心力衰竭爆裂音、S3奔马律、中心或外周容量超负荷的体征（如颈静脉怒张、外周水肿）端坐呼吸或夜间阵发性呼吸困难胸部X光检查BNP检测超声心动图
- 断言类型：explicit
- 限定条件：`timing`=unspecified

### M105-10

- 事实：心电图提示急性心肌梗死（`find.ecg_acute_mi`） --支持--> 急性心肌梗死（`cond.acute_mi`）
- 来源：急诊预检分诊专家共识（`src.cn.triage.2018`）
- 定位：§3 表 1 急诊预检分诊分级标准
- 引文：> ECG提示急性心肌梗死
- 断言类型：explicit

### M105-11

- 事实：急性主动脉夹层（`cond.aad`） --典型去向--> 转诊至具备能力医院（`disp.transfer`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§5.2 急性主动脉夹层
- 引文：> 不具备大血管介入和手术能力的医疗机构，应当建立完善的急性主动脉夹层转诊机制
- 断言类型：explicit
- 限定条件：`context`=不具备大血管介入和手术能力

### M105-12

- 事实：胸痛（`cc.chest_pain`） --可能提示--> 急性冠状动脉综合征（`cond.acs`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§1 急性胸痛救治现状
- 引文：> 急性胸痛病因繁多、病情严重性差异极大，不仅包括急性冠状动脉综合征（acutecoronarysyndrome，ACS）、以急性主动脉夹层（acuteaorticdissection，AAD）为主的急性主动脉综合征（acuteaorticsyndrome,AAS）、以急性肺栓塞（acutepulmonaryembolism，APE）为主的“急性肺动脉综合征”及张力性气胸（tensionpneumothorax）等高危胸痛，也包括稳定性冠心病、胃食管反流病、肋间神经痛、神经官能症等中低危胸痛
- 断言类型：explicit

### M105-13

- 事实：胸痛（`cc.chest_pain`） --可能提示--> 急性肺栓塞（`cond.ape`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§1 急性胸痛救治现状
- 引文：> 急性胸痛病因繁多、病情严重性差异极大，不仅包括急性冠状动脉综合征（acutecoronarysyndrome，ACS）、以急性主动脉夹层（acuteaorticdissection，AAD）为主的急性主动脉综合征（acuteaorticsyndrome,AAS）、以急性肺栓塞（acutepulmonaryembolism，APE）为主的“急性肺动脉综合征”及张力性气胸（tensionpneumothorax）等高危胸痛，也包括稳定性冠心病、胃食管反流病、肋间神经痛、神经官能症等中低危胸痛
- 断言类型：explicit

### M105-14

- 事实：ESI 2级 高危/不能等待（`level.esi.2`） --级别判定依据--> 高危情况（可能迅速恶化或需时间敏感治疗）（`crit.esi.high_risk`）
- 来源：Emergency Severity Index, Version 4: Implementation Handbook（`src.us.ahrq.esi.v4.2005`）
- 定位：ESI level-2 criteria; Chapter 3, Decision Point B, Is This a High-risk Situation?
- 引文：> A high-risk patient is one whose condition could easily deteriorate or a patient who presents with symptoms suggestive of a condition requiring time-sensitive treatment.
- 断言类型：explicit
- 限定条件：`criterion_type`=algorithm

### M105-15

- 事实：CT血管造影（`test.cta`） --检查产出--> 主动脉内膜片（`find.intimal_flap`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§4.5 CT及CT血管造影（CTA）检查
- 引文：> 血管内膜征，主动脉管腔内发现动脉内膜片提示夹层或壁间血肿
- 断言类型：explicit

### M105-16

- 事实：张力性气胸（`cond.tension_pneumothorax`） --危险信号--> 发绀（`find.cyanosis`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.2 症状
- 引文：> 张力性气胸患者表现为极度呼吸困难，缺氧严重者出现发绀、甚至窒息
- 断言类型：explicit

### M105-17

- 事实：急性冠状动脉综合征（`cond.acs`） --需鉴别--> 急性肺栓塞（`cond.ape`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.4 辅助检查
- 引文：> 胸痛三联CTA可同时鉴别ACS、AAD、APE三种高危胸痛
- 断言类型：explicit

### M105-18

- 事实：张力性气胸（`cond.tension_pneumothorax`） --危险因素--> 肺大疱/肺结核等慢性肺病（`risk.copd_bulla`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.1 病史
- 引文：> 是否有肺大疱、肺结核等慢性肺病病史或剧烈咳嗽、体型瘦长等危险因素
- 断言类型：inferred
- 推断说明：源文列出肺大疱、肺结核等气胸危险因素；具体关系为归并推断。

### M105-19

- 事实：中国急诊预检分诊四级标准（2018）（`scale.cn_4level_2018`） --分诊级别--> Ⅳ级 亚急症（`level.cn4.4`）
- 来源：急诊预检分诊专家共识（`src.cn.triage.2018`）
- 定位：§3.1 预检分诊级别
- 引文：> Ⅳ级为亚急症或非急症患者。亚急症患者存在潜在的严重性，此级别患者到达急诊一段时间内如未给予治疗，患者情况可能会恶化或出现不利的结局，或症状加重及持续时间延长；非急症患者具有慢性或非常轻微的症状，即便等待较长时间再进行治疗也不会对结局产生大的影响。
- 断言类型：explicit

### M105-20

- 事实：胸痛（`cc.chest_pain`） --推荐检查--> 十二导联心电图（`test.ecg_12lead`）
- 来源：急性胸痛急诊诊疗专家共识（`src.cn.chest_pain.2019`）
- 定位：§3.2.4 辅助检查
- 引文：> 所有胸痛患者在首次医疗接触后应在10 min内完成心电图检查
- 断言类型：explicit
- 限定条件：`timing`=within_10min

## 判定规则

- `correct`：主体、关系、客体和限定条件都得到引文支持，且没有明显临床歧义。
- `partial`：核心关系对，但缺少重要限定，或引文只间接支持，或表述不够精确。
- `error`：引文不支持该关系，主客体错误，或关系方向错误。

本包只用于 M1-05 内部质量评审；在两名独立评审者完成评审前，不得将本轮标记为通过。
