# 2026-11-30 新权重：RWKV-7 G1m（1.5B / 2.9B / 7.2B，ctx65536）

> 调查时间：2026-11-30 23:00–23:55 CET。来源：HuggingFace API/raw、GitHub API、rwkv.cn API。
> 触发：Bo 在群里转发的三个 HF 链接（22:20 / 22:38 / 23:34）。

## 0. 一句话结论

**这是 RWKV-7 G1 系列的新数据版本 G1m 的原始 `.pth` 权重**：1.5B / 2.9B / 7.2B，**ctx65536**，
2026-11-30 21:08 / 21:20 / 21:40 UTC 上传到 `BlinkDL/rwkv7-g1`（commit message 均为 "new model"）。
**目前只有裸权重**：没有模型卡、没有 HF/transformers 格式仓、没有 13.3B、没有公开评测，RWKV-LM 代码也未更新。

## 1. 文件与上传时间（HF 实测）

| 文件 | 大小 | 上传（commit 时间 UTC） |
|---|---:|---|
| `rwkv7-g1m-1.5b-20261130-ctx65536.pth` | **3.06 GB** | 2026-11-30 21:08:17 |
| `rwkv7-g1m-2.9b-20261130-ctx65536.pth` | **5.90 GB** | 2026-11-30 21:20:33 |
| `rwkv7-g1m-7.2b-20261130-ctx65536.pth` | **14.40 GB** | 2026-11-30 21:40:05 |

（Bo 发消息时间 22:20 / 22:38 / 23:34 CET，基本对应上传后即时转发；7.2B 消息晚约 1 小时。）

仓库 `BlinkDL/rwkv7-g1` 当前全量 13 个文件：旧 G1b/G1d 4 个、**G1l 4 个（1.5B 3.06GB / 2.9B 5.90GB / 7.2B 14.40GB / 13.3B 26.54GB）**、**G1m 3 个**、以及 README/.gitattributes。

## 2. 与 G1l 的差异（目前能确认的部分）

| 维度 | G1l（2026-10-31） | G1m（2026-11-30） | 说明 |
|---|---|---|---|
| 数据版本 | g1l | **g1m** | G1 系列按数据版本递增（G1j→G1k→G1l→G1m） |
| 训练上下文 | ctx34304 | **ctx65536** | 文件名标注；约为 G1l 的 1.91× |
| 参数规模 | 1.5B / 2.9B / 7.2B / 13.3B | **1.5B / 2.9B / 7.2B** | 暂无 13.3B |
| 文件体积 | 3.06 / 5.90 / 14.40 / 26.54 GB | **3.06 / 5.90 / 14.40 GB** | 同规模体积**完全一致** → 同架构、同参数量、同为 bf16 存储 |
| 词表 | 65536 | 65536（README 明确 "Vocab = 65536 for all current models"） | 未变 |
| Tokenizer/模板 | G1l 模板 | 未见更新 | 需要等官方 |

**无法确认的**：新增数据构成、训练 token 数/epoch、上下文训练方式、评测分数、是否需要新 chat template。
Bo 只发了链接，没有配文字说明。

## 3. 官方渠道状态（均无公告）

| 渠道 | 状态 |
|---|---|
| `BlinkDL/rwkv7-g1` README | **未更新**（仍是 G1 "GooseOne" 通用说明，无 G1m 字样） |
| HF `RWKV/rwkv7-g1*` 组织仓 | **尚无 G1m**（最新仍是 2026-10-31 的 G1l 系列） |
| `BlinkDL/RWKV-LM` | 最近提交仍为 README 更新（最后 2026-11-04），**无代码变化** |
| `rwkv.cn/news` | 最新仍是 2026-11-19 的 Agent 专场预告，**无 G1m 公告** |
| UncheatableEval space | 最后更新 2026-11-29；**树中未发现 G1m 记录**（且没有 2026-11/12 数据目录）→ 评测未跑/未发 |
| 微信/媒体 | 未检索到 G1m 文章 |

## 4. 对我们的影响

1. **暂不切换基座**：我们实验已暂停，且现有全部结果（base/SFT/DAPO/SAO/P3）都在 **G1l-1.5B** 上；
   换基座会让所有对照失效。G1m-1.5B 更适合作为"下一轮实验"的候选。
2. **升级前置条件**（缺一不可）：
   - 官方 HF 格式导出（`RWKV/rwkv7-g1m-1.5b`）或我们自己用 RWKV-LM 转换；
   - chat template 更新（若 G1m 有变化）；
   - 用我们的评测脚本重新测 base/SFT 基线（G1m vs G1l 的公平对照）；
   - 适配我们 pin 的 `transformers-rwkv` / FlashRWKV2 / vLLM-RWKV（ctx65536 只需配置，通常兼容）。
3. **长上下文的意义**：ctx65536 对多轮工具/agent rollout 的上下文预算更友好；但我们当前任务（GSM8K 单轮、
   GSM8K-calc 多轮）离 34k 还很远，短期没有直接收益。
4. **跟踪动作**：等 README/模型卡更新、HF 组织仓出现 G1m、UncheatableEval 出分、以及 13.3B G1m。

## 5. 引用

- 1.5B: https://huggingface.co/BlinkDL/rwkv7-g1/blob/main/rwkv7-g1m-1.5b-20261130-ctx65536.pth
- 2.9B: https://huggingface.co/BlinkDL/rwkv7-g1/blob/main/rwkv7-g1m-2.9b-20261130-ctx65536.pth
- 7.2B: https://huggingface.co/BlinkDL/rwkv7-g1/blob/main/rwkv7-g1m-7.2b-20261130-ctx65536.pth
- 仓库: https://huggingface.co/BlinkDL/rwkv7-g1
- RWKV-LM: https://github.com/BlinkDL/RWKV-LM
- UncheatableEval: https://huggingface.co/spaces/Jellyfish042/UncheatableEval
