# 2026-12-01 生态 delta 核验：组织收缩、G1m HF 化管线和 0.2.0a4 收敛

> 核验时间：2026-12-01 01:00–02:10 CET。GitHub API/atom、HF API、rwkv.cn API 回源。
> 对应问题："新基模/adapters 能否做实验 + 其它生态 repo 有无更新"。

## 1. 组织收缩：rwkv-rs 39 → 37

- `rwkv-rs/verl-rwkv`、`rwkv-rs/antidoom-rwkv` **均返回 404**（从组织移除或转私有）；
  搜索无公开迁移仓。
- 公开 RL 实现相应减少：可定位的还剩 `skyrl-rwkv`、`rwkv_lightning_cuda`（在线 RL）、
  `rwkv_lightning_grpo`、`No-22-Github/RWKV-RL-Search-R1`；此前的"7 处 RL 实现"口径需更新。
- 组织公开仓数量：**37**（2026-11-15 为 39）。

## 2. G1m 的 HF 化管线已经就位（transformers-rwkv 11-30）

`rwkv-rs/transformers-rwkv` 提交 `9e0ba1040b`："feat(rwkv): add preview weight source, flat base layout,
5GB bf16 sharding, and NAS archiving"，新增文件包括：

- `temp/rwkv_pth2st.py`（**pth → safetensors 转换器**）
- `temp/publish_rwkv7_weights.py`（发布/README 表格/分片索引）
- `.github/workflows/rwkv-weight-publisher-ci.yml`、`tests/models/rwkv/test_rwkv_weight_publisher.py`

能力：扫描 canonical G1 release **与 preview 检查点**（正则 `rwkv7?-g1(?P<generation>[a-z])[_-]preview(?P<step>\d+)-`）、
flat base 布局、5GB bf16 分片、NAS 归档。
→ **我们可以自行把 G1m 原始 `.pth` 转为 HF safetensors**；官方 `RWKV/rwkv7-g1m-*` 也可能随后出现
（截至核验时 RWKV 组织仍无 G1m）。

## 3. 依赖栈收敛到 FlashRWKV2 0.2.0a4 / SkyRL v0.5.0

- `skyrl-rwkv`：11-25 合并 **#9 sync SkyRL v0.5.0**；11-26 合并 **#10 upgrade FlashRWKV2 → 0.2.0a4**；
  仍有 1 个 open PR #7（同步 GRPO pool spill + DDP 训练优化）。
- `irwkv`：11-26 升 **0.2.0a4**；11-29 新增**批量 LightMTP（有界递归 state，默认关）**。
- `vllm-rwkv`：11-26 同步 a4（前次核验后无新 open PR）。
- `FlashRWKV2`：11-30 合并 **#36（RWKV-7S FP8 TimeMix/MoE 推理 kernels）**、
  **#37（RWKV-7S 训练 kernels）** —— 新变体 **RWKV-7S**，与 G1m（G1 数据版本）不是同一件事。
- 我们的 pin 仍是 **0.1.0a17**；若做新实验，需先升 0.2.0a4 并做 parity。

## 4. 其它仓库更新

| 仓库/项 | 更新 |
|---|---|
| `Alic-Li/rwkv_lightning_cuda` | 11-27 分层 VRAM/RAM prefix cache（推理 + 在线 RL）；11-30 HIP MI250 优化（仍**无 LICENSE**） |
| `No-22-Github/dsh-rwkv-plugin` | 11-28 v0.2.0（npm 发布；README 对齐 npm install / v0.2 默认） |
| `w1c2j3/rwkv-pi` | 11-30 RWKV Inspector、pure-rule KV working-set mode、stateId |
| `rwkv-agent-eval` | 3 个 Pi PR **仍 open（第 19 天）** |
| `rwkv.cn/news` | 仍无 11-26 Agent 专场回顾；最新仍为 11-19 预告 |
| HF `RWKV/rwkv7-g1m*` | **仍不存在**；G1m 只有原始 `.pth` |
| `rwkv-rs/transformers-rwkv` | 另：11-27 LightMTP 低显存图捕获修复（#31 合并链） |

## 5. 对"用 G1m + adapters 做新实验"的含义

1. **G1m-1.5B 实验现在可行**：转换器已公开（11-30），raw `.pth` 同架构同词表；先转 HF、跑零样本对照，
   再决定是否投入 SFT/RL。成本可控（~0.3–1k SBU）。
2. **7.2B agent 家族/DSH adapter 不宜作为训练起点**：它们是 Pi/DSH 协议下的 SFT/DAgger 成品，
   训练需改协议且 7.2B 全参 RL 在 2×A100 上不经济；更适合"推理侧参照/复现评测"，而 lightning 引擎无 LICENSE。
3. **数据侧可用**：31,346 轨迹 CC-BY-4.0、bad-cases Apache-2.0；比模型更适合我们（1.5B）做
   DAgger/工具接口实验，成本也低。
4. **栈升级是前置**：上游已统一 0.2.0a4；我们 a17 与上游差 3 个 alpha，做新实验前先在分支上 parity。

## 6. 引用

- transformers-rwkv 提交: https://github.com/rwkv-rs/transformers-rwkv/commit/9e0ba1040b
- skyrl-rwkv #9/#10: https://github.com/rwkv-rs/skyrl-rwkv/pulls
- FlashRWKV2 #36/#37: https://github.com/rwkv-rs/FlashRWKV2/pulls
- irwkv: https://github.com/rwkv-org/irwkv
- lightning: https://github.com/Alic-Li/rwkv_lightning_cuda
- dsh-rwkv-plugin: https://github.com/No-22-Github/dsh-rwkv-plugin
- rwkv-pi: https://github.com/w1c2j3/rwkv-pi
