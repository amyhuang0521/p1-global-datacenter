#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将前端 dist 目录打包为单文件 HTML（所有资源内联）
目的：让 HTML 在 file:// 协议下也能正常打开（不受 CORS 限制）

输入：frontend/dist/  （Vite 构建产物，base: './'）
输出：交付物/全球数据中心.html（约 3-4 MB，自包含）
"""
import os
import re
import base64
import json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND = os.path.join(BASE, "frontend")
DIST = os.path.join(FRONTEND, "dist")
OUT = os.path.join(BASE, "交付物", "全球数据中心.html")


def read(p, mode="rb"):
    with open(p, mode) as f:
        return f.read()


def main():
    index_html = read(os.path.join(DIST, "index.html"), "r")

    # 1. 内联 CSS
    def inline_css(m):
        href = m.group(1)
        if href.startswith("http"):
            return m.group(0)
        css_path = os.path.join(DIST, href)
        if not os.path.exists(css_path):
            return m.group(0)
        css = read(css_path, "r")
        return f"<style>{css}</style>"
    index_html = re.sub(
        r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"[^>]*>',
        inline_css, index_html
    )

    # 2. 内联 JS（保持 type="module" 不变）
    def inline_js(m):
        src = m.group(1)
        if src.startswith("http"):
            return m.group(0)
        js_path = os.path.join(DIST, src)
        if not os.path.exists(js_path):
            return m.group(0)
        js = read(js_path, "r")
        return f'<script type="module" crossorigin>{js}</script>'
    index_html = re.sub(
        r'<script[^>]+type="module"[^>]+src="([^"]+)"[^>]*></script>',
        inline_js, index_html
    )

    # 3. 在 <head> 末尾注入 GeoJSON + 地球纹理（dataURL）+ 中心点 + 行政区域
    geojson_text = read(os.path.join(DIST, "data", "world.geojson"), "r")
    earth_b64 = base64.b64encode(read(os.path.join(DIST, "data", "earth.jpg"), "rb")).decode("ascii")
    # 中心点：附加 id（索引）+ 区域归属 + jitter 坐标
    centers = json.loads(read(os.path.join(BASE, "data", "world_dc_points.json"), "r"))
    dc_regions = json.loads(read(os.path.join(BASE, "data", "dc_regions.json"), "r"))
    for i, c in enumerate(centers):
        info = dc_regions.get(str(i), {})
        c["id"] = i
        c["region"] = info.get("region")
        c["jlon"] = info.get("jlon", c["lon"])
        c["jlat"] = info.get("jlat", c["lat"])
    centers_text = json.dumps(centers, ensure_ascii=False)

    # 行政区域数据（24 国）
    admin1 = {}
    for fname in sorted(os.listdir(os.path.join(BASE, "data", "admin1"))):
        if fname.endswith(".json"):
            code = fname[:-5]
            admin1[code] = json.loads(read(os.path.join(BASE, "data", "admin1", fname), "r"))
    admin1_text = json.dumps(admin1, ensure_ascii=False)

    inject = (
        "<script>\n"
        "// 单文件内联资源（由 build_single_html.py 注入）\n"
        f"window.__P1_GEOJSON__ = {geojson_text};\n"
        f"window.__P1_EARTH__ = 'data:image/jpeg;base64,{earth_b64}';\n"
        f"window.__P1_CENTERS__ = {centers_text};\n"
        f"window.__P1_ADMIN1__ = {admin1_text};\n"
        "</script>\n"
    )
    # 插入到 <head> 结束前
    index_html = index_html.replace("</head>", inject + "</head>", 1)

    # 4. 改 <title>（如果还没有）
    if "全球大数据中心" not in index_html:
        index_html = index_html.replace(
            "<title>frontend</title>",
            "<title>全球大数据中心分布</title>"
        )

    # 5. 加注释头
    comment = (
        "<!--\n"
        "  P1 全球大数据中心分布 · 单文件版\n"
        "  所有资源（JS / CSS / 世界地图 / 地球纹理）已内联\n"
        "  可直接用 file:// 打开，或部署到任意 HTTP 服务\n"
        "  后端 API 默认连 http://127.0.0.1:8000（CORS 已配置）\n"
        "-->\n"
    )
    index_html = index_html.replace("<!doctype html>", "<!doctype html>\n" + comment, 1)

    # 6. 写入
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(index_html)

    size_mb = len(index_html.encode("utf-8")) / 1024 / 1024
    print(f"✅ 单文件已生成：{OUT}")
    print(f"   大小：{size_mb:.2f} MB")
    print(f"   内联资源：JS / CSS / world.geojson / earth.jpg / 24 国 admin1 / 220 中心点")


if __name__ == "__main__":
    main()
