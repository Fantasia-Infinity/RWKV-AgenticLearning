# 2026-12-01 SFT 数据审计：哪些合理、哪些需要修

> 问题："我们用的 SFT 数据合理吗？" 核验对象：P1.5 tool-call v3、math-SFT、GSM8K-calc SFT。
> 方法：读生成器代码/规格，统计 scratch 上的实际数据，重建 held-out 任务做 train/test 重叠检查。

## 0. 结论

| 数据集 | 用于"教格式/协议" | 用于"泛化/能力"结论 | 主要问题 |
|---|---|---|---|
| P1.5 tool-call v3（2,242） | ✅ 合理（格式单一、含负样本、模板一致） | ❌ 不能（任务由固定模板生成，且 held-out 被污染） | held-out 44/120 与训练同 question_id |
| math-SFT（7,473） | ✅ 合理（标准 GSM8K train，1 epoch） | ⚠️ 有限（SFT 后 avg@4 反而 21.0→17.5） | 数据本身干净；只是 SFT 不涨数学 |
| GSM8K-calc SFT（7,473） | ✅ 合理（23,716/23,716 算术标记全部一致） | ⚠️ 有限（脚本化轨迹 + 轮次预算不一致） | 平均 3.17 次调用、最高 9 次，但 RL `max_turns=3` |

**一句话：数据生成工程是严谨的（确定性、全部校验、无测试集泄漏），但"held-out 泛化"和"真实工具能力"不能由这批数据支撑；其中两个问题可以修。**

---

## 1. 数据实际长什么样（实测）

### P1.5 tool-call v3（`$SCRATCH/data/sft-p15-v3`）
- **2,242 train / 258 eval**；6 类：`code_task 450 / calc 450 / file_edit 450 / local_search 450 / direct 450 / stats 250`
- 负样本：`test_fail_then_fix 154`、`duplicate_read_rejected 136`、`tool_error_retry 116`、`empty_results_retry 106`、`bad_pipe_retry 68`、`refusal 22`
- token：**p50 483 / p95 875 / max 876**；assistant token 占比 p50 **22%**；render 失败 0、超长 0
- 训练：batch 32 × **70 步 = 1 epoch**（2,242/32）
- 样例（code_task）：read stub → edit → run_tests → "2 passed"；calc：真实算术；stats：合成日志 grep；local_search：合成文档 + 空结果重试；file_edit：合成 config；direct：安全拒绝
- **观察**：全部工具输出由 `envs.py` 确定性生成（无模型调用、无真实文件系统/工具执行）；System prompt 对所有类别都写"需要算术就调用 calc"，但 file_edit/code_task 的 tools 里没有 calc——**提示词与工具集不一致**（小问题，但可修）

### math-SFT（`$SCRATCH/data/sft-gsm8k-math`）
- **7,473 train / 256 eval**（eval 来自 GSM8K **validation/test** 的随机 256 题，**无泄漏**）
- token：p50 **173**、max 483；1 epoch（234 步 × batch 32）
- 格式：`User: <question> Let's think step by step...` → `<think>{GSM8K 全解}</think> #### <answer>`
- 结果：greedy 40.5%（200 题），但 **avg@4 17.5% < base 21.0%** → 数据没问题，是"SFT 学格式、不涨数学"

### GSM8K-calc SFT（`$SCRATCH/data/sft-gsm8k-calc`）
- **7,473 train / 256 eval**（eval 来自 test split，无泄漏）
- 从 GSM8K 的 `<<expr=val>>` 标记转换：**23,716/23,716 个纯算术标记全部通过一致性校验**（`safe_eval(marker) == rhs`），
  平均 **3.17 次 calc 调用/题**，最多 **9 次**
- 结构：`<think>... </think>` → `tool_call calc(expr)` → `{"result": ...}` → … → `#### answer`
- 结果：SFT 42.0%（262 题 test 子集），base 3.4% —— 数据本身是正确、可学的

---

## 2. 做对的地方

1. **完全离线、确定性生成**：无模型调用、无外部许可问题；同 seed 可复现。
2. **格式与模板一致**：v3 生成器在 11-10 `post-PR#20 template sync` 后更新；renderer 断言 `render(prefix)+generation` 是 `full` 的前缀，mask 只覆盖 assistant token；render 失败 0。
3. **数据质量校验**：GSM8K 标记全部纯算术且数值一致；tool-call 解析率 100%；长度上限 4096 且无超长。
4. **划分卫生（数据集内部）**：SFT v3 按 `question_id` hash 90/10 切分，train/eval **qid 重叠 0**；math/calc 的 eval 来自 test split，**train/test 无泄漏**。
5. **负样本**：工具报错重试、空结果换查询、测试失败再改、重复 read 被拒等，覆盖了"不要一错再错"的基本行为。
6. **训练量合理**：三个 SFT 都是 1 epoch（2.2k/7.5k 条），不存在过拟合或欠拟合的数据问题。

