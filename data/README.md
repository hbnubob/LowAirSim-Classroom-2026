# 数据模板与治理

本目录 **只有表头，没有任何参与者数据**。真实记录由课程负责人在数据锁定后按下列 schema 填入；填完再运行 `analysis/analyze.py`。

| 文件 | 粒度 | 列 |
|---|---|---|
| `roster.csv` | 一名学生一行 | `student_code,consent_at,withdrawn_at,cohort` |
| `concept_test.csv` | 一次作答一行 | `student_code,phase,item_no,chosen,answer_key,timestamp` |
| `process_metrics.csv` | 一条事件一行 | `student_code,session_id,experiment_no,step_no,action,ts,run_id,quality_flag,revision_flag,config_hash` |
| `funnel.csv` | 一实验一阶段一行 | `experiment_no,stage,students` |
| `sus_load.csv` | 一题一行 | `student_code,instrument,item_no,response,timestamp` |
| `rubric_ratings.csv` | 一评分条目一行 | `student_code,report_id,objective,rater_code,round,score,rationale,rated_at` |

## 硬规则

1. 不写姓名、学号原值、邮箱、电话、精确位置；只用 `student_code`。姓名映射单独加密保管。
2. `phase` ∈ {pre,post}；`action` ∈ {launch,config,run,compare,replay,report}；`objective` ∈ {O1,O2,O3,O4}；`round` ∈ {primary,adjudication}。
3. 缺失值留空，不插补；分析脚本会显式报告被排除的记录数与原因。
4. `quality_flag` / `revision_flag` 只能由 `analysis/analyze.py` 按预定义规则从事件序列推导，不允许手工置 1。
5. 课程赝本 `SYNTHETIC_study.sqlite3` 的任何行都不得导入这些模板；它只是仿制副本，不是真实课堂记录。

## 公开与保留

- 原始日志：校内服务器保留 3 年，授权访问。
- 对外：仅聚合表、`results/` 下四张结果表、去标识化作品样本；公开仓库不含原始日志。
- 退出：`withdraw_student(course, student)` 撤销会话；经批准删除用 `delete_data=True`，并在分析报告中记录删除人数。
