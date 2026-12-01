# RWKV 生态跟踪源清单（三层信息源 / 8 项信号 / 失真登记）

> 重建于 2026-11-05（基于 `内部交接 2026-11-05（未公开存档）` §11 线索 + 本日实测）。
> 用途：每轮复查按「三层 + 8 信号」走一遍，避免只看 rwkvos 目录造成系统性漏项。

## 一、三层信息源

### L1 一手事实源（必须回源核验，优先级最高）
| 源 | 地址 | 看什么 |
|---|---|---|
| rwkv-rs 组织 | https://github.com/orgs/rwkv-rs/repositories?type=all | 新仓库（**交接漏了 10+ 个**，见 `reports/eco/`）、各仓活跃度 |
| skyrl-rwkv | https://github.com/rwkv-rs/skyrl-rwkv | RL 训练基座：分支/提交/lau ncher/多轮配置 |
| vllm-rwkv | https://github.com/rwkv-rs/vllm-rwkv | skyrl 绑定 pin 的上游；commit 活跃度 |
| wkvm | https://github.com/xiaol/wkvm | state slot 原语；LICENSE（缺失中）；最后提交 2026-08-02 |
| RWKV-Megatron | https://github.com/TimeMobius/RWKV-Megatron | 默认分支 `muon`；`codex/qwen-rwkv28b-distill`（28B 线索） |
| RWKV-PEFT | https://github.com/Joluck/RWKV-PEFT | 官方 PEFT（LoRA/MiSS/State/MTP） |
| RWKV-LM-RLHF | https://github.com/OpenMOSE/RWKV-LM-RLHF | DPO/ORPO/SIMPO/WPO/GRPO（2025-07 后停） |
| FlashRWKV2 | https://github.com/rwkv-rs/FlashRWKV2 | **已从 BlinkDL/ 迁至 rwkv-rs/**，MIT；kernel 层 |
| 官方文档/教程 | https://www.rwkv.cn/tutorials/ | 官方口径（有无 agent/RL 新内容） |
| 官方 HF 模型 | https://huggingface.co/RWKV | 新权重（G1 系列 / 是否出现 agent 后训练权重） |

### L2 社区目录（线索索引，不能当事实）
| 源 | 地址 | 备注 |
|---|---|---|
| Agent 目录 | https://agent.objects.rwkvos.com/zh | 46 条；数据质量问题见交接 §1.4 |
| 生态目录 | https://agent.objects.rwkvos.com/zh/resources | 187 条 |
| Awesome-RWKV | https://github.com/RWKV-Vibe/Awesome-RWKV | 169 条，广谱 |

### L3 二手/成绩源（结论唯一出处，需标注日期）
| 源 | 地址 | 备注 |
|---|---|---|
| Scarlet Wolf 博客 | https://scarletwolf.ai/blog/rwkv-state-tuning-parite-qwen / https://scarletwolf.ai/blog/rwkv-mur-des-60 | 唯一有可复现 agent 成绩的公开来源 |
| toolcaller-bench | https://codeberg.org/scarletwolf_ai/rwkv-toolcaller-bench | 82 题 × 231 工具；Apache-2.0 |
| 官方公众号「RWKV元始智能」 | 微信 | 研讨会/路线图口径（2026-10-26 第四期） |

## 二、8 项信号（每轮必查，出现即记 delta）

