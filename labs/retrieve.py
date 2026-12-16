"""《深入浅出 RAG 检索增强生成》配套实验。Python 3.10+，只用标准库。

本程序只检索与拼接提示词。没有大模型、外部服务或真实业务数据。
"""

import argparse
import json
import re


DOCS = [
    {"id": "A", "version": "v1", "section": "工单 / 单个附件",
     "text": "工单单个附件上传上限为 5 MB。"},
    {"id": "B", "version": "v2", "section": "工单 / 单个附件",
     "text": "每张工单可添加附件，单个文件最大 20 MB。"},
    {"id": "C", "version": "v2", "section": "个人资料 / 头像",
     "text": "个人头像上传上限为 2 MB。"},
    {"id": "D", "version": "v2", "section": "工单 / 全部附件",
     "text": "每张工单的附件合计不得超过 50 MB。"},
]
TERMS = ("工单", "单个", "附件", "上传", "上限", "头像", "合计", "保留")

# 最后一列是人工判定时的说明。检索函数只接收问题和过滤开关。
CASES = [
    ("v2 工单单个附件上传上限是多少？", "B", "v2 单个附件最大 20 MB。"),
    ("v1 工单单个附件上传上限是多少？", "A", "v1 的规则仍有用，单个附件上限是 5 MB。"),
    ("v2 头像上传上限是多少？", "C", "头像上限为 2 MB，与工单附件无关。"),
    ("v2 工单附件合计最多多少 MB？", "D", "只问总量，全部附件合计不超过 50 MB。"),
    ("v2 给报障单加一张截图，最大能传多大？", "B",
     "在这个例子里，报障单就是工单，截图作为单个附件上传。词表未覆盖这种说法。"),
    ("v2 工单附件保留多少天？", None, "资料没有说明保留期限。不能从大小推算天数。"),
    ("工单单个附件上传上限是多少？", None, "版本未给出。先追问使用 v1 还是 v2，也可分版本作答。"),
]


def retrieve(question, filter_version):
    versions = set(re.findall(r"(?<![a-z0-9])v[0-9]+(?![a-z0-9])", question.lower()))
    version = next(iter(versions)) if len(versions) == 1 else None
    terms = [term for term in TERMS if term in question]
    ranked = []
    for doc in DOCS:
        if filter_version and version and doc["version"] != version:
            continue
        hits = [term for term in terms if term in doc["text"]]
        if hits:
            ranked.append({**doc, "hits": hits, "score": len(hits)})
    ranked.sort(key=lambda row: (-row["score"], row["id"]))
    return {"version": version, "terms": terms, "ranked": ranked}


def build_prompt(question, rows):
    sources = "\n".join(
        f'[{d["id"]}] {d["version"]} {d["section"]}｜{d["text"]}' for d in rows
    )
    return (
        "只依据材料回答，核对版本、对象与统计口径。每个数值后注明材料编号。\n"
        "缺版本且可能影响结论时先追问。材料不支持结论时，说明缺少什么。\n"
        f"问题　{question}\n材料\n{sources or '没有匹配片段'}"
    )


def report():
    cases = [
        {"question": q, "gold": gold, "note": note,
         "baseline": retrieve(q, False), "filtered": retrieve(q, True)}
        for q, gold, note in CASES
    ]
    scored = [case for case in cases if case["gold"]]
    scores = {}
    for mode in ("baseline", "filtered"):
        scores[mode] = {
            f"hit@{k}": sum(
                any(doc["id"] == case["gold"] for doc in case[mode]["ranked"][:k])
                for case in scored
            ) for k in (1, 3)
        }
    return {"cases": cases, "total": len(scored), "scores": scores}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    arguments = parser.add_mutually_exclusive_group()
    arguments.add_argument("--case", type=int, choices=range(1, len(CASES) + 1))
    arguments.add_argument("--query", help="用你自己的问题检索这四段虚构资料")
    arguments.add_argument("--json", action="store_true", help="输出完整的实验记录")
    parser.add_argument("--k", type=int, choices=range(1, 5), default=1, help="选入提示词的最多片段数")
    parser.add_argument("--prompt", action="store_true", help="打印两组提示词，程序不会发送它们")
    args = parser.parse_args()
    if args.json:
        print(json.dumps(report(), ensure_ascii=False, indent=2))
        return
    question = args.query if args.query is not None else CASES[(args.case or 1) - 1][0]
    print(question)
    for flag, title in [(False, "只看正文"), (True, "按明确版本过滤后再看正文")]:
        result = retrieve(question, flag)
        print(f"\n{title}")
        for row in result["ranked"]:
            print(row["id"], row["version"], row["score"], "、".join(row["hits"]), row["text"])
        if not result["ranked"]:
            print("没有匹配片段")
        if args.prompt:
            print(build_prompt(question, result["ranked"][:args.k]))
    if args.query is None:
        print("\n人工核对意见　" + CASES[(args.case or 1) - 1][2])
    data = report()
    print("\n固定题集的命中题数（仅计算有唯一证据的题目）")
    for mode, scores in data["scores"].items():
        print(mode, *(f"{metric} {value}/{data['total']}" for metric, value in scores.items()))


if __name__ == "__main__":
    main()
