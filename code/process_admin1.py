#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预处理：行政区域（州/省）边界 + 数据中心区域归属
输入：
  - data/admin1_raw.geojson      Natural Earth 1:10m admin-1（全球州/省）
  - data/china_map.geojson       中国省级地图（含南海诸岛，合规）
  - data/world_dc_points.json    全球数据中心
输出：
  - data/admin1/{CC}.json        每个国家的行政区域地图（简化坐标 + 区域统计）
  - data/dc_regions.json         每个数据中心的行政区域归属 + jitter 坐标
"""
import json
import os
import math
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "admin1_raw.geojson")
CN_MAP = os.path.join(BASE, "data", "china_map.geojson")
PTS = os.path.join(BASE, "data", "world_dc_points.json")
OUT_DIR = os.path.join(BASE, "data", "admin1")
OUT_DC = os.path.join(BASE, "data", "dc_regions.json")

# 有数据中心的国家（Natural Earth 里的美国代码是 US；中国特殊处理）
NEEDED = {"US","IN","GB","AU","CA","JP","DE","FR","NL","KR","SG","IE","SE",
          "RU","PL","CH","IT","ES","ID","MY","FI","AT","TH"}

# 简化容差（度，约 5km）：平衡体积与精度
TOL = 0.04

from shapely.geometry import shape, Point
from shapely.geometry import LineString


def simplify_poly(g, tol):
    """递归简化几何"""
    if g.geom_type == "Polygon":
        ext = list(LineString(g.exterior.coords).simplify(tol, preserve_topology=True).coords)
        ints = [list(LineString(i.coords).simplify(tol, preserve_topology=True).coords) for i in g.interiors]
        if len(ext) < 4:
            return None
        return {"type": "Polygon", "coordinates": [ext] + ints}
    elif g.geom_type == "MultiPolygon":
        polys = []
        for p in g.geoms:
            sp = simplify_poly(p, tol)
            if sp:
                polys.append(sp["coordinates"][0] if False else sp)
        if not polys:
            return None
        return {"type": "MultiPolygon", "coordinates": [p["coordinates"] for p in polys]}
    return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. 读取 Natural Earth admin-1，按国家分组
    with open(RAW, encoding="utf-8") as f:
        ne = json.load(f)

    by_country = defaultdict(list)
    for feat in ne["features"]:
        code = feat["properties"].get("iso_a2")
        if code in NEEDED:
            name = feat["properties"].get("name_en") or feat["properties"].get("name") or ""
            by_country[code].append({
                "name": name,
                "geometry": feat["geometry"],
                "adm1_code": feat["properties"].get("iso_3166_2", ""),
            })
    print("各国 admin-1 区域数:", {c: len(v) for c, v in sorted(by_country.items())})

    # 2. 中国：用已有的省级地图（含南海诸岛，合规，名称中文）
    with open(CN_MAP, encoding="utf-8") as f:
        cn = json.load(f)
    cn_regions = []
    for feat in cn["features"]:
        name = feat["properties"].get("name") or "南海诸岛"
        cn_regions.append({"name": name, "geometry": feat["geometry"], "adm1_code": ""})
    by_country["CN"] = cn_regions
    print("CN admin-1 区域数:", len(cn_regions))

    # 3. 简化几何 + 计算国家 bounds/center
    country_meta = {}
    for code, regions in by_country.items():
        out_regions = []
        all_lons, all_lats = [], []
        for r in regions:
            g = shape(r["geometry"]).buffer(0)
            if g.is_empty:
                continue
            sg = simplify_poly(g, TOL)
            if sg is None:
                continue
            # 收集边界坐标（计算 bounds）
            coords = []
            def walk(c):
                if isinstance(c[0], (int, float)):
                    coords.append((c[0], c[1]))
                else:
                    for x in c:
                        walk(x)
            walk(sg["coordinates"])
            for lo, la in coords:
                all_lons.append(lo)
                all_lats.append(la)
            out_regions.append({"name": r["name"], "geometry": sg, "count": 0, "max_year": None})
        if not out_regions:
            print(f"  ⚠ {code} 无有效区域，跳过")
            continue
        country_meta[code] = {
            "regions": out_regions,
            "bounds": [min(all_lons), min(all_lats), max(all_lons), max(all_lats)],
            "center": [(min(all_lons) + max(all_lons)) / 2, (min(all_lats) + max(all_lats)) / 2],
        }
        # 输出（去掉 geometry 原始大对象，存简化坐标）
        file_out = {
            "code": code,
            "center": country_meta[code]["center"],
            "bounds": country_meta[code]["bounds"],
            "regions": [
                {
                    "name": r["name"],
                    "coordinates": r["geometry"]["coordinates"],
                    "type": r["geometry"]["type"],
                    "count": r["count"],
                    "max_year": r["max_year"],
                }
                for r in out_regions
            ],
        }
        with open(os.path.join(OUT_DIR, f"{code}.json"), "w", encoding="utf-8") as f:
            json.dump(file_out, f, ensure_ascii=False)
        print(f"  ✅ {code}: {len(out_regions)} 区域 → admin1/{code}.json")

    # 4. 数据中心 → 区域归属（空间 join）+ jitter + 分配 id（与 build_single_html 注入顺序一致）
    with open(PTS, encoding="utf-8") as f:
        points = json.load(f)

    dc_regions = {}
    # jitter：同坐标多点偏移
    seen = defaultdict(int)
    for idx, p in enumerate(points):
        code = p["country_code"]
        key = (round(p["lon"], 2), round(p["lat"], 2))
        j = seen[key]
        seen[key] += 1
        # 偏移：每圈 8 个方向，半径 0.15 度递增
        ang = j * 45 * math.pi / 180
        rad = 0.15 * (j // 8 + 1)
        jlon = round(p["lon"] + rad * math.cos(ang), 4)
        jlat = round(p["lat"] + rad * math.sin(ang), 4)

        region_name = None
        if code in country_meta:
            pt = Point(p["lon"], p["lat"])
            for r in country_meta[code]["regions"]:
                rg = shape(r["geometry"])
                if rg.contains(pt) or rg.boundary.distance(pt) < 0.02:
                    region_name = r["name"]
                    r["count"] += 1
                    y = p["year"]
                    if y and (r["max_year"] is None or y > r["max_year"]):
                        r["max_year"] = y
                    break
        # id = 数组索引（与前端注入顺序一致）
        dc_regions[str(idx)] = {
            "region": region_name,
            "jlon": jlon,
            "jlat": jlat,
        }

    with open(OUT_DC, "w", encoding="utf-8") as f:
        json.dump(dc_regions, f, ensure_ascii=False)
    print(f"✅ dc_regions.json: {len(dc_regions)} 个数据中心区域归属")


if __name__ == "__main__":
    main()