1. **skyrl-rwkv 仓库**：新分支 / 提交频率 / `max_turns` 是否被设置 / `skyrl-agent` 是否接 RWKV / TLPO 是否合入。
2. **vllm-rwkv**：提交活跃度；skyrl 的 pin 是否前移或改回公开版本。
3. **wkvm**：LICENSE 是否补上；RWKV-7 durable-state 路径是否出现 benchmark/成绩；chat API 是否补 tools/logprobs/stop。
4. **Helicopter / scoreboard**：`rwkv-rs/Helicopter` 是否出现（当前 404）；是否以别的名字存在（`browsecomp-plus-eval`、`feat/heli-r00-training-eval` 等）。
5. **RWKV-Megatron**：`codex/qwen-rwkv28b-distill` 是否有真实 28B 训练证据（配置/脚本/日志/权重）。
6. **评测成绩**：toolcaller-bench / τ-bench / BFCL / AgentBench / BrowseComp 是否出现新的 RWKV 数字（尤其多步类别）。
   - **2026-11-07 已触发**：`rwkv-org/rwkv-agent-eval` 发布 1019 题公开成绩（7.2B + NoRA SFT：30.9%→52.8%，+21.9±3.2pp；报告 `docs/reports/attribution-20261107.md`）。
   - 后续跟踪：是否出现 **RL（非 SFT）** 阶段成绩；是否补 LICENSE/可下载 adapter；是否出现标准 benchmark（τ-bench/BFCL/BrowseComp-Plus）数字。
   - **2026-11-07 资产盘点**：评测代码/题源（~600 自造题 + ~600 网页存档）/归因报告/327 题 JSONL 公开；`build/` 与 `runs/` 被 gitignore；训练数据仅 `bank/mix-domains.json` 行数统计（4677 行 / 30 领域）、管线不存在、adapter 无 HF 权重；**两仓库均无 LICENSE**（all rights reserved，只能读/本地跑）。
7. **官方口径**：rwkv.cn / 公众号是否把 agentic RL 写进路线图；是否发布 agent 相关权重/工具。
8. **Agent 目录**：46/187 条目的增删、新增 project、许可证与活跃度变化。

12.5 **harness 语义与许可证（2026-11-07 新增）**：`dsh-rwkv-plugin` 的重复调用门是否再改；
   其 **MIT** 许可证（已补）与 `rwkv-agent-eval`（仍无 LICENSE）的许可差；Megatron-Bridge 的 RWKV7 训练是否继续演进。
12. **state-native agent runtime（社区）**：`123123213weqw/rwkv-agent` 是否有新提交/新基准数字；是否出现与
    skyrl/vllm/irwkv 的集成；`x-harness-rs` 是否支持 RWKV 后端。重点看 README 的 state-memory 数字
    （32.5 MiB/state；31 会话 0.98 GiB@24GB）是否被官方/第三方复现或引用。

## 三、失真登记（已知坑，别重复踩）

| 类型 | 案例 | 处理 |
|---|---|---|
| 目录标错许可 | `123123213weqw/rwkv-agent` 目录 MIT 实为 AGPL-3.0 | 关键决策前回源读 LICENSE |
| 描述与主体不符 | `123123213weqw/rwkv-agent` 的 GitHub description 写 retrieval/benchmarks，README 主体实为 **state-native Agent runtime** | 以 README + 代码结构为准，description 不可信 |
| 目录未标归档 | `1cyberlangke1/rwkv-jev-like` 已 archived | 查 `archived` / 最后推送 |
| 名不副实 | `xiaol/WuNeng` 零行 RWKV 代码；`Ai00-X/ai00_server` 无 agent 能力 | 读代码再下结论 |
| 仓库迁移 | `FlashRWKV2` 从 BlinkDL/ 迁到 rwkv-rs/（2026-11-05 实测 BlinkDL 路径 404） | 用 org 清单校准 owner |
| 分支名记错 | 交接写 `codex/rwkv28b-distill`，实为 `codex/qwen-rwkv28b-distill` | 用 `git ls-remote --heads` 为准 |
| GitHub size 失真 | `RWKV-LH` GitHub size 含已清理历史（948MB vs 发布树 5.2MB） | 以 clone 后实际为准 |
| API 配额 | 未认证 60/h，全队共享 | 优先 ls-remote / atom / raw；API 仅必要时 |

## 四、每轮复查命令

```bash
cd ~/AlchemyRepos/RWKV-AgenticLearning
bash tracking/check.sh                 # 全量快照 → tracking/runs/<ts>.md
bash tracking/check.sh --diff          # 与上一轮对比，只打印变化
```

脚本零 GitHub API 调用：用 `git ls-remote`（HEAD/分支）、`commits/<branch>.atom`（最后提交时间）、`raw.githubusercontent.com`（LICENSE 探测）。

## 五、2026-11-06 新增（v8/ROSA 前沿 + 活跃度分层）