---

## 3. 需要修的问题

### ❌ 3.1 held-out 工具集被训练数据污染（最重要）

`build_heldout_tool_eval.py` 用**同一组生成器 + 新 seed（20261109）**造 120 题，但生成器的 payload 空间很小/离散，
新 seed 不能保证与训练 payload 不重叠。实测：

- 120 题有 **120 个唯一 question_id**（无重复任务）✅
- 但与 P1.5 v3 **train 集有 44/120 个 question_id 重叠（36.7%）**；其中 **39 个任务的首个 tool+args+answer 完全一致**
- 按类别：local_search 20、direct 13、stats 8、calc 4（train 重叠）
- 与 SFT eval split 只重叠 1 个（不影响训练，但说明生成器 payload 空间小）

**影响**：我们报告的 **98.9% (SFT) → 82.2% (RL) held-out 工具名准确率**：
- 在同一被污染集合上比较 SFT 与 RL 仍然有效（同题对照）；
- 但**不能叫"held-out 泛化"**——98.9% 里包含 37% 训练见过的任务。
- 公开报告里的"SFT generalizes to held-out samples"需要降级为"**在部分重叠的同分布集合上的对照**"。

**已修（2026-12-01）**：新 builder 改为**全新 payload 命名空间**（新数值范围/新 doc key/新路径/新事实），
并显式排除 SFT train+eval 的 question_id 与 question 文本；产出 **240 题（6 类各 40）**，manifest 记录
`disjointness: {qid_hits:0, question_hits:0}` 与 `chat_template_sha256`。旧 120 题 v1 保留但标记为污染集。
新基准：`$SCRATCH/data/heldout-tool-eval-v2/tasks.json`（并已复制进本 repo `data/heldout-tool-eval-v2/`）。

### ✅ 3.2 calc 轮次预算（**已更正：实际数据是 6，不是 3**）

复核实际数据文件 `$SCRATCH/data/gsm8k-calc/train.parquet` 的 `reward_spec`：**`max_turns=6`、`min_tool_calls=2`、`require_tool=True`**
（2026-12-01 实测，7473/7473 行一致）——不是 builder 默认值 3（数据是用 CLI 覆盖生成的）。评测脚本默认也是 **6**，
所以 **RL 数据与评测的轮次预算是一致的**。SFT 轨迹平均 3.17 次调用、最多 9 次；GSM8K train 中仅 **2.2%（166/7473）**
的题需要 >6 次调用，属于尾部小缺口，不是主要混淆因素。

**已做**：`build_gsm8k_calc.py` 默认从 3 改为 **6**，与新数据/评测对齐；旧的误判撤销。

### ⚠️ 3.3 合成任务窄 + 观测是模拟的

- 6 类任务的 payload 模板固定（calc 小数运算、config.json 固定键、doc-N 合成文档、合成 service.log）；
- 工具输出由 envs 计算/拼装，**没有真实文件系统、真实 shell、真实 pytest**；
- 负样本是脚本写死的失败模式，不是模型真实失败分布；
- G3 评测（258）是 SFT 的 **eval split**（同分布、同模板），只能测"是否学会协议"，不是外部 benchmark。

**修复（如果要提升外部效度）**：引入真实工具执行/真实仓库任务（Terminal-Bench Lite 类）、
用模型真实失败轨迹（如 RWKV-Agent-Lab 的 bad-cases）做负样本、增加任务模板/参数空间。

### ⚠️ 3.4 两个小问题

- System prompt 对非 calc 类别也写"需要算术就 call calc"，与 tools 不一致（建议按类别生成 system prompt）。
- 数据 manifest 没记录 **chat_template 的 hash/commit**；本次 v3 在模板同步后生成（git 时间线可证），但无法从数据文件本身验证。
  建议以后 manifest 写入 `chat_template.sha256` + tokenizer hash。

---

## 3.5 修复记录（2026-12-01）

| 问题 | 状态 |
|---|---|
| held-out v1 污染（44/120 qid 与 SFT train 重叠） | ✅ 已用全新命名空间重建 **v2：240 题 / 6 类 / 0 重叠**（manifest 自证） |
| calc `max_turns` 误判 | ✅ 复核实际数据为 6（非 3）；builder 默认改为 6；审计报告已更正 |
| 数据 manifest 缺 template hash | ✅ gen.py/heldout builder 已写入 `chat_template_sha256`；v2 manifest 含 `fcb74f2f…` |
| v1 held-out 数字（98.9% / 82.2%） | ⚠️ 只能在 v1 污染集上解释；**不能**作为泛化结论；SFT/RL checkpoint 已被 scratch 清理，暂无法重算 |

