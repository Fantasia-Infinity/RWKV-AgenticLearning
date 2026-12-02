# G1m-1.5B RL-PEFT（NoRA r16）vs 全参数：DAPO / SAO 100 步对比

> 2026-12-02。**单 seed 筛查**；基座/数据/采样/评测与 `2026-12-01-g1m-vs-g1l-rl100.md` 完全一致，
> 唯一变化是 RL policy 从全参数改为 **NoRA r16**（SAO critic 仍为 NoRA r64）。
> 机器可读汇总：`reports/data/2026-12-02-g1m-rl-peft-summary.json`。

## 0. 结论速览

| 实验 | 25 | 50 | 75 | 100 | 均值 | vs 全参数 |
|---|---:|---:|---:|---:|---:|---:|
| G1m DAPO-100 全参数 | 21.88 | 28.88 | 37.50 | 34.12 | **30.59** | — |
| **DAPO PEFT r16, lr=1e-5** | 4.62 | 1.62 | 1.12 | 1.12 | **2.12** | **−28.47pp（p≈0）** |
| **DAPO PEFT r16, lr=1e-6** | 18.25 | 20.25 | 20.12 | 20.38 | **19.75** | **−10.84pp（p=9.6e-15）** |
| G1m SAO-100 全参数 | 25.50 | 27.88 | 16.88 | 22.12 | **23.09** | — |
| **SAO PEFT r16, lr=1e-5** | 14.62 | 21.38 | 38.88 | 30.50 | **26.34** | **+3.25pp（p=2.4e-03）** |

**一句话：DAPO 上 NoRA r16 policy 不可用（lr=1e-5 直接崩，lr=1e-6 仍低 10.8pp）；SAO 上 PEFT 有正信号（+3.25pp）但单 seed、曲线极不稳定，不能据此下结论。**

![Figure 1: main comparison (PEFT is panel C)](figures/fig1-100step-main.png)

*Figure 1 (panel C). NoRA r16 PEFT screen against the G1m full-parameter runs; panel D summarises the means. Single seed.*

## 1. 实验设置（严格对照 G1m 全参数）

| 项 | 值 |
|---|---|
| 起点 | `runs/g1m-sft-29913331/hf_exports/global_step_234/policy`（G1m math-SFT 234 步，NoRA r16 已合并） |
| 基座 | G1m-1.5B（20261130, ctx65536） |
| DAPO | batch 4×4, max_gen 1280, 100 步, ckpt@25/50/75/100, 2×A100 |
| SAO | 16 prompts×1, critic NoRA r64, `gae_adaptive`, 100 步, ckpt@25/50/75/100, 2×A100 |
| PEFT | policy **NoRA r16**，α=16，targets `r_proj,k_proj,v_proj,o_proj,mlp.key,mlp.value,lm_head`；SAO critic 保持 **NoRA r64**（`mlp.key,mlp.value`） |
| policy lr | DAPO/SAO 主臂 **1e-5**；DAPO 追加 **1e-6** 诊断臂 |
| 评测 | 200q × k=4, temp=1.0, `eval_gsm8k_avgk.py --data $SCRATCH/data/gsm8k` |

## 2. P0 smoke（先验证 PEFT 路径）

- policy 日志确认 `rank: 16, use_nora: true`；SAO critic `rank: 64, use_nora: true`。
- 2 步 smoke 均成功导出 **合并后的完整 HF 权重**（`model.safetensors` ~2.9GB，含 tokenizer/config）；
  step1 与 step2 权重 hash 不同 → adapter 确实更新并被合并。
- `fsdp_strategy.save_hf_model` 调用 `iter_merged_lora_weights`；vLLM 侧安装 in-memory LoRA patch。
- DAPO smoke 第 1 步 `grad_norm=7.87`，证明 adapter 参数有梯度；第 2 步全零奖励导致 `grad_norm=0`（正常）。
- 局限：smoke 没有用非零 advantage 的长跑直接比对"rollout 用的权重 vs 更新后权重"；这一点依赖框架已有的
  adapter sync 路径（`load_lora_adapter`），本报告不把它当成额外证明。

## 3. 训练曲线诊断：DAPO lr=1e-5 是崩溃，不是普通变差

DAPO PEFT lr=1e-5 后段日志：

- `response_length` 从数百降到 **12–16 tokens**；
- `policy_entropy` 降到 **0.26–0.40**；
- 大多数 step `reward/avg_raw_reward = 0`；
- 最终 checkpoint 的预测大量是 `100 / 600 / 2100` 之类的短整数，pass@4 仅 1–11%。

→ 这是**学习率过高导致的策略坍缩**（短回答、低熵）。lr=1e-6 重跑后 response length 恢复（常见 200–1280），
但四点均值 **19.75%**，仍在 G1m SFT（15.62%）与 base（19.88%）附近，远低于全参数 DAPO（30.59%）。
说明即使修掉 lr，**DAPO 在 r16 低秩 policy 上仍明显欠拟合**。

## 4. SAO：正信号但不稳定

SAO PEFT 四点：14.62 / 21.38 / **38.88** / 30.50，均值 26.34%，比全参数 23.09% 高 3.25pp（p=2.4e-03），
也高于 G1m SFT（15.62%）与 base（19.88%）。

但必须注意：
- **单 seed**；SAO 全参数本身四点波动就很大（16.88–27.88）；
- PEFT 曲线从 step25 的 14.62 跳到 step75 的 38.88，再回落到 30.50；
- 评测为 200 题子集；G1m 无官方评测。
因此只能定位为"**值得复跑的候选**"，不能写"SAO PEFT 优于全参数"。

## 5. 成本/吞吐（仅作参考）

| 运行 | 训练 wall time | 备注 |
|---|---:|---|
| DAPO 全参数（旧） | ~2h56 | 100 步，含内部 eval |
| DAPO PEFT lr=1e-5 | ~35 min | **不可比**：策略坍缩成 12-token 输出，rollout 变短 |
| DAPO PEFT lr=1e-6 | ~1h34 | 健康长度；仍比全参数快，但受 rollout 长度/排队影响 |
| SAO 全参数（旧） | ~3h | 含 1024 条内部 eval |
| SAO PEFT lr=1e-5 | ~3h40 | 与全参数接近 |

结论：**PEFT 确实省 optimizer/checkpoint 开销，但本轮 wall-time 差异主要被 rollout 长度和排队污染，不能当成加速证据。**

## 6. 决策建议

1. **DAPO 不要切 r16 PEFT**：lr=1e-6 仍 −10.84pp；lr=1e-5 会崩。若还要救，下一步应做 **r64**（容量）或
   **DAPO 专用 lr 扫描（2e-6/5e-6）**，而不是继续 r16。
2. **SAO 可以复跑**：先做 **第二 seed** 验证 26.34% 是否可重复；若复现，再讨论是否作为默认省显存方案。
3. 如果目标是"RL 也用 PEFT 且不损效果"：本轮证据是 **DAPO 不成立，SAO 有可能**；不能一概而论。

## 7. 产物

- DAPO PEFT lr1e-5：`runs/g1m-dapo-peft100-29972868`（job 29972868）
- DAPO PEFT lr1e-6：`runs/g1m-dapo-peft100-lr1e-6-29984391`（job 29984391）
- SAO PEFT：`runs/g1m-sao-peft100-29972869`（job 29972869）
- 评测：array job 29972870（8 ckpt）+ 29984392（4 ckpt）
- 结果 JSON：`$SCRATCH/rwkv-agentic/results/g1m-{dapo,sao}-peft100-*.json`
