# 深入浅出 RAG 检索增强生成

一份面向了解大语言模型、希望系统学习 RAG 的研发同学的中文笔记。沿用《All-in-RAG》前六章的主目录，共 18 节。正文保留原理、公式、模型演进和技术取舍。环境申请、安装部署和完整程序示例不在本篇范围内。

**在线阅读（GitHub Pages）**：[https://cy-xwj.github.io/all-in-rag/](https://cy-xwj.github.io/all-in-rag/)

[从第一节开始](https://cy-xwj.github.io/all-in-rag/#/chapter1/01)　[阅读全文](https://cy-xwj.github.io/all-in-rag/#/all)　[概念速查](https://cy-xwj.github.io/all-in-rag/#/?id=terms)　[本地网页入口](index.html)　[Markdown 原文](content/01-rag.md)

## 内容大纲

| 章节 | 分节阅读 | 核心问题 |
| --- | --- | --- |
| 第一章 解锁 RAG | [RAG 简介](https://cy-xwj.github.io/all-in-rag/#/chapter1/01)、[准备工作](https://cy-xwj.github.io/all-in-rag/#/chapter1/02)、[四步构建 RAG](https://cy-xwj.github.io/all-in-rag/#/chapter1/03) | 外部知识如何影响生成？与微调及长上下文有什么关系？ |
| 第二章 数据准备 | [数据加载](https://cy-xwj.github.io/all-in-rag/#/chapter2/01)、[文本分块](https://cy-xwj.github.io/all-in-rag/#/chapter2/02) | 文档结构和切分边界如何影响语义的保留？ |
| 第三章 索引构建 | [向量嵌入](https://cy-xwj.github.io/all-in-rag/#/chapter3/01)、[多模态嵌入](https://cy-xwj.github.io/all-in-rag/#/chapter3/02)、[向量数据库](https://cy-xwj.github.io/all-in-rag/#/chapter3/03)、[Milvus 核心原理](https://cy-xwj.github.io/all-in-rag/#/chapter3/04)、[索引优化](https://cy-xwj.github.io/all-in-rag/#/chapter3/05) | 表示怎样学出来？索引如何在速度、覆盖率和内存之间取舍？ |
| 第四章 检索优化 | [混合检索](https://cy-xwj.github.io/all-in-rag/#/chapter4/01)、[查询构建](https://cy-xwj.github.io/all-in-rag/#/chapter4/02)、[Text2SQL](https://cy-xwj.github.io/all-in-rag/#/chapter4/03)、[查询重构与分发](https://cy-xwj.github.io/all-in-rag/#/chapter4/04)、[检索进阶技术](https://cy-xwj.github.io/all-in-rag/#/chapter4/05) | 问题怎样对应到资料、字段和关系？候选范围与顺序怎样影响回答？ |
| 第五章 生成集成 | [格式化生成](https://cy-xwj.github.io/all-in-rag/#/chapter5/01) | 上下文、输出解析、约束解码和函数调用各自解决什么问题？ |
| 第六章 RAG 系统评估 | [评估介绍](https://cy-xwj.github.io/all-in-rag/#/chapter6/01)、[评估工具](https://cy-xwj.github.io/all-in-rag/#/chapter6/02) | 怎样区分检索覆盖、证据支持、事实正确性和回答相关性？ |

## 阅读提示

- 关注数学直觉，可以读[均值池化](https://cy-xwj.github.io/all-in-rag/#/chapter2/02?id=s5-4)、[向量相似度](https://cy-xwj.github.io/all-in-rag/#/chapter3/01?id=s6-3)、[对比学习](https://cy-xwj.github.io/all-in-rag/#/chapter3/01?id=s6-11)和 [BM25 的词频饱和](https://cy-xwj.github.io/all-in-rag/#/chapter4/01?id=s11-2)。
- 关注检索效果，可以比较[句子窗口](https://cy-xwj.github.io/all-in-rag/#/chapter3/05?id=s10-2)、[多查询与分解](https://cy-xwj.github.io/all-in-rag/#/chapter4/04?id=s14-3)、[重排序](https://cy-xwj.github.io/all-in-rag/#/chapter4/05)和[检索评估](https://cy-xwj.github.io/all-in-rag/#/chapter6/01?id=s17-7)。
- 想快速厘清相邻概念，可用[速查表](content/concepts.md)定位正文。左侧可按关键词搜索，右上角能切换分节阅读与全文阅读。
- 若单独下载 `content/01-rag.md` 在本地阅读，其中 `<!-- ... -->` 为网页内嵌交互图解占位标记，需打开网页或离线包查看全部内嵌图解。

## 离线阅读

完整解压 `dist/RAG-分享包.zip`，用浏览器打开其中的 `index.html`。章节、图解、公式、搜索和速查都使用本地文件。只有访问原始论文与外部文档时需要网络。公式采用浏览器原生 MathML，建议使用支持 MathML 的现代浏览器。

## 维护笔记

正文位于 [content/01-rag.md](content/01-rag.md)。一级标题为主题，二级标题为章，三级标题为节，四级和五级标题构成节内导航。数学公式在 Markdown 中采用行内或独立的美元符号分隔，构建时转换为 MathML。图解模板位于 `templates/`。

修改正文或[笔记配置](content/series.json)后，在项目根目录运行 `uv run scripts/build.py --bundle`，即可同步生成静态网页和离线包。调整分节或节内标题顺序时，需核对速查表的章节定位。

## 参考与许可

本篇依据 Datawhale 团队与贡献者《All-in-RAG》前六章整理。以模型、接口与框架职责解释原教程的准备工作，Milvus 部分保留数据模型、核心组件与检索原理。技术示例和图解为本篇改写或自编。改编部分按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans) 共享。

[主题与字体许可](assets/vendor/README.md)　[个人标识](assets/logo.png)　[标识说明](assets/logo.md)
