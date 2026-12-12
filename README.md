# lqs-ppt · 通信科研演示分支

本分支新增可独立安装的 [通信科研 PPT](skills/lqs-ppt-communications/SKILL.md)，调用名为 `$lqs-ppt-communications`。原有的跨学科 `$lqs-ppt` 保留在原目录，两个技能可并存。通信版适用于论文精读、开题答辩、组会复盘和技术评审，涵盖信号、链路、协议、网络、光通信与实测系统。

## 安装通信版

将下面一行发给 Codex，分支名和路径都要保留。

```text
使用 $skill-installer 安装 https://github.com/Li-QingS/lqs-ppt/tree/communications-imagegen/skills/lqs-ppt-communications
```

也可从该分支复制完整的 `skills/lqs-ppt-communications` 目录到客户端技能目录。安装后按客户端提示重新加载。

## 示例

```text
使用 $lqs-ppt-communications，阅读我上传的光通信论文和实验记录，先整理组会汇报的主张、图号和实验条件，暂不出图。
```

```text
使用 $lqs-ppt-communications，根据报告做一套中文开题答辩正文，借鉴参考 PDF 的图文布局，沿用学校模板配色。用 ImageGen 逐页生成概念页，原始测量图保持原样，检查后交付 PNG、PDF 和 ZIP。
```

```text
使用 $lqs-ppt-communications，只生成协议超时重传的独立时序图，透明底。保留发送、确认、超时与重传的因果顺序。
```

- [叙事和版式选择](skills/lqs-ppt-communications/references/storyboard.md)说明如何把场景、机理、证据和结论连起来。
- [通信图解核查](skills/lqs-ppt-communications/references/communications.md)覆盖技术图、指标口径和受控对比。
- [逐页制作与修订](skills/lqs-ppt-communications/references/visual-production.md)包含通用提示词与跨方向示例。出图使用宿主提供的能力。
- [资料定位和交付](skills/lqs-ppt-communications/references/delivery.md)包含脚本命令、清单示例、可选依赖与验收步骤。脚本可在本地定位 DOCX、PPTX 和 PDF 内容，并将已选整页 PNG 按清单封装为带书签的 PDF 和 ZIP。图像版与原生可编辑 PPTX 分开交付。

---

## 原版 lqs-ppt · 学术科研演示制作

通用的学术汇报工作流，适用于不同学科、报告语言和研究方法。支持框架讨论、页面文案、整页图片、独立科研配图、局部修改与可编辑演示稿。

内容、术语、叙事、引用和视觉样式由本次材料、听众与要求确定，不附带领域专用知识或固定主题模板。格式不明确时先确认交付形式。可编辑制作或参考页复刻前，先确定由用户自己完成还是交给 agent；已明确选择时不重复询问。

## 安装与调用

将以下指令发送给 Codex：

```text
使用 $skill-installer 安装 https://github.com/Li-QingS/lqs-ppt/tree/main/skills/lqs-ppt
```

安装后调用：

```text
使用 $lqs-ppt，根据我提供的研究材料、听众、汇报语言和模板，先讨论这次学术汇报的框架，不生成文件。
```

```text
使用 $lqs-ppt，按照本次已确认的内容和样式生成完整页面图片。
```

使用者先安装一次，仓库更新后主动更新自己的本地副本。更新前保留需要的自定义备份，再用完整新目录替换旧版本，避免已删除的引用文件残留或混用版本。若客户端没有上述安装器，按其技能安装入口安装完整的 `skills/lqs-ppt` 目录，保留相对引用文件。

## 包含的资源

- [主流程](skills/lqs-ppt/SKILL.md)：当前任务范围、交付选择、学术叙事、证据保护与核查。
- [提示词模板](skills/lqs-ppt/references/prompt-templates.md)：整页图、独立配图、概念图局部编辑，以及证据合成、可编辑制作的任务模板，附不带领域背景的完整填写示例。
- [Checklist](skills/lqs-ppt/references/checklist.md)：共用与条件分支的勾选清单，区分通过、失败、未检查与不适用。
- [制作与验收](skills/lqs-ppt/references/production-and-qa.md)：实际文件、证据保真、局部保护和编辑性核查。
- [文案与引用](skills/lqs-ppt/references/writing-and-citations.md)：适配语言、研究方法、文献格式及修改意见。

仅按当前任务加载必要资源。提示词模板提供字段结构，示例不为新任务规定内容、颜色、字体、比例或步骤。

## 运行能力与交付

本包提供工作流与模板，不附带模型、API额度或外部工具。文本讨论只需文本能力；图片、排版和可编辑演示稿使用接收者环境中实际可用的工具。能力缺失时说明可做范围，不伪称产物已经生成或验收。

`lqs-ppt.skill` 是 ZIP 格式的分发包。可将副本后缀改为 `.zip` 后解压；技能入口仍为 `SKILL.md`。安装完整目录，不将压缩文件当作入口。

```text
skills/lqs-ppt/
├── SKILL.md
├── agents/openai.yaml
└── references/
    ├── prompt-templates.md
    ├── checklist.md
    ├── production-and-qa.md
    └── writing-and-citations.md
```

公开目录不包含聊天记录或本机依赖。当前分发方式为 GitHub 技能目录；不会自动安装到所有使用者的客户端，也不表示应用内市场上架。

仓库尚未指定开源许可证；修改后再分发的授权请与作者确认。
