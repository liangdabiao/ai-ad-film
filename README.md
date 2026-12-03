# ai-ad-film 🎬

**AI 商业广告片制作 Skill** —— 让 AI 按广告公司的专业流程拍片子，而不是直接"瞎生成"。

直接对 AI 说"给我拍个广告"，你大概率会得到一堆功能罗列、自嗨式的画面。
这个 Skill 把商业广告片拆成一条**六步流水线**，每一步都规定"AI 做什么、人拍板什么"，
并配套一个可运行的分镜脚本工具做机械核对。

```
理解品牌产品 → 选片型 → 定剧本 → 制作 → 建资产 → 检验
   (六问调研)  (七种片型) (AIDA+钩子) (Motion/AI视频/实拍) (角色世界观) (清单+脚本核对)
```

---

## 它解决什么问题

| 没有 Skill | 有 Skill |
|---|---|
| 开口就写分镜，讲不清卖点 | 先做六问调研，回答"观众缺什么、担心什么"再动笔 |
| 形容词满天飞，拍不出来 | 卖点强制翻译成"看得见的动作、变化或对比" |
| 镜头之间没因果，跳来跳去 | 逐镜检查因果链 + 脚本自动核对时间码 |
| 每条片子从零开始 | 沉淀角色/场景/画风资产，系列片直接复用 |
| 宣称疗效踩广告法红线 | 检验清单内置合规检查（如食品类目） |

## 快速开始

### 安装

把 `ai-ad-film/` 整个目录放进你的 Skill 目录：

- **ZCode**：放到 `~/.zcode/skills/`（全局）或项目的 `.zcode/skills/` / `.agents/skills/`（项目级）
- **WorkBuddy**：放到对应的 `skills/` 目录

放好后，对话中提到拍广告/写分镜/复盘成片，AI 会自动触发；也可手动 `/ai-ad-film` 调用。

### 怎么用（对话即用）

```
「给我们的产品拍条广告」        → 走全流程六步
「再出一条，这次讲另一个功能」  → 复用已有资产，直接定剧本
「把这个做成动画，别拍」        → Motion 代码动画路线
「帮我看看这条片哪里不对」      → 只做检验
```

第 1 步结束后 AI 会产出一份**品牌与产品认知档案**给你确认，确认前不会往下写剧本——
判断的事永远留给人。

### 分镜脚本工具（可选，纯标准库无依赖）

```bash
# 生成 30s 场景短片的 AIDA 节拍与镜头骨架（JSON）
python scripts/ad_timeline.py plan --duration 30 --preset scene --json > shots.json

# 生成 Markdown 分镜表
python scripts/ad_timeline.py plan --duration 30

# 核对已填好的分镜：镜号连续、时间码衔接、总时长、前三秒覆盖、AIDA 覆盖
python scripts/ad_timeline.py review shots.json --duration 30
```

`review` 会输出「必须修复」（结构问题）和「需要人工判断」（内容问题）两张清单，
退出码：`0` 通过 / `1` 有结构问题 / `2` 输入错误。兼容 Windows 记事本保存的带 BOM JSON。

## 目录结构

```
ai-ad-film/
├── SKILL.md                  # 主流程：六步流水线 + 何时读哪个文件
├── references/
│   ├── product-and-brand.md  # 第1步：六问调研、品牌素材库
│   ├── format-and-script.md  # 第2/3步：七种片型、钩子、卖点表达
│   ├── motion-and-production.md # Motion 动画与制作配合
│   ├── asset-system.md       # 第5步：角色世界观资产体系
│   ├── review-checklist.md   # 第6步：检验清单（含合规）
│   ├── case-xinhui-chenpi.md # 🌰 实战案例：新会陈皮 30s 广告
│   └── source-article.md     # 方法论原始存档
├── assets/
│   ├── script-template.md    # 剧本交付模板（复制填写）
│   └── asset-bible-template.md # 资产设定文档模板
├── scripts/
│   └── ad_timeline.py        # 分镜骨架生成 + 机械核对
└── examples/
    └── test1-chenpi/         # 案例产物：剧本、分镜 JSON、产品图
```

## 实战案例：一张产品图 → 可拍摄的分镜

只给 Skill 一张白牌新会陈皮的产品图（[examples/test1-chenpi/product.png](examples/test1-chenpi/product.png)），
全流程产出：

- **档案**：品类熟产品陌生 → 先讲"哪里的皮、怎么晒的"；白牌货无品牌可讲，重心移到"货真与否"
- **选型**：场景短片（30s / 竖屏 / 唯一 CTA=点击小黄车）
- **剧本**：反差钩子「挑陈皮，越漂亮的我越不买」+ 泡水对比把"天然生晒"变成看得见的变化 + "给汤锅添点太阳味"隐喻收尾
- **7 镜分镜**：`ad_timeline.py review` 机械核对通过（30.00s / 前三秒覆盖 / AIDA 全覆盖）

完整剧本见 [examples/test1-chenpi/script.md](examples/test1-chenpi/script.md)，
案例复盘（含可复用套路）见 [references/case-xinhui-chenpi.md](references/case-xinhui-chenpi.md)。

## 设计原则

1. **AI 执行，人判断**——机械的（调研、骨架、抽帧、核对）给 AI；判断的（讲什么、选哪版、哪不对）留给人
2. **先定核心，再定创意**——创意概念最好从产品自带概念里长出来，不从外部硬套
3. **一个短片只拍一个卖点**——需要讲三件事，就拆成三条片
4. **卖点必须翻译成动作/变化/对比**——形容词拍不出来

## 方法论来源与致谢

本 Skill 整理自公开流传的《用 AI 制作商业广告片》方法论文（含 Knockin'、红牛 Stratos、
Duolingo 等公开案例），`references/source-article.md` 为原文存档，版权归原作者所有，
仅作学习交流之用，如有侵权请联系删除。脚本与模板部分为原创实现，采用 MIT 许可。感谢社区支持： https://linux.do

## License

代码（`scripts/`）以 [MIT](LICENSE) 许可发布；方法论文字与案例内容的权利归原作者。