### 新信息源
| 源 | 地址 | 看什么 |
|---|---|---|
| RWKV-v8 README | https://github.com/BlinkDL/RWKV-LM/tree/main/RWKV-v8 | 官方 ROSA 说明 + 社区 ROSA 项目列表（8 个） |
| helicopter | https://github.com/w1c2j3/helicopter | 5 条 agent 管线 / 24 benchmark / 27 EvalScope 数据集；**无许可证、2026-08-10 停更、零公开分数** |
| rwkv_lightning_cuda | https://github.com/Alic-Li/rwkv_lightning_cuda | 官方教程推荐推理引擎；含 No-22 与 **Claude** 的提交 |
| ROSA 社区项目 | zyaaa-ux/ROSA-Tuning(MIT) · wjie98/rosa_soft(MIT) · johanwind/wind_rosa(MIT) · xiaoiecc/qkv-rosa-fast-exact-backward(MIT) · Juste-Leo2/ROSA-GPU-RWKV8(Apache) · x-0D/RASP(无) · KakaruHayate/RWKV8-ROSA-FPGA(无) · aabbdev/rosa(无) | 活跃度、许可证、是否出现 serving/RL 集成 |

### 第 9–11 项信号（追加）
9. **v8/ROSA**：官方是否发布 v8 HF 权重、主流 serving 是否支持 ROSA、BlinkDL 是否把 v8 设为主线。
10. **helicopter/scoreboard**：是否首次公开分数、是否补 LICENSE、是否恢复提交。
11. **AI 共同开发**：`Claude` 等 AI 作者提交是否出现在 RL/训练关键路径（影响数值可信度评估）。

### 活跃度分层（2026-11-06 快照）
- A 层（近 30 天）：Alic-Li、josStorer、Cai-z-us、No-22、HaloWang、Joluck、w1c2j3、xiaoiecc
- B 层（近半年）：wjie98、shiroko98、MollySophia、cryscan、顾真牛、johanwind
- C 层（已停更）：zhiyuan1i、yzhangcs、Blealtan、RyanLuohaha、w-zz-w-zz-w
- 结论：v7 引擎侧退潮；v8/ROSA 最活跃；v7 的 agent/RL 层靠少数单点维持 → 依赖必须 pin + 本地镜像。

## 六、2026-11-06 新增：官方项目目录（rwkv.cn）

| 项 | 内容 |
|---|---|
| 页面 | https://www.rwkv.cn/eco/projects |
| 数据 API | `https://www.rwkv.cn/eco/projects.json`（页面客户端 `fetch("/api/projects")` 同数据） |
| 规模 | **95 项**，`lastUpdated=2026-10-19`；8 个类别（推理 27 / 多模态 26 / 其他 13 / 训练 12 / Agent 7 / 聊天 API 5 / 基准 3 / 分词器 2） |
| 本地快照 | `data/rwkv-cn-eco-projects-2026-11-06.tsv` |
| 刷新命令 | `curl -s https://www.rwkv.cn/eco/projects.json \| python3 -c "import json,sys;d=json.load(sys.stdin);print(d['count'],d['lastUpdated'])"` |
| ⚠️ 坑 | **目录 `repo_updated_at` 不可信**（如 `RWKV/RWKV-infctx-trainer` 目录 2026-09-04，实际最后提交 2024-04-25）→ 活跃度必须用 `commits.atom` 实测；目录只作索引 |
| 官方 org | 除 `BlinkDL/RWKV-LM` 外还有 `RWKV/` org（如 `RWKV/RWKV-infctx-trainer`），加入跟踪源 |

### 第 12 项信号（追加）：`irwkv`（原生 RWKV-7 服务框架）
- 正式仓 https://github.com/rwkv-org/irwkv （Apache-2.0；13 commits；main 2026-11-02）
- 镜像 https://github.com/w1c2j3/irwkv （Chase 的 `chase/rwkv-state-continuation` / `prefix-cache` / `context-compaction` 分支）
- 看什么：state 续接 / prefix cache / tool calling / top-k logprobs / RL weight-update 接口是否稳定，
  以及是否与 skyrl-rwkv 集成（同源团队，可能性存在）。
- 归属注意：**irwkv 由张恺之（Cai-z-us）主导**，不是 Chase 独写；Chase 的贡献在分支。

