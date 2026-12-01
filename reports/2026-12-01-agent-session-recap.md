# 2026-12-01 官方回顾：RWKV Agent 专场（11-26 直播）

> 来源：微信公众号「RWKV元始智能」《【直播回顾】RWKV Agent专场》，2026-12-01 10:49 UTC 发布。
> rwkv.cn news API 尚未收录该回顾（最新仍为 11-19 预告）。
> 核验方式：文章全文抓取 + 对文中开源组件做 GitHub/HF 回源。

## 1. 三位嘉宾的核心数字

### 顾真牛｜Ai00-X：本地优先 + 远程补强
- RWKV-3B 边界：>16k 长文召回基本失效、复杂规划/多步工具链易跑偏、开放域知识不足；
  优势：O(1) 状态并发、私有离线、零边际成本。
- `rwkv-rsv`（Rust + Vulkan/CUDA）：2080 Ti 上 **B=1 83.8 tok/s → B=256 4,264 tok/s**。
- 五步链路：本地并行扇出（召回/解析/摘要）→ 固定预算上下文包 → 远程单次作答 → 本地并行回写。
- 实测：同组长文基线直接问答 **24 次中 7 次（29%）→ 摘要管线 24/24（100%）**；
  中文 4/12→12/12、英文 3/12→12/12、3k 5/12→12/12、12k 2/12→12/12、针位 15/50/85% 全部 8/8；
  平均延迟 2.0s→8.7s（3k≈5s、12k≈12s）。
- 声称沉淀四个开源组件：`rwkv-rsv`、`rwkv-router`、`rwkv-smart-context`、`rwkv-prompt-format`。

### Chase｜rwkv-pi：单卡 7.2B 从检索到执行
四个工程关口：
1. 砍掉自造多角色协议，**推理/训练逐字节同构**（共用渲染器/折叠器/C++ 分词器；每段回复末尾钉停）。
2. **9.6K 纪元状态账本**：上下文耗尽率 **58.3% → 0%**。
3. **行号锚点 edit v2**：传统 `edit(oldText,newText)` 报错率 **74.5%**；改为 150 行编号切片 + 首行锚点 + ±15 行滑窗 + AST 预检。
4. **多源预训练 + 同框架退火**：**89.4 亿 token** 多源轨迹；冻结底座后用 **992 道失败现场教师接力**的 DAgger 轨迹退火，错误步标 0% loss。

评测（内部/私有）：PB-200（200 题 / 487 轮）**严格原生总得分 9.04% → 25.54%（2.83×）**，满分通关率 4.6×；
Harbor 千题 **+~28pp**；严格原生 Pi 多轮得分率 9.21% → 25.54%。

### No.22｜DSH + 插件 + NoRA adapter
- 基于 G1L 7.2B + `rwkv_lightning_cuda`；`dsh-rwkv-plugin` + **289 MB NoRA r64 adapter**（RWKV7-DSH-7.2B-v0.1）。
- auto-fold：关折叠时 24k 上下文通过率趋近 0；开启后窗口压到 14.5k，同一权重 **33.2% → 36.4%**。
- **Hashline 在 RWKV 上失败**：随机哈希编辑回忆率 **0/64**；容错字符串替换 **62/62**（间隔 4,500 token），缩进容错+语法校验由插件承担。
- 两阶段训练：Cold-Start 持续预训练 **279→728**；NoRA SFT 退火 **→981**（PB-200 满分 2000）。
- 对比参照：
  - Qwen3.5-4B 1084 分，RWKV 达 **90%**；多文件编辑 419 vs 394（106%）、长文档检索 94%、Git 排障 86%
  - 短板：缺陷修复 77%、竞赛算法 45%；EditBench-zh 22.2% vs 26.9%（差 4.6pp）
  - 3,439 条轨迹经子 Agent 评级，淘汰 272 条；pass@8 显示 200 题中 145 题得分波动，best@4 1217 分。

## 2. 口径修正（重要）

1. **PB-200 百分比不能混用**：模型卡是 **980.83/2000 = 49.04%**；回顾中的 **9.04%→25.54%** 是"严格原生、按 487 轮"的**另一套口径**，不能与 49.04% 直接比较。
2. **279 / 728 / 981 的对应关系**：279=纯基模、728=Cold-Start、981=NoRA SFT 退火后（与 DSH 模型卡的 base 279.16 / stage1 728.33 / DSH 980.83 一致）。
3. **"四个开源组件"**：`cgisky1980/rwkv-rsv`（MIT，★4，push 2026-11-30）与 `cgisky1980/rwkv-router`（MIT，★4，push 2026-10-12）是公开仓库；
   `rwkv-smart-context`、`rwkv-prompt-format` **未找到独立公开仓**（可能为模块或未公开）。
4. 以上均为**内部/私有基准 + 单次结果**（Harbor 除外），训练路线是 **SFT + Cold-Start + DAgger/退火，不是 RLVR/GRPO**。

## 3. 对我们项目的含义

- 他们的 edit 失败率 74.5%、hashline 0/64、auto-fold 14.5k 等，与我们 P3 的结论一致：
  **工具接口 + 上下文管理 + 行为修正数据**比"答案级 RL"更关键；可作为我们下一轮多轮工具 SFT/DAgger 的参考。
- 但这是 **7.2B SFT/DAgger**，不能与我们 1.5B 的数学 RL 结果（G1l/G1m DAPO/SAO）直接比较；
  我们刚完成的 G1m 实验也表明新基模没有带来 GSM8K RL 增益。
- 评测口径提醒：以后引用 PB-200 时必须写清"总分/2000"还是"严格原生轮次%"，否则会误读为 49% vs 25%。

## 4. 引用

- 文章: https://mp.weixin.qq.com/s/YuHjPzrgFC-dIdzkgV8tIA
- rwkv-rsv: https://github.com/cgisky1980/rwkv-rsv
- rwkv-router: https://github.com/cgisky1980/rwkv-router
- rwkv-pi: https://github.com/w1c2j3/rwkv-pi
- dsh-rwkv-plugin: https://github.com/No-22-Github/dsh-rwkv-plugin
- DSH 模型卡: https://huggingface.co/RWKV-Agent-Lab/RWKV7-DSH-7.2B
