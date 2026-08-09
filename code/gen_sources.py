#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成：data/country_map.json（国家映射表）+ data/sources.md（来源清单）
"""
import json, os
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(BASE, "data", "world_dc_points.json"), encoding="utf-8") as f:
    points = json.load(f)

# 国家映射表：中文名 -> ISO code -> 世界地图英文名
CN_TO_EN = {
    "中国": "China", "美国": "United States", "印度": "India", "英国": "United Kingdom",
    "澳大利亚": "Australia", "加拿大": "Canada", "日本": "Japan", "德国": "Germany",
    "法国": "France", "荷兰": "Netherlands", "韩国": "Korea", "新加坡": "Singapore",
    "爱尔兰": "Ireland", "瑞典": "Sweden", "俄罗斯": "Russia", "波兰": "Poland",
    "瑞士": "Switzerland", "意大利": "Italy", "西班牙": "Spain",
    "印度尼西亚": "Indonesia", "马来西亚": "Malaysia", "芬兰": "Finland",
    "奥地利": "Austria", "泰国": "Thailand",
}
CODE_TO_EN = {
    "CN": "China", "US": "United States", "IN": "India", "GB": "United Kingdom",
    "AU": "Australia", "CA": "Canada", "JP": "Japan", "DE": "Germany",
    "FR": "France", "NL": "Netherlands", "KR": "Korea", "SG": "Singapore",
    "IE": "Ireland", "SE": "Sweden", "RU": "Russia", "PL": "Poland",
    "CH": "Switzerland", "IT": "Italy", "ES": "Spain", "ID": "Indonesia",
    "MY": "Malaysia", "FI": "Finland", "AT": "Austria", "TH": "Thailand",
}

country_map = {}
for p in points:
    cn = p["country"]
    code = p["country_code"]
    country_map[code] = {
        "name_zh": cn,
        "name_en": CN_TO_EN.get(cn, code),
        "code": code,
    }

with open(os.path.join(BASE, "data", "country_map.json"), "w", encoding="utf-8") as f:
    json.dump(country_map, f, ensure_ascii=False, indent=1)
print(f"国家映射表: {len(country_map)} 国 → data/country_map.json")

# 来源清单（按国家分组）
src_by_country = defaultdict(list)
for p in points:
    src_by_country[p["country"]].append((p["name"], p["source"]))

lines = ["# 全球数据中心数据来源清单", ""]
lines.append("> 生成于合并脚本：每个数据点的 source 字段完整保留，以下按国家/地区汇总。")
lines.append("> 数据总量：%d 个数据中心，覆盖 %d 个国家/地区。" % (len(points), len(src_by_country)))
lines.append("")
for country in sorted(src_by_country, key=lambda c: -len(src_by_country[c])):
    lines.append(f"## {country}（{len(src_by_country[country])} 点）")
    lines.append("")
    for name, src in src_by_country[country]:
        lines.append(f"- **{name}**：{src}")
    lines.append("")

with open(os.path.join(BASE, "data", "sources.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"来源清单: data/sources.md")
