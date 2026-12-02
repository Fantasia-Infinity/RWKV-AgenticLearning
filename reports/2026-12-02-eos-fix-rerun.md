# 2026-12-02 math-SFT EOS 修复与 G1m 重跑

> 触发：官方 12-02 Meetup 回顾中 Alic Li 提到"5,887 条回复 EOS 监督占比 0%"；复查发现我们的
> `sft-gsm8k-math` 同样 **0% 终止 EOS 监督**。本文记录修复、重跑与结论修正。
> 单 seed；同 200 题 × k4、temp1.0、同 GSM8K 数据。

## 0. 结论速览

| 实验 | 25 | 50 | 75 | 100 | 均值 | 对照旧（无 EOS） |
|---|---:|---:|---:|---:|---:|---:|
| G1m math-SFT（旧，无 EOS） | — | — | — | — | 15.62% | — |
| **G1m math-SFT（EOS 修复）** | — | — | — | — | **17.00%** | **+1.38pp（p=0.24, ns）** |
| G1m DAPO-100（旧，无 EOS） | 21.88 | 28.88 | 37.50 | 34.12 | **30.59%** | — |
| **G1m DAPO-100（EOS 修复）** | 11.75 | 19.62 | 25.87 | 24.62 | **20.47%** | **−10.12pp（p=9.8e-14）** |
| G1m SAO-100（旧，无 EOS） | 25.50 | 27.88 | 16.88 | 22.12 | **23.09%** | — |
| **G1m SAO-100（EOS 修复）** | 20.00 | 33.75 | 30.00 | 28.38 | **28.03%** | **+4.94pp（p=2.1e-05）** |

- **EOS 数据修复本身是正确性修复**（旧数据确实没有终止监督），但**行为影响不是"模型不会停"**：
  旧 SFT 在 20 条生成中也有 **20/20** 以 `finish_reason=stop` 结束；新 SFT 为 **19/20**。
  也就是说，RWKV-7 基座/模板已经给了模型终止先验，缺 EOS 监督没有变成"永不停止"。
- 修复后的 SFT 略好（+1.38pp，不显著），但 **RL 效果是算法相关的**：
  - **DAPO 明显变差**（−10.12pp，p≈1e-13）；
  - **SAO 明显变好**（+4.94pp，p=2.1e-05），也高于 base 19.88%（+8.16pp）。
- 因此：**旧结果不能简单说"作废"**；EOS 是真实数据缺陷，但其影响要通过重跑判断，且单 seed 下 DAPO 的下降可能是 seed/优化路径放大，需要第二 seed 才能定论。

![Figure 2: EOS audit](figures/fig2-eos-audit.png)

*Figure 2. EOS supervision audit and the algorithm-dependent effect of the fix (DAPO −10.1pp; SAO +4.9pp). Single seed; numbers from the 4-checkpoint means.*

## 1. EOS 修复

- 根因：`tools/build_gsm8k_math_sft.py` 未 append `eos_token_id`；calc/tool 数据都正确。
- 修复：append EOS、`loss_mask[-1]=1`、末位断言；修 `hashlib` 作用域 bug；新增 `tools/check_eos_supervision.py`。
- 新数据：`data/sft-gsm8k-math-eos`，7,473 train / 256 eval，len p50 174 / max 484，EOS **100%**，template `fcb74f2f…`。
- G1m SFT 重跑：job 30007280（1×A100，234 步，NoRA r16），SFT eval 17.00%，生成 stop 19/20。
  旧 SFT：job 29913331，15.62%，生成 stop 20/20。

## 2. 重跑设置（与旧对照一致）

| 项 | 值 |
|---|---|
| 起点 | `runs/g1m-sft-eos1g-30007280/hf_exports/global_step_234/policy` |
| DAPO | 2×A100，batch 4×4，max_gen 1280，100 步，ckpt25/50/75/100，**全参数** |
| SAO | 2×A100，16 prompts×1，critic NoRA r64，100 步，ckpt25/50/75/100，**policy 全参数** |
| 评测 | 同 200 题 × k4，temp 1.0，`eval_gsm8k_avgk.py` |

## 3. 解释与警示

1. **EOS 监督缺失 ≠ 不会停**：旧模型从基座/模板继承了终止行为；所以"0% EOS"是数据规范问题，不是旧指标全部崩掉的原因。
2. **EOS 对 SFT 是轻微正向（不显著）**；对 RL 则高度依赖算法/优化路径：
   - DAPO 旧 run 的 30.59% 可能是无 EOS 数据下的特定优化轨迹；EOS 后降到 20.47%，不能直接归因"EOS 有害"；
   - SAO 的 +4.94pp 也不能单 seed 定论。
3. **单 seed + 200 题子集**：DAPO/SAO 的 checkpoint 波动都很大（旧 DAPO 21.88–37.50，新 SAO 20.00–33.75）；所有结论只能当 screen。
4. 建议：若要回答"EOS 是否改善 RL"，至少做 **DAPO/SAO 各第二 seed**（EOS 版）后再比较；否则保持"数据正确性已修复，效果算法相关"的表述。

![Figure 4: checkpoint spread](figures/fig4-checkpoint-spread.png)

*Figure 4. Single-seed checkpoint spread. Each dot is one evaluated checkpoint; the diamond is the mean; the line is min–max. No confidence interval is implied.*

## 4. 产物

- 修复 commit：`ea333f6`（builder/checker/audit；本地，未 push）
- 新数据 stats：`data/sft-gsm8k-math-eos/stats.json`（EOS 100%）
- SFT：`runs/g1m-sft-eos1g-30007280`（job 30007280）
- DAPO EOS：`runs/g1m-dapo100-eos-30013008`（job 30013008）
- SAO EOS：`runs/g1m-sao100-eos-30013012`（job 30013012）
- 评测 JSON：`$SCRATCH/rwkv-agentic/results/g1m-{sft-eos,dapo100-eos,sao100-eos}-*.json`
## 5. RL 初始化来源（补充说明）

| RL 实验 | 初始化 |
|---|---|
| P2 FlashREINFORCE base 臂 | G1l base 直接开始（唯一 base-model RL 对照） |
| P2 math-SFT 臂 / DAPO / SAO | math-SFT step 234 |
| G1m DAPO/SAO/PEFT | G1m math-SFT step 234 |
| P3/P3c 工具 RL | 工具 SFT（p15-sft-v3 step 233），不是 math-SFT |

→ 数学 RL 除 P2 base 对照臂外都从 math-SFT 开始；工具 RL 从工具 SFT 开始；没有 base 直接跑 DAPO/SAO。