**v2 base 评测**（job 29910169，240 题，same template，greedy）：
- 总 tool-name **15.0%**；按类：calc **75.0%** / local_search 0% / stats 0% / file_edit 0% / code_task 0%
- arg_valid 100%；direct no-call **85%**；direct answer 60%
- 解读：base 只会"看到算术题就调 calc"；非 calc 工具类别全部不会选 → **v2 没有被 base 饱和，可作为干净基准**（SFT/RL 重训后应显著高于此）

> **运行环境异常修复**：scratch 上的 uv-python 运行时被破坏（`encodings` 缺失、prefix 指向 `/install`），
> 已从项目盘备份 `/projects/prjs1914/alchemy/rwkv-agentic/env/uv-python.tar.zst` 恢复到 scratch；
> 旧目录保留为 `uv-python.broken-20261201`。


## 3.6 EOS 监督审计（2026-12-02，重要更正）

> 触发：官方 12-02 Meetup 回顾中 Alic Li 提到其早期 Agent 数据 **5,887 条回复 EOS 监督比例 0%**；
> 我们据此复查了自己的 pretokenized 数据。

| 数据集 | train 行数 | 最后 token == eos | 最后 100 token 内含 eos |
|---|---:|---:|---:|
| **sft-gsm8k-math** | 7,473 | **0（0.0%）** | **0** |
| sft-gsm8k-math/eval | 256 | 0（0.0%） | 0 |
| sft-gsm8k-calc | 7,473 | 7,473（100%） | 100% |
| sft-p15-v3（工具） | 2,242 | 2,242（100%） | 100% |

- 样本末尾解码：`...#### 72✿` —— 没有 `<|endoftext|>`。
- 根因：`tools/build_gsm8k_math_sft.py` 只做 `tok.encode(..., add_special_tokens=False)`，**未 append eos**；
  而 `tools/gen_sft_traj/render.py` 与 calc 转换脚本都显式 append 并校验。
- 影响范围：**所有 GSM8K math-SFT**（G1l/G1m）→ 以它为起点的数学 RL（P2 math-SFT 臂、DAPO、SAO、G1m RL/PEFT）。
  评测靠 `####` 提取答案，所以指标没有直接暴露"不会停"，但 rollout 长度/终止行为已被污染。
- 修复（2026-12-02）：
  1. builder 末尾 append `eos_token_id`，`loss_mask[-1]=1`，并断言最后 token/mask；
  2. 重建 `data/sft-gsm8k-math-eos`：7,473/256 行，len p50 174、max 484，EOS 100%，template `fcb74f2f…`；
  3. 用新数据重跑 G1m math-SFT 234 步（job 30005840），随后重跑 DAPO/SAO 对照；
  4. stats 新增 `eos_token_id/eos_last_ratio/eos_mask_last_ratio`。
- **重跑结果（2026-12-02，单 seed）**：
  - EOS SFT avg@4 **17.00%**（旧 15.62%，+1.38pp, ns）；旧 SFT 生成 **20/20 stop**，新 SFT **19/20 stop**——旧模型并没有"不会停"。
  - EOS DAPO-100 均值 **20.47%**（旧 30.59%，**−10.12pp**，p=9.8e-14）；
  - EOS SAO-100 均值 **28.03%**（旧 23.09%，**+4.94pp**，p=2.1e-05）。
- 结论修正：**EOS 监督缺失是真实的数据规范缺陷，已修复；但行为影响不是"模型不会停"，且 RL 效果算法相关（DAPO 变差、SAO 变好）。旧结果不能被简单宣布作废，需按算法分别解读；单 seed 下还需要第二 seed 才能定论。**

## 4. 结论与建议

- **对已经完成实验的结论影响**：
  - ⚠️ **2026-12-02 更正**：DAPO/SAO/plain GSM8K 也**受 math-SFT 缺 EOS 监督的影响**（见 §3.6），旧结果需在修复后的 SFT 上重跑。
  - **多轮工具 SFT/RL 的"泛化"结论要降级**：held-out 被污染；P3/P3c 的负结果仍成立（SFT 与 RL 同题对照），
    但"RL 降低 held-out 工具选择"应表述为"在部分重叠的同分布集合上降低"。
- **下一步数据工作（如果继续做多轮）**：
  1. 重建**真正 disjoint** 的 held-out（排除 train qid + payload；增加 file_edit/code_task；至少 200 题）；
  2. 对齐 `max_turns`（数据/训练/评测一致）；
  3. 增加任务多样性 + 真实工具执行；
  4. 数据 manifest 记录 template/tokenizer hash。
- **成本**：纯 CPU，几小时内可完成（无需 GPU）。

## 5. 复现命令

```bash
# 统计
cat $SCRATCH/data/sft-p15-v3/stats.json
cat $SCRATCH/data/sft-gsm8k-math/stats.json
cat $SCRATCH/data/sft-gsm8k-calc/stats.json
# held-out 重叠检查
python tools/build_heldout_tool_eval.py  # 重建时需先加 exclude-train 逻辑
```
