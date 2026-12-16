# 深入浅出 RAG 检索增强生成 · 新版分享稿设计约定

## 全局视觉约定

- 画布 1280×720（16:9），padding 上下 60 / 左右 60，内容区 1160×600。
- 配色：主色深青 `#0F766E`，深色页底 `#0B3B36`，辅色浅青底 `#EAF4F1` / `#F2F8F6`，强调翠绿 `#10B981`，点缀琥珀 `#B45309`（仅公式/关键数字），画布底色 `#F7FAF9`，正文 `#1E293B`，muted `#64748B`，细线 `#D9E6E2`。
- 字体：中文 `PingFang SC`，西文/代码/公式变量 `Inter` / `Menlo`。
- 字号：封面主标 64 / 页面主标 34 / 卡片小标 22 / 正文 18 / 表格与标签 16 / 页脚 14。
- 视觉母题：内容页标题下 1px 贯通细线 + 左上章节眉标 + 固定页脚页码；封面与总结页为深色。
- 配图：27 张原教程图转 PNG；3 张 SVG 用无头 Chrome 2x DPI 渲染；9 张模板 SVG 用 2x DPI 渲染为 `tpl_*.png`。所有图片严格按原始宽高比缩放。
- 禁令：页面不出现任何时长/分钟文案；封面无底部说明卡片；无 datawhalechina 链接与水印；演讲者备注为提词卡格式。

## 逐页大纲（23 页）

| 页 | 章节 | 标题 | 核心抓手 | 主配图 |
|---|---|---|---|---|
| 01 | 封面 | 深入浅出 RAG 检索增强生成 | 极简留白、深青底 | logo.png |
| 02 | 总览 | 六章全景路线图 | 入库表示→精准召回→可控生成与评估 | 原生流程链 |
| 03 | CH1 | 参数化 vs 非参数化知识 | 开卷考试、热拔插、P(y\|x,z) | tpl_pipeline |
| 04 | CH1 | Naive → Advanced → Modular | 检索前后优化、编排路由调度 | tpl_evolution |
| 05 | CH1 | 技术选型四象限 | Prompt/RAG/FT/Hybrid、Long Context 取舍 | 1_1_3 |
| 06 | CH2 | 数据加载与解析难题 | 表格扁平化、文档元素、hi_res | 2_1_1 |
| 07 | CH2 | 分块为何不是越大越好 | Mean Pooling 1/√n、Lost in Middle | 公式卡 + 原生图 |
| 08 | CH2 | 五类分块策略取舍 | 鲁班七号、递归边界、语义断点 Δ | tpl_chunking |
| 09 | CH3 | 嵌入演化与对比学习 | Word2Vec→BERT、InfoNCE、τ、难负例 | 3_1_1 |
| 10 | CH3 | 相似度度量与 MTEB | L2 归一化等价、2−2cos、3.07GB | tpl_cosine |
| 11 | CH3 | 多模态嵌入 CLIP | 双编码器、N×N 对比、0.9411 偏移 | tpl_multimodal |
| 12 | CH3 | 向量库与 ANN 索引 | Milvus 图书馆、IVF/HNSW/PQ/DiskANN | tpl_ann_index |
| 13 | CH3 | 索引优化：定位与阅读解耦 | 句子窗口、父子块、递归索引 | 3_5_1 |
| 14 | CH4 | 混合检索与 RRF | BM25 饱和、1/(r+60)、数值例子 | tpl_bm25 |
| 15 | CH4 | 查询构建与 Text2SQL | Self-Query 局限、Cypher、JOIN 放大 3× | 4_3_1 |
| 16 | CH4 | 查询重构与分发 | Multi-Query、Step-back、HyDE、路由 | 4_4_2 |
| 17 | CH4 | 两阶段漏斗与后期交互 | Cross-Encoder、MaxSim、RankLLM | 4_5_3 |
| 18 | CH4 | 上下文压缩与 CRAG | 精炼/重写/补充三分支 | tpl_crag |
| 19 | CH5 | 结构化生成与 Output Parser | 强 Schema、四层有效性、Pydantic | 原生对照 |
| 20 | CH5 | 约束解码与 Function Calling | logits −∞ 掩码、nullable、三对象 | 原生流程 |
| 21 | CH6 | RAG Triad 与检索指标 | 三元组、P@K/R@K/MRR/MAP | tpl_triad |
| 22 | CH6 | 生成侧指标与工具矩阵 | 狗在床上面、Judge 偏差、三类工具 | 6_2_1 |
| 23 | 收尾 | 工程选型清单与讨论 | 六环 checklist、团队讨论问题 | 深色总结页 |

## Notes 提词卡格式

`[MM:SS-MM:SS]` → 2–3 条 ≤20–25 字关键词抓手 → 可选互动提问 → `→ 过渡：...`
