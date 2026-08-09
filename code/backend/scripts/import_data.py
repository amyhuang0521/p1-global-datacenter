#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导入 world_dc_points.json → SQLite 数据库
用法：python scripts/import_data.py
输出：data/db.sqlite3（由 app.main 的 lifespan 初始化表结构）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import init_db
from app.models import DataCenter

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA_FILE = os.path.join(BASE, "data", "world_dc_points.json")
DB_FILE = os.path.join(BASE, "data", "db.sqlite3")


def main():
    with open(DATA_FILE, encoding="utf-8") as f:
        points = json.load(f)

    init_db(DB_FILE)
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        # 清空旧数据（幂等）
        db.query(DataCenter).delete()
        for p in points:
            dc = DataCenter(
                name=p["name"],
                country=p["country"],
                country_code=p["country_code"],
                city=p.get("city", ""),
                lon=p["lon"],
                lat=p["lat"],
                year=p.get("year"),
                operator=p.get("operator", ""),
                operator_type=p.get("operator_type", ""),
                scale=p.get("scale", "待核实"),
                features=json.dumps(p.get("features", []), ensure_ascii=False),
                source=p.get("source", "待核实"),
            )
            db.add(dc)
        db.commit()
        total = db.query(DataCenter).count()
        print(f"✅ 导入完成：{total} 个数据中心 → {DB_FILE}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
