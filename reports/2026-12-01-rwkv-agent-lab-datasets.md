# 2026-12-01 RWKV-Agent-Lab 数据集与失败分类核验（附"零评测"更正）

> 核验时间：2026-12-01 00:55–02:00 CET。来源：HF org API、两个数据集卡/文件、模型卡、GitHub API。
> 触发：外部《RWKV-Agent-Lab 成果总结》+ 用户提问"repo 里有什么需要更新"。

## 0. 组织构成（已回源，部分身份未核实）

HF 组织 `RWKV-Agent-Lab`（"RWKV Agent Lab"，**isVerified=false**）：

- **成员 4 人（HF org members API 实测）**：
  | HF 用户名 | 显示名 | 说明 |
  |---|---|---|
  | `chase-jay` | Chase jay_01 | 与 GitHub `w1c2j3`（Chase Jay）对应（推断：rwkv-pi/irwkv PR 作者） |
  | `Alic-Li` | Alic Li | GitHub `Alic-Li`（lightning_cuda 等作者） |
  | `No-22` | No-22 | GitHub `No-22-Github`（dsh-rwkv-plugin 作者） |
  | `chaoliangUNSW` | chaoliang yan | HF Pro；GitHub 上无同名公开账号 |
- **2 models + 2 datasets + 0 spaces**（org overview 实测） ✅
- **没有 GitHub org**：`github.com/RWKV-Agent-Lab` → **404** ✅（HF-only 属实）

身份/机构（外部总结声称）：
- ✅ **No-22**：GitHub 公司字段 `Hefei Vocational College of Economics and Technology`（合肥财经职业学院），属实；
- ⚠️ **chase-jay（"SSPU 2024 级学生"）、Alic-Li（"上科大硕士 + 元始智能实习"）、chaoliangUNSW（"UNSW 硕士"）**：
  HF/GitHub 公开资料里**没有**这些学校/机构字段，**未回源**，只能作为外部说法记录。

## 1. 模型资产复核（与外部总结的差异）

### 1.1 Bundle 实际文件
`RWKV7-Agent-7.2B-OpenSource` 当前 15 个文件，模型权重共 **6 个**：

| # | 文件 | 阶段 | 大小 |
|---|---|---|---:|
| 1 | `RWKV7-Agent-7.2B-v0.1.pth` | 共享 Agent 基座（Stage 1 A-D） | 14.40 GB |
| 2 | `RWKV7-Pi-7.2B-Anneal-v0.1.pth` | Pi Coding 后 SFT 退火 | 14.40 GB |
| 3 | `RWKV7-Pi-7.2B-v0.1-final.pth` | 旧 oldText/newText 编辑协议 | 14.40 GB |
| 4 | **`RWKV7-Pi-7.2B-v0.2.pth`** | **推荐：Line-Edit v2 + DAgger** | 14.40 GB |
| 5 | `RWKV7-Pi-7.2B-v0.1-final.w8a16.rwkvq` | 旧版 W8A16 | 7.69 GB |
| 6 | **`RWKV7-Pi-7.2B-v0.2.w8a16.rwkvq`** | **推荐量化版**（12–16 GB 卡） | 7.69 GB |

**修正外部总结的一处**：它把第 6 个列为 `RWKV7-DSH-7.2B-Anneal-*.pth`，但**该文件不在 bundle 中**；
`RWKV7-DSH-7.2B` 仓库实际只有 **adapter 一个权重文件**（`...-adapter-r64.pth`，302.2 MB ≈ 288 MiB，
模型卡写 "289 MB"）。DSH-Anneal 仅在 OpenSource 模型卡的谱系图里标注"由 DSH track 上传"，**尚未见公开文件**。

其他复核：
- Bundle 权重均为 **standalone merged BF16**（模型卡原文）✅
- 引擎 `rwkv-lightning-v1.8.15-*` 再分发有作者许可 ✅
- 下载量：OpenSource **0**、DSH **0**；likes：**1 + 1**（2026-12-01 实测）✅
- DSH adapter：**Rank-64 NoRA**，对 `rwkv7-g1l-7.2b-20261031-ctx34304` 提取，**98.71% SVD 能量、0 非目标张量差**，
  版本 `v4d-r64-editboost` ✅（外部总结说 289 MB 与卡一致；我们实测 302.2 MB 十进制 = 288.2 MiB，无矛盾）

### 1.2 关键更正：**不是"零评测分数"**

外部总结说"模型卡里没有任何 benchmark 数字 / 零评测分数"——**不准确**。
`RWKV7-DSH-7.2B` 模型卡**有完整评测表**（我们在 11-28 已记录）：

- **私有长程 benchmark `PB-20261120-200-Coding`（200 题/2000 分）**：
  base 279.16（13.96%）→ `RWKV7-Agent-7.2B` 728.33（36.42%）→ **DSH v0.1 980.83（49.04%）**（base 的 3.51×）
- **公开 Harbor benchmark**（k=1, max_steps=30）：
  HumanEvalFix **48.78%**、EditBench-zh **22.22%**、EditBench en **17.59%**、QuixBugs **5.00%**、Aider Polyglot **4.44%**

**正确的说法**：缺的是 **GSM8K / Terminal-Bench / SWE-bench / BFCL** 和 **Pi v0.2 的分数**；
而且这些公开分**绝对值仍低**（Aider 4.44%、QuixBugs 5%），与 Terminal-Bench 0/8 同一量级。
"没有 Pi v0.2 评测"才是真正的缺口。

## 2. `rwkv-pi-cot-trajectories-20261117`（核验全部关键点）

