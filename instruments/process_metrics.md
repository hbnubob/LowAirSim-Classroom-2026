# 过程指标：步次完成、对比质量、修改行为

数据源：平台 `events` 表（`launch / config / run / compare / replay / report`）+ `runs` 表的完整 `config` JSON。三者都不取决于运行次数，避免"多跑几次就高分"。

## 1. 步次完成（step completion）

- 分子：该学生在 8 个实验 × 3 步 = 24 步中已记录完成的步数（平台 `progress()` 判定）。
- 分母：24。给出班级均值、中位数、四分位区间。
- **六阶段漏斗**：进入(launch) → 配置(config) → 运行(run) → 对比(compare) → 回放(replay) → 交报告(report)，逐阶段人数与转化率；按实验编号再分层一次。
- 判定：≥80% 在册学生完成 ≥6/8 实验；放弃率 <20%（开始第 1 个实验但未交第 6 个实验报告）。

## 2. 对比质量（comparison quality）

一次对比计入"高质量"需同时满足：

1. 两条 `run` 属同一学生、同一实验、同一会话；
2. 除该实验的 `keys` 参数外，其余参数完全相同，`config.seed` 相同；
3. 报告或对照说明中引用了两个运行编号；
4. 不是同一配置的重复运行（配置哈希不同）。

输出：每实验高质量对比数、班级人均高质量对比数、重复运行占比。判定：每实验 ≥3 次高质量对比。

## 3. 修改行为（revision behaviour）

- 把每个会话的事件按时间切成序列，检测 `compare → config → run` 子序列，记为一次"基于证据的修正"。
- 统计指标：含至少一次完整修正链的会话占比、人均修正次数、修正后指标变化方向（仅描述，不做因果推断）。
- 与刺激回忆访谈（8–10 人）交叉验证：访谈里能解释"为什么把带宽从 20 改到 10"的学生，其轨迹应出现该修正链。

## 4. 三层证据如何对应论文

| 指标 | 对应主张 | 为什么能作证据 |
|---|---|---|
| 步次完成 + 漏斗 | 三链可操作（项目适配链、知识链接链） | 说明 24 步设计在真实课堂被走完，而非只存在于规格 |
| 对比质量 | 评价链 / 可复现 | 固定种子与单因素对照是 reproducible 的学习者侧对应物 |
| 修改行为 | 学习分析 | 从日志还原"假设→配置→对比→修正"，是过程性学习证据而非计数 |

## 5. 数据落表

- `data/process_metrics.csv`：`student_code,session_id,experiment_no,step_no,action,ts,run_id,quality_flag,revision_flag,config_hash`
- `data/funnel.csv`：`experiment_no,stage,students`（可由分析脚本从 process_metrics 直接生成，模板留空即可）

`action` 取值限于 `launch/config/run/compare/replay/report`；`quality_flag` / `revision_flag` 为 0/1。
