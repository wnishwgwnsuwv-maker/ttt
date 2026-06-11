# -*- coding: utf-8 -*-
import argparse
import json

from anysearch_client import AnySearchClient, format_results


def main() -> None:
    parser = argparse.ArgumentParser(description="AnySearch API demo")
    parser.add_argument("query", help="搜索关键词")
    parser.add_argument("--max-results", type=int, default=5, help="返回结果数量")
    parser.add_argument("--domain", help="可选领域过滤，如 code")
    parser.add_argument("--tag", help="可选标签过滤，如 code.doc")
    parser.add_argument(
        "--content-type",
        action="append",
        dest="content_types",
        help="可重复传入内容类型，如 --content-type web --content-type news",
    )
    parser.add_argument("--zone", help="区域，可选 cn 或 intl")
    parser.add_argument("--language", default="zh-CN", help="语言，如 zh-CN / en")
    parser.add_argument("--json", action="store_true", help="输出原始 JSON")
    args = parser.parse_args()

    client = AnySearchClient()
    data = client.search(
        query=args.query,
        max_results=args.max_results,
        domain=args.domain,
        tag=args.tag,
        content_types=args.content_types,
        zone=args.zone,
        language=args.language,
    )

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(format_results(data))


if __name__ == "__main__":
    main()