### 第 13 项信号（追加）：agent 评测与 DSH 集成
- `rwkv-org/rwkv-agent-eval`（2026-11-04 建，当天仍在提交；**无 LICENSE**；Harbor + Docker task 格式；
  自有题 3 个；引用私有 `rwkv-agent-pipeline` 的 `mix-20261106`；依赖未发布 DSH commit `dsh-8bd07339`）
- `No-22-Github/dsh-rwkv-plugin`（**无 LICENSE**；把 RWKV-7 注册为 DSH 模型提供方；8 工具 + XML 信封；
  后端 rwkv_lightning CUDA + iRWKV 续写接口）
- 看什么：① 是否首次公开 agent 分数；② 是否补 LICENSE；③ `rwkv-agent-pipeline` 是否公开；
  ④ 是否支持 apptainer/HPC；⑤ DSH 版本是否改为可通过 npm 安装的正式版。

## 2026-11-09 核验：`Alic-Li/rwkv_lightning_cuda` 在线 RL server（此前严重低估）

**核验方式**：`web_fetch` 拉取仓库页与 `docs/online-rl.zh-CN.md`（HTTP 200），根 `LICENSE` 返回 404。

**实证能力（文档原文可查）**
- 三个常驻 HTTP 在线 RL server：`rwkv_miss_tune_server`（训 MiSS 的 D，冻结初始 State）、`rwkv_state_tune_server`（训初始 time_state，冻结 Adapter）、`rwkv_nora_tune_server`（训 NoRA A/B）
- `--keep-versions 2` 策略版本快照；actor 与 learner 共享同一 BF16 backbone
- 客户端 `--algorithm grpo|dr_grpo`：GRPO 除 std；Dr.GRPO 不除 std、把服务端 1/N 换成常数 1/(G·max_tokens·turns)
- token 级 `loss_mask`（prompt/观察=0、生成=1，首 token 无前驱不计 loss）；`/v1/logprobs` 教师强制 + 启动策略作为永久 reference（KL 折进 Advantage，k1）
- CPU 前缀缓存：共享 Radix Trie + LRU，缓存完整 WKV State/shift/next-token logits；多轮只 prefill 新增 token
- `/v1/completions` 合批解码；stop 默认 `["</tool_call>", "</answer>", "\n\nUser:"]`
- `policy_version` 同时约束 completions 与 train；`/v1/publish` 以 `expected_step` 做 CAS
- **temperature 后采样策略的 FP32 logprob**；无 top-k/top-p/greedy（避免截断采样与 CE 不一致）——文档明确"若以后加入截断采样，训练端需同时按相同截断计算 CE 和 logprob"
- **限制**：纯 on-policy REINFORCE，无 PPO clipping/内置 KL；单 GPU worker、请求串行；**PEFT-only**（MiSS/State/NoRA，无全参）；C++/CUDA，无 PyTorch
- 多轮工具：文档给 Python 客户端骨架（token-id 历史拼接、观察单独 tokenize、turns 拼接），**server 本身不执行工具**

