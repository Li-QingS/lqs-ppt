# 材料定位、批量交付和验收

脚本只在本地运行。以下命令假定当前目录是安装的技能目录，实际工作使用项目目录下的绝对输入和输出路径。脚本要求 Python 3.10+。DOCX、PPTX 定位只用标准库，PDF 定位需 PyMuPDF，整套打包还需 Pillow。优先用已有环境，缺包时可在项目虚拟环境中执行 `python -m pip install "PyMuPDF>=1.24.3" "Pillow>=10"`。不依赖特定云服务、账户、生成模型脚本或本机路径。

## 1. 只读定位资料

```bash
python scripts/index_sources.py report.docx work/report
python scripts/index_sources.py template.pptx work/template
python scripts/index_sources.py reference.pdf work/reference --render
```

每个命令写入一个新目录，包含 index.json。Word 段落号按文档 XML 顺序从 1 起算，含表格段落，不是印刷页码。PowerPoint 按演示页序列出文字、显式颜色频次、字体与画布大小，母版、继承主题、组合图和实际排版需另看渲染页。PDF 的 --render 同时输出逐页预览，适合没有文字层的图片稿。扫描图需要视觉阅读。XML 索引可能遗漏图片、公式结构、页眉页脚与批注，引用要回到原件。仅处理可信本地文档。

## 2. 记录每页选稿

在项目的工作目录维护 UTF-8 的 plan.json。下面是可复制的单页结构，扩展 pages 即可。脚本只消费本次入选稿。相对文件名基于清单所在目录，页序按数组排列，从 1 连续编号，独立于画面印刷页码。page_pt 以点为单位，默认 960 × 540，可按模板修改。以下示例中的参考名称和内容需换成实际材料。

```json
{
  "title": "协议机制研讨",
  "page_pt": [960, 540],
  "pages": [
    {
      "number": 1,
      "title": "确认延迟与超时重传",
      "claim": "确认晚于超时点到达时，发送方可能重传已交付的数据包",
      "source": "本次提供的协议说明，第 3 节计时器规则",
      "kind": "机制示意",
      "file": "selected/01-v2.png",
      "review": "pending",
      "notes": "核对确认方向及接收端首次交付时刻",
      "prompt_log": "work/prompts/01.json"
    }
  ]
}
```

kind 与 source 写清仿真、实测、理论、示意或计划。混合页可按图号分别说明。按页保存实际提示词、所用参考图的角色、生成方式、修订指令、输入与最终输出的对应关系。只把可公开的标题放进书签和 PDF 元数据，检查入选原图可能自带的元数据。根据用户要求另外提供页序说明、讲稿或提示词记录，工作清单和日志不自动进入展示包。

## 3. 预览、审阅、发布

```bash
python scripts/package_deck.py plan.json work/preview-v1 --draft
python scripts/package_deck.py plan.json release-v1
```

两条命令之间必须实际审阅。输出目录使用新名称，修改后如 preview-v2，避免覆盖旧稿。

1. 草稿生成 preview.pdf、逐页 PNG 副本、rendered 目录和 audit.json。脚本只接收完整静态、不透明的 RGB、RGBA 或灰度 PNG。透明素材先在整页版本中完成合成。画幅容许 1% 的取整误差，等比居中显示。不同的内容比例须在源页处理。
2. 对照原始资料、逐页图和渲染页核查。缩略总览查重复与风格漂移，逐张原尺寸查漏字、上下标、箭头、配色、图例和脚注。对照[通信核查表](communications.md)确认数值与结论，核对主张和上一页的衔接。超出能力的项如实记录为未检查。
3. 每个确认通过的页，把草稿 audit.json 同序页面的 sha256 写入 plan.json 对应页的 sha256 字段，并把 review 改为 passed。失败页保留待修原因，仅修订相关页，复查其相邻页和依赖项。不得以自动计算的摘要代替内容和视觉验收。
4. 正式输出 deck.pdf、PNG/、deck.zip、audit.json。ZIP 只含 PDF 与按页序命名的 PNG。脚本核对页序、重复文件路径、画幅、已审核文件摘要、PDF 页数与书签、各页内嵌图像的解码 RGB、ZIP 成员和 CRC。PDF 保留图像像素，不提供原生可编辑对象。源 PNG 副本按字节复制。
5. 确认最终版本、首尾、页序、抽查放映显示与链接，修订后检查变更页。若要提交指定格式或单页，按用户范围交付。不要把自动校验通过描述成论文结论或科学内容已获验证。
