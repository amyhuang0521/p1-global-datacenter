#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
合并全球数据中心数据 → data/world_dc_points.json
输入：
  - data/raw/us.json       (美国 41)
  - data/raw/eu.json       (欧洲 45)
  - data/raw/in_gb.json    (印度+英国)
  - data/raw/apac.json     (澳加亚太)
  - data/china_dc_points.json (中国 49，已有)
输出：
  - data/world_dc_points.json（统一 schema，含国家/地区统计）
"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw")
OUT = os.path.join(BASE, "data", "world_dc_points.json")

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

batches = {}
for name in ["us", "eu", "in_gb", "apac"]:
    batches[name] = load(os.path.join(RAW, f"{name}.json"))
    print(f"{name}: {len(batches[name])} 点")

# 中国已有数据：字段略有不同（region/city），统一转换
china = load(os.path.join(BASE, "data", "china_dc_points.json"))
# 给中国数据补充 country/country_code
CN_PROV = {}  # 暂不需要，直接用 city 字段
for p in china:
    p["country"] = "中国"
    p["country_code"] = "CN"

all_points = []
for name in ["us", "eu", "in_gb", "apac"]:
    for p in batches[name]:
        all_points.append({
            "name": p["name"],
            "country": p.get("country", ""),
            "country_code": p.get("country_code", ""),
            "city": p.get("city", ""),
            "lon": p.get("lon"),
            "lat": p.get("lat"),
            "year": p.get("year"),
            "operator": p.get("operator", ""),
            "operator_type": p.get("operator_type", ""),
            "scale": p.get("scale", "待核实"),
            "features": p.get("features", []),
            "source": p.get("source", "待核实"),
        })
for p in china:
    all_points.append({
        "name": p["name"],
        "country": "中国",
        "country_code": "CN",
        "city": p.get("city", ""),
        "lon": p.get("lon"),
        "lat": p.get("lat"),
        "year": p.get("year"),
        "operator": p.get("operator", ""),
        "operator_type": p.get("operator_type", ""),
        "scale": p.get("scale", "待核实"),
        "features": p.get("features", []),
        "source": p.get("source", "待核实"),
    })

# 校验：剔除经纬度缺失的点
valid = [p for p in all_points if p["lon"] is not None and p["lat"] is not None]
dropped = len(all_points) - len(valid)
print(f"\n总点数: {len(all_points)}，有效(有经纬度): {len(valid)}，剔除: {dropped}")

# 国家统计
from collections import Counter
cc = Counter(p["country"] for p in valid)
print("\n国家/地区分布:")
for c, n in cc.most_common():
    print(f"  {c}: {n}")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(valid, f, ensure_ascii=False, indent=1)
print(f"\n✅ 已写入: {OUT} ({len(valid)} 点)")
