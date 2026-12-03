# ai-ad-film

AI 商业广告片制作 Skill。把产品资料、品牌素材和创作目标，变成可执行的剧本、可复用的资产和可交付的成片。

核心不是“让 AI 直接生成”，而是先完成产品理解、受众判断、片型选择与剧本设计，再进入制作。

```text
Brief → 理解产品与受众 → 选择片型 → 定剧本 → 建资产 → 制作 → 审片交付
```

## 核心原则

- AI 执行，人判断；用户明确授权时可直接推进。
- 先理解产品，再写创意。
- 场景短片一个卖点，长片一个核心承诺。
- 产品事实必须有来源，不虚构参数、功效、对比和评价。
- 产品界面使用真实截图、录屏或组件。
- 多镜头先建角色、产品、场景母版，再派生镜头。
- 付费调用先报价并等待明确确认，授权不跨项目。
- 一版一交付，不自行连续重做。

## 适用任务

- 广告方向、创意概念、脚本与分镜。
- 品牌片、产品 PR、场景短片、Motion、口播、案例和教程。
- 生图、AI 视频、界面动画、配音、剪辑与审片。
- 同场景多段视频的一致性与首尾帧衔接。
- 角色、场景、产品和界面资产复用。

## 使用

把 `ai-ad-film/` 放入项目的 `.workbuddy/skills/`，或当前环境对应的 Skill 目录。

示例：

```text
给我们的产品拍一条 30 秒信息流广告。
把这条产品宣传片改成纯 Motion。
同一个场景拆成三段视频，先做一致性方案。
看看这条广告哪里不对，给时间点和修改方案。
```

## 目录

```text
ai-ad-film/
├── SKILL.md
├── doc.md
├── references/
│   ├── product-and-brand.md
│   ├── format-and-script.md
│   ├── motion-and-production.md
│   ├── production-playbook.md
│   ├── asset-system.md
│   ├── review-checklist.md
│   ├── case-xinhui-chenpi.md
│   └── source-article.md
├── assets/
│   ├── script-template.md
│   └── asset-bible-template.md
└── examples/
    └── test1-chenpi/
```

## 生产规范

`references/production-playbook.md` 覆盖：

- 角色、产品、场景和界面资产生产。
- 生图与 AI 视频提示语写法。
- 同场景多段视频的母版派生与首尾帧衔接。
- 声音段的小说式散文写法。
- 台词长度粗算与试听核对。
- 预算、授权、首批交付与完整成片交付。
- 常见一致性与制作故障定位。

## 示例

`references/case-xinhui-chenpi.md` 和 `examples/test1-chenpi/` 展示如何把一张产品包装图转成 30 秒场景短片剧本。

示例明确区分：

- 包装上可见的信息。
- 需要补充证据的宣传点。
- 没有证据时不能直接宣称的内容。
- 可拍摄的画面与制作方式。

## 方法论来源

`doc.md` 与 `references/source-article.md` 保存《用 AI 制作商业广告片》方法论文档。Skill 在其基础上补充了生产执行、一致性、授权与交付规范。

## License

模板与文档结构以 [MIT](LICENSE) 许可发布；方法论文字与案例内容的权利归原作者。