**结论**：此前"没有 agentic RL 基建"的判断被推翻（基建 2026-10-23 起已存在，但**无 LICENSE**）。
仍成立：**没有公开的多轮 RL 训练结果**；我们的公开空白 = ①多轮 RL 结果 ②许可证干净的可复现 recipe。
参考：[repo](https://github.com/Alic-Li/rwkv_lightning_cuda) / [online-rl docs](https://github.com/Alic-Li/rwkv_lightning_cuda/blob/main/docs/online-rl.zh-CN.md)

## 2026-11-09 10:20 复查（日检 2 条变化；周检 8 项信号仍全部未触发）

**核验方式**：GitHub API（PR #22）、仓库页（404）。

1. ✅ `Alic-Li/rwkv_lightning_cuda` **PR #22 已合并**（2026-11-09T00:38:55Z，merge `cab5d84`，+4786/−775，88 文件）：
   `perf(adapter): 恢复 MiSS/NoRA 请求级热切换，不同 adapter 合批解码`（No-22 提交，Alic-Li 合并；No-22 的 fork 仓无 LICENSE，主仓 `license: null` 依旧无许可证）
   - 关键：不同 adapter/基模请求**合在同一解码批次**（5 个 NoRA 各 100 请求：408→1628 tok/s，纯基模 1761）；冷切换不阻塞（1.6s→45ms）→ **异步 RL 的多策略版本同批 rollout 使能件**
2. ⚠️ `w1c2j3/rwkv-pi` 已 **404（转私有/删除）**——11-08 建仓当天推送、次日收回；再次印证"公开仓只放代码、数据/轨迹/报告私有"的模式
3. 周检 8 项（标准 agent benchmark 分数、skyrl-rwkv 多轮工具、28B 文档化训练、wkvm LICENSE、多轮 SFT 进官方 PEFT、G1 进 OpenMOSE、TLPO 进 skyrl-rwkv、v8 新代际）**全部未触发**
4. 待核实（第三方周检报告提及）：`RWKV-v8/` ROSA 实验文件最晚 2026-02-22（停滞 8 个月）——本轮未独立核验，按待验证信号跟踪

**对我们的含义**：外部 RL 基建在快速迭代（合批 adapter、异步），但**仍无公开多轮 RL 结果**；我们的公开空白判断不变，且 license-clean 的可复现结果更有价值。

## 六、2026-11-12 补充：open PR 检查（此前盲区）

`git ls-remote` / `commits.atom` 只看默认分支 HEAD，**看不到 open PR**。2026-11-12 的实质变化有 3 条在
仅 open 的 PR 里（`rwkv-agent-eval` #1/#2/#3）。此后每轮除 SHA 外，必须查以下仓库的 open PR 列表：

- `rwkv-org/rwkv-agent-eval`（评测/harness 变化最先出现在 PR）
- `Alic-Li/rwkv_lightning_cuda`（训练/服务性能修复）
- `rwkv-org/irwkv`（推理服务能力）
- `rwkv-rs/Megatrwkv-Bridge`、`rwkv-rs/transformers-rwkv`（导出/模板）

API 有限流风险（未认证 60/h）；优先 `GET /repos/<owner>/<repo>/pulls?state=open`，限流时用 raw/
网页列表替代并在记录里标注"未回源"。
### 2026-11-15 失真/迁移登记（追加）
- **仓库更名**：`rwkv-rs/torchtitan-rwkv` → `rwkv-rs/torchtitan-rwkv-old`（原地址 404）；TorchTitan 路线退役，
  规模化训练看 `Megatrwkv-Bridge`。
- **量化版本混淆**：`rwkv_lightning_cuda` 2026-11-14 `323de53` 收敛到 W8A16 + SB6 W4/W6（SB6 = 256 权重超块 /
  8 组 / 6-bit scale+offset + 共享 FP16 基准）。此前 11-11 的 58.7 评测用的是 **11-09 build**，不含 SB6；
  跨版本比较 agent 分数时必须记录量化方案与精度守护指标。
- org 全量仓清单已补齐到 39 个（见 `repos.txt` 末尾 2026-11-15 段）。
### 2026-11-17 失真登记（追加）
- **XHarness 改名不可核实**：`123213213weqw` 用户页、`x-harness-rs`、`XHarness` 三个公开 URL 均 404
  （GitHub 对照仓 200）；若只是改名应 301。跟踪文件保留旧名并标"不可见/未核实"，不采纳"★16/中文 UI 提交"描述。
- **vLLM issue 归属**：#68081 确为 `123213213weqw` 提交；#49497/#36010/#36077 作者分别为
  Dhruv235/NilsHellwig/yufangbo，页面中无该用户痕迹 → 不能合并陈述为"他的 issue"。
- **open PR ≠ 已合并**：w1c2j3 的 lightning #25/#26、irwkv #21 均为 open；性能收益需等合并后的基准。
- **PR 关闭但内容已合入**：plugin #3 关闭未 merge，但同日 commit 已把 tolerant-edit 合入 main（默认仍 line-edit）。
### 2026-11-18 失真/迁移登记（追加）
- **许可缺口**：`rwkv-rs/any2rwkv` 无 LICENSE（API `null`）——外部 PR #2 已合入，但代码不可复用，只能引用/设计参考。
- **路径更正**：any2rwkv 的评审规范是 `.github/PR_REVIEW.md`（不是 `.agents/docs/pr-review.md`）。
- **版本状态**：FlashRWKV2 "0.2.0a1 迁移"目前是 4 仓 9 个 **open PR**，最新 release 仍 `v0.1.0a19`（2026-11-11）。
- **PR 计数**：irwkv open=8（Cai-z-us 4 / w1c2j3 3 / 社区 1），非日检的 5+2+1。
- **精度分层**：irwkv #25 让 serving WKV state 默认 FP16，但 rollout 指令显式可回 FP32；跨版本对比分数时必须记录 state dtype。
### 2026-11-20 官方口径更新（追加）
- **官方首次办 RWKV Agent 专场**（2026-11-26 19:30，rwkv.cn news #23423445）：三位嘉宾被官方称为 **"RWKV 算法专家"**：
  顾真牛（混合推理 Ai00-X）、chase（Pi 执行路线）、No.22（DSH 训练/推理/评测闭环）。
  公告导语第一次把 **DeepSeek Harness** 写进 Agent 实践主线。
- **身份口径**：官方称谓已确认；但公告**未给出 GitHub 账号映射**，`cgisky1980`/`w1c2j3`/`No-22-Github`
  的对应用**推断**标注，不要写成官方事实。
- **数字口径**：只有相对数字（3×+、数倍、58/94/103、省 84–92% token），**无绝对分数/标准 benchmark**。
- **新仓**：`cgisky1980/rwkv-rsv`（MIT，Rust+Vulkan RWKV-7 推理运行时，★4）——license-clean，可作公开复现参考。
- **FlashRWKV2 0.2.0a1** 已发 PyPI（2026-11-19T20:42Z）；四个仓库 open PR 全部清零；
  serving 默认 FP16 state，但训练/rollout/eval 用 FP32 state 复现 logprobs。
### 2026-11-20 漏库审计登记（追加）
- **Helicopter 修正**：`w1c2j3/helicopter` 404，但社区 fork **`Big-dreamer-creator/helicopter` 公开存在**
  （★0，无 LICENSE，2026-07-09 建，pushed 2026-08-10；infer/takeoff/install 框架，**无公开榜单数据**）。
  旧结论"Helicopter 公开不存在"应改为"框架 fork 存在，scoreboard 数据未发布"。
- **唯一公开 agent 绝对分**：`No-22-Github/rwkv-harbor-scratch` 的 Terminal-Bench 2.0 结果
  **hello-world 1/1 / easy 0/4 / sample 0/8（有效 8/10）**；7.2B g1k + lightning W7900 + x86 模拟，不可直接外推。
- **唯一公开 agentic RL 数字**：`No-22-Github/RWKV-RL-Search-R1` 最好 **0.407**（目标 0.45 未达）。
- **未核实说法**：Big-dreamer lm-eval fork 的"16 个 EvalScope coding 迁移"（树中未见）；llm-compressor-rwkv 的
  "8000 行 NVFP4 + RWKV 保护清单"（只确认 fork + nvfp4 文档 + 08-02 后停更）；`123213213weqw` 账号 404。
- **许可**：harbor-scratch / RL-Search-R1 / rwkv-skills / helicopter / rwkv-cc 无 LICENSE（只引用）；
  rwkv_lightning_grpo / xdna / Mini_RWKV_7 / DeepEmbed / QueQiao / AUTODECO / Albatross 为 Apache-2.0。
### 2026-11-23 周检登记（追加）
- **8 项信号全未新增触发**：skyrl-rwkv env_class 仅 gsm8k/ultradata/aime、TLPO 0 命中；wkvm ★359 无 LICENSE（push 09-10）；
  Joluck/RWKV-PEFT（→ JL-er）停在 2026-10-22；OpenMOSE 58 模型无 G1；RWKV-LM 仅 README 更新。
- **清单外的关键变化**：lightning #27 合并（多轮 end_target:0 + 弹性多机 NCCL DP；#26 被取代）；
  rwkv-rsv 深度循环 post-hoc No-Go（PPL +14.0% 起；state 6,488,064B 与 L 无关）。
- **信号框架重构**：从"以 skyrl-rwkv 为唯一入口"改为**七条独立线**：算法/框架、引擎/在线 RL、state-only RL、
  agentic RL（Search-R1）、评测/榜单（skills/harbor/browsecomp）、数据/训练基础设施、推理/部署。
  今后任何"官方 RL 进展"判断必须七线并查，禁止只看 skyrl-rwkv。
- **口径**：end_target 修的是"标签侧"（EOS/state 污染），不等于多轮工具 RL 的 advantage 方案；
  我们的 P3 负结果仍是公开多轮工具 RL 的唯一证据。
### 2026-11-28 新模型调查登记（RWKV-Agent-Lab）
- HF 组织 `RWKV-Agent-Lab`（"RWKV Agent Lab"，**isVerified=false**，4 members / 2 models / 2 datasets）：
  - `RWKV7-Agent-7.2B-OpenSource`（Apache-2.0）：4×14.4GB BF16（Agent v0.1 / Pi Anneal v0.1 / Pi v0.1-final / **Pi v0.2=Line-Edit v2+DAgger**）+ 2×7.69GB W8A16 + engine v1.8.15 zip + 一键部署；整包 ≈76GB
  - `RWKV7-DSH-7.2B`（Apache-2.0）：302MB NoRA r64 adapter（对 g1l-7.2b-20261031 提取，98.71% SVD energy）；含评测：
    私有 PB-20261120-200-Coding 13.96%→36.42%→**49.04%**（base→stage1→DSH，3.51×）；公开 Harbor：HumanEvalFix 48.78%、
    EditBench-zh 22.22%、EditBench en 17.59%、QuixBugs 5.0%、Aider Polyglot 4.44%
  - slide 上的三个单仓（RWKV7-Agent-7.2B / Pi-7.2B-Anneal / Pi-7.2B）**均 401（私有/gated）**，权重经 bundle 公开
  - 数据集：`rwkv-pi-cot-trajectories-20261117`（31,346 条，CC-BY-4.0）、`rwkv-pi-bad-cases-20261118`（100 条，Apache-2.0）
- `w1c2j3/rwkv-pi`：**无 LICENSE**，TypeScript，code-only（私有数据/评测不进仓）；v0.2 于 11-27 成为默认（line-edit）。
- **口径**：这是 7.2B 的 **SFT/anneal/DAgger** 家族，**不是 RL**；"3×+"来自私有 DSH benchmark，公开绝对分仍低
  （Aider 4.44%、QuixBugs 5.00%），不能当作公开可复现结论。
### 2026-11-30 G1m 权重登记（追加）
- `BlinkDL/rwkv7-g1` 于 **2026-11-30 21:08/21:20/21:40 UTC** 上传 3 个 **G1m** 原始 `.pth`：
  `rwkv7-g1m-{1.5b,2.9b,7.2b}-20261130-ctx65536.pth`（3.06 / 5.90 / 14.40 GB，与 G1l 同规模体积一致 → 同架构 bf16）。
- **上下文 65536**（G1l 为 34304，G1k 为 25600）；**暂无 13.3B**；README/模型卡/HF 组织仓/评测均未更新，
  RWKV-LM 代码无变化，rwkv.cn 无公告；UncheatableEval 未见 G1m 记录。
- 判断：这是**新数据版本 G1m 的裸权重首发**；细节待官方模型卡/评测。我们继续以 G1l-1.5B 为基线，不切换。
### 2026-12-01 RWKV-Agent-Lab 数据集/组织核验（追加）
- HF org `RWKV-Agent-Lab` **4 members**：`chaoliangUNSW`(chaoliang yan)、`chase-jay`(Chase jay_01)、`Alic-Li`、`No-22`；
  **无 GitHub org**（404）；2 models + 2 datasets + 0 spaces；isVerified=false。仅 No-22 机构（合肥财经职业学院）可公开核实。
- 数据集：`rwkv-pi-cot-trajectories-20261117` 31,346 条（29,143/2,203；O2 19,353+T3 8,524+T1 1,094+T2 2,375），
  CC BY 4.0；record_id=SHA256、provenance_json、0 精确重复、无 split 重叠、end_target=0 不插 token；
  开源成分 Open-SWE 18,480（revision 钉死）+ SI2CA 873。
- `rwkv-pi-bad-cases-20261118`：100 例（3,425 非能力失败/37 次评测）+ Top-7 失败分类（30.5/24.3/16.0/14.7/4.8/4.9/3.0%），
  Apache-2.0；992 工作区修复队列（all-own 992 / tcv3 575 / ds5k 417）+ 9.6K epoch State Ledger 配置。
- **更正**：外部"零评测分数"说法错误——DSH 模型卡有私有 PB-20261120-200-Coding（13.96→36.42→49.04%）
  与 5 个公开 Harbor 分（HumanEvalFix 48.78%、EditBench-zh 22.22%、EditBench en 17.59%、QuixBugs 5.0%、Aider 4.44%）；
  缺的是 Pi v0.2 分与 GSM8K/TB/SWE/BFCL。
- **修正**：OpenSource bundle 实际 6 个权重文件（4 BF16 + 2 W8A16）；`DSH-Anneal-*.pth` 仅谱系图提及，
  尚未上传；DSH 仓只有 r64 adapter（302.2 MB≈288 MiB）。
### 2026-12-01 生态 delta（追加）
- **组织收缩**：`rwkv-rs/verl-rwkv`、`rwkv-rs/antidoom-rwkv` 均 **404**（从 org 移除/私有）；org 公开仓 39→**37**。
  公开 RL 实现相应减少（skyrl-rwkv / lightning 在线 RL / lightning_grpo / Search-R1 仍可定位）。
- **G1m HF 化铺路**：`transformers-rwkv` 11-30 提交加入**预览权重发布管线**：
  `temp/rwkv_pth2st.py`、`temp/publish_rwkv7_weights.py`、flat base layout、5GB bf16 分片、NAS 归档 + CI；
  意味着 raw G1m `.pth` 可自行转 safetensors，官方 `RWKV/rwkv7-g1m-*` 也可能很快出现。
- **栈版本**：skyrl-rwkv 11-26 升级 **FlashRWKV2 0.2.0a4** 并同步 SkyRL v0.5.0；irwkv 11-26 同步 a4；
  FlashRWKV2 11-30 #36/#37 增加 **RWKV-7S FP8 TimeMix/MoE + 训练 kernels**（新变体，非 G1m）。
- 其他：lightning 11-27 分层 prefix cache、11-30 HIP MI250；dsh-rwkv-plugin v0.2.0（11-28，npm）；
  rwkv-pi 11-30 RWKV Inspector/pure-rule KV working-set/stateId；eval 3 Pi PR 仍 open（19 天）。
### 2026-12-01 官方 Agent 专场回顾（追加）
- 官方公众号发布《【直播回顾】RWKV Agent专场》（2026-12-01 10:49 UTC；rwkv.cn 尚未收录）：
  - 顾真牛：rwkv-rsv 2080Ti B=1 83.8→B=256 4,264 tok/s；长文基线 29%→摘要管线 100%；延迟 2.0→8.7s；
    声称四个组件：rwkv-rsv / rwkv-router（公开 MIT）/ rwkv-smart-context / rwkv-prompt-format（后两者未找到公开仓）。
  - Chase（w1c2j3）：rwkv-pi；9.6K 纪元账本把上下文耗尽 58.3%→0；edit v2 把 74.5% 报错率降下来；
    89.4 亿 token 多源预训练 + 992 道失败现场 DAgger；PB-200 严格原生 9.04%→25.54%。
  - No.22：DSH 插件 + 289MB NoRA r64；auto-fold 33.2%→36.4%；hashline 0/64 vs 容错替换 62/62；
    Cold-Start 279→728、NoRA SFT→981（PB-200/2000）；Qwen3.5-4B 1084 的 90%。
- **口径注意**：PB-200 的 980.83/2000=49.04% 与回顾的 9.04→25.54% 是不同评分口径，不可混用；279/728/981 分别为 base/Cold-Start/NoRA-SFT。
- **数**：以上为内部基准/单次结果；训练为 SFT+DAgger，不是 RL。