- **31,346 条**：**29,143 train + 2,203 validation** ✅
- 组成（数据集卡原表）：
  | 组件 | 输入版本 | 记录数 |
  |---|---|---:|
  | O2 | `rwkv-pi-train-20261114-cot-v2-dp4` | **19,353** |
  | T3 | `rwkv-pi-train-20261114-synth-cot-v2-dp4` | **8,524** |
  | T1 | `qwen-consolidated-20261106b-dp4` | 1,094 |
  | T2 | `deepseek-consolidated-20261108h-dp4` | 2,375 |
  （合计 31,346 ✅）
- **去重**：比较 segment 文本/训练掩码/end_target 后 **移除 0 条精确重复**；保留不同编辑版本；
  train/val 之间**无 family 或精确记录重叠** ✅
- **provenance**：`record_id` = 原始 segment 的 SHA256；`provenance_json` 含原始标识符、源 revision、
  仓库许可证、验证标签、输入行号 ✅
- **`end_target=0`**：段边界的 RWKV EOS 目标覆盖，**不向对话历史插 token** ✅（与 `rwkv_lightning_cuda` #27 一致）
- **开源成分**：**NVIDIA Open-SWE-Traces 18,480 条**（revision `4fa4c2a…`，CC BY 4.0）+
  **SI2CA 873 条**（revision `69931be…`，CC BY 4.0）✅
- 许可：**CC BY 4.0**；上游仓库代码按其 provenance 记录的许可证 ✅

## 3. `rwkv-pi-bad-cases-20261118`（核验全部关键点）

- **100 个代表案例**：从 **3,425 条非能力失败 / 37 次历史 PiRwkv 评测**中抽取（排除纯 `wrong_solution_verifier_failed`）✅
- **Top-7 失败分类（占历史失败比例）**：

| # | 类型 | 案例 | 历史占比 |
|---|---|---:|---:|
| 1 | `top1_repeated_bash_error_loop` | 20 | **30.5%** |
| 2 | `top2_context_window_exhausted` | 20 | **24.3%** |
| 3 | `top3_max_output_tokens_runaway_8192` | 16 | **16.0%** |
| 4 | `top4_long_horizon_drift_and_spin` | 16 | **14.7%** |
| 5 | `top5_truncated_xml_tool_call` | 10 | **4.8%** |
| 6 | `top6_repeated_read_write_edit_loop` | 10 | **4.9%** |
| 7 | `top7_hallucinated_nonexistent_tool_loop` | 8 | **3.0%** |
| | **合计** | **100** | **98.2%** |

- **992 个工作区的 on-policy 修复队列**（Teacher continuation synthesis / DAgger 闭环）：
  - `all-own-bad-cases-queue.jsonl`（992 条）
  - `tcv3-student-repair-576.jsonl`（575 个失败学生工作区）
  - `ds5k-delegation-repair.jsonl`（417 个失败 RWKV 子 agent 工作区）
  - `manifest.json`：含推荐 **9.6K epoch State Ledger 压缩配置** ✅
- 许可：**Apache-2.0** ✅

**分类含义**：前四类合计 **85.5%** 都是控制流失控（循环 30.5+4.9+3.0=38.4%；上下文/输出 24.3+16.0=40.3%；
漂移空转 14.7%），与我们 P3 多轮工具 RL 负结果（重复调用、格式失败、跳出闭环）以及 No.22
Terminal-Bench 0/8 的失败分析（复读、打转、fix-git 同命令 52 次）**完全同构**。

## 4. 判断

1. **这是目前公开的最完整 RWKV agent 数据/资产组合**：7.2B 模型族（SFT/anneal/DAgger）+
   31,346 条带 provenance 的轨迹 + 3,425 条失败归因 + 992 工作区修复队列。
2. **训练路线仍是 SFT/DAgger**（on-policy 监督纠错），**不是 RLVR/GRPO**。
3. **"零评测"应更正**：DSH 卡有私有 PB + 5 个公开 Harbor 分；缺的是 Pi v0.2 分和 GSM8K/TB/SWE/BFCL。
4. **对我们**：
   - 失败分类可直接用于我们 P3/P4 的 harness 约束设计（loop guard、context/output 上限、tool 幻觉拦截）；
   - 数据许可允许复用：轨迹 **CC BY 4.0**（需署名）、bad cases **Apache-2.0**；模型权重 **Apache-2.0**；
     **rwkv-pi 客户端代码无 LICENSE**（不可复用代码）；
   - 他们用 DAgger + Line-Edit v2 绕过我们 answer-only RL 撞到的 tool-call shortcut，是互补路线。

## 5. 我们 repo 的更新（本次）

- 本报告：组织构成、数据集、失败分类、**"零评测"更正**、checkpoint 列表更正；
- `reports/2026-11-28-new-agent-models.md`：补链接与本报告结论；
- `tracking/sources.md`：记录 4 名 HF 成员、数据集/失败分类、许可；
- README 生态发现：补充 RWKV-Agent-Lab 7.2B agent 家族 + 公开数据集（非 RL）；
- 站点重建（38 页）。

## 6. 引用

- HF org: https://huggingface.co/RWKV-Agent-Lab （members API `/api/organizations/RWKV-Agent-Lab/members`）
- cot 数据集: https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv-pi-cot-trajectories-20261117
- bad-cases: https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv-pi-bad-cases-20261118
- OpenSource bundle: https://huggingface.co/RWKV-Agent-Lab/RWKV7-Agent-7.2B-OpenSource
- DSH adapter（含评测）: https://huggingface.co/RWKV-Agent-Lab/RWKV7-DSH-7.2B
- rwkv-pi: https://github.com/w1c2j3/rwkv-pi
