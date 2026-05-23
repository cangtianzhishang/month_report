# Synthesis Rules

## Core Task

The goal is abstraction. The monthly opening summary should answer:

1. How many foreign-language papers were studied?
2. What shared research theme connects them?
3. Which 2-4 technical directions did the month focus on?
4. What did the user understand in each direction?
5. What other learning or follow-up work should be mentioned?

## Theme Extraction

Use `monthly-brief.md` as the primary source. It contains enough high-level features for monthly synthesis: title, research topic, core problem, method, key technologies, result, contribution, limitation, monthly direction, and term tags.

Do not read full `article-summary.md` files unless a paper does not have a brief or a brief is clearly incomplete.

The monthly theme should not copy a single paper title. It should be a higher-level phrase, for example:

- `飞行自组织网络中的 MAC 接入、方向性通信与空间复用机制`
- `无人机网络中的路由控制、链路接入与资源协同优化`
- `无线自组织网络中的协议设计、性能评估与可靠性保障`

Bad themes:

- one paper title
- a list of unrelated keywords
- overly broad phrases such as `无线通信技术研究`

## Direction Grouping

Group papers by `可归入的月报方向`, `关键技术`, and `术语标签`. Use technical function, not reading order.

Useful group labels include:

- MAC 层接入与链路控制
- 路由与拓扑维护
- ISAC 辅助通信与感知
- SDMA/MIMO/方向性通信
- 资源分配与调度优化
- 网络安全、可靠性与抗干扰
- 综述分类体系与未来挑战
- 仿真建模与性能评价

Each direction paragraph should include both:

- `读了什么`: representative papers, methods, protocols, or technologies
- `理解了什么`: mechanisms, constraints, tradeoffs, or design ideas learned from them

## Paper Mention Rules

- Do not mention every paper unless the month contains fewer than 4 papers.
- Mention representative paper titles or technologies only when they clarify the direction.
- Avoid turning the summary into `读了 A、B、C、D、E...`.
- If all papers fall into one direction, still separate by subproblem, such as access control, performance evaluation, and deployment limitations.

## Fallback Rules

If only `article-summary.md` exists, first compress it mentally into a brief-like card:

- title
- research topic
- method/framework
- key technologies
- result/contribution
- limitation/follow-up

Then synthesize from those cards. Do not use the full article-summary detail unless it changes the monthly-level grouping.

## Other Work

Only include other work if it is provided by the user or already known in the current task. Examples:

- 课程学习
- 实验仿真
- 报告撰写
- 综述整理
- Zotero 文献整理
- 下一阶段论文阅读准备

If missing, use a placeholder instead of inventing details.

## Tone

Use first-person learning-report style only when the user's template implies it through phrases like `本月学习`. Avoid casual phrasing. The tone should be formal, concise, and suitable for a monthly report table.
