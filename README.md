<div align="center">

# report-to-human

**面向中文用户的 4 层 AI 汇报协议与工具归档**

![Status](https://img.shields.io/badge/status-archived%20(2026--12)-8a8a8a?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)

</div>

> [!WARNING]
> **已放弃维护（Archived · 2026-12）**
>
> 这套范式在 **2026 年暑假** 很有意义：当时模型默认输出冗长、满篇套话，用外部 skill 约束写作纪律、配统一 HTML 模板确实能明显拉开可读性。
>
> 到 **2026 年 12 月**，这套 skill 已经没有必要了：模型变得越来越固执，**GPT-6.2** 基本无法靠外部 skill 矫正文风；而 **Gemini** 本来就很会说人话，加上宿主原生交互式可视化已经够用，再套一层固定 HTML 模板和自检脚本反而冗余。
>
> 本仓库作为历史快照保留。除 `report-to-human` 协议本身外，里面通用的 RL 训练画图与思维链抽查脚本（`plot_run_metrics.py`、`gen_cot_one.py`、`ctrl_think_vs_direct.py`），以及 `research-skills`、`blog-deploy` 仍可单独拿来参考。

<p align="center">
  <img src="assets/xhs-cover.jpg" width="31%" alt="封面：让 AI 说人话">
  <img src="assets/xhs-layers.jpg" width="31%" alt="四层架构">
  <img src="assets/xhs-effect.jpg" width="31%" alt="前后对比">
</p>

## 包含内容

| Skill | 定位 | 核心产出 |
| --- | --- | --- |
| **report-to-human** `archived` | 4 层向人汇报协议（L1 STE 散文 → L2 图标配置 → L3 静态 HTML → L4 聊天结论） | `panel-template.html`、`panel_style.py`、`panel_audit.py`、RL 绘图与 CoT 对照脚本 |
| **research-skills** | Orchestra 论文写作库（12.7k stars）按需路由器 | `SKILL.md`、`de-ai-prose.md` |
| **blog-deploy** | `docs/` 单文件产物上线 GitHub Pages 并做 HTTP 200 验证 | `SKILL.md` |

## 仓库结构

```text
.
├── assets/                                  # 展示卡片（xhs-cover / xhs-layers / xhs-effect）
└── skills/
    ├── report-to-human/
    │   ├── SKILL.md                         # 中文主协议（4 层结构 + 极简/术语规则）
    │   ├── docs/SKILL.en.md                 # 英文版协议
    │   ├── assets/panel-template.html       # Anthropic 配色单栏 HTML panel 模板
    │   ├── references/
    │   │   ├── asd-ste100-80.md             # ASD-STE100 80% 规则与开源调研
    │   │   └── domain-example-rl-trial.md   # RL trial 分析示例与避坑清单
    │   └── scripts/
    │       ├── panel_style.py               # 统一 Matplotlib 样式与配色
    │       ├── panel_audit.py               # HTML 首屏/冗余/术语自检
    │       ├── plot_run_metrics.py          # 从 log_history.json 生成训练曲线
    │       ├── gen_cot_one.py               # 单 checkpoint 确定性切片 CoT 离线采样
    │       └── ctrl_think_vs_direct.py      # 同 checkpoint think 开/关配对对照评测
    ├── research-skills/                     # 论文写作与学术绘图路由器 + 去 AI 味清单
    └── blog-deploy/                         # GitHub Pages 发布流程
```

## 归档安装方式（如需复用旧版）

如果你只想参考或局部提取脚本，直接 clone 即可；如仍需给本地 agent 挂载其中某个目录，将其复制到对应目录（文件夹名保持不变）：

- **Claude Code**：`~/.claude/skills/`
- **Codex**：`~/.codex/skills/`

## 致谢与许可

- 协议灵感与规范：[Karpathy 输出阶梯（2026-10-02）](https://x.com/karpathy/status/2105819303471976479)、[ASD-STE100 Issue 9](https://www.asd-ste100.org/)
- 视觉与绘图规范：[Anthropic brand-guidelines](https://github.com/anthropics/skills)、[Orchestra academic-plotting](https://github.com/Orchestra-Research/AI-Research-SKILLs)
- 去 AI 味清单浓缩自：[blader/humanizer](https://github.com/blader/humanizer)（MIT）
- 本仓库采用 [MIT License](LICENSE)。
