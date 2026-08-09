#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
/api/countries — 国家/地区聚合（3D 地球用）
"""
import json
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import DataCenter
from app.schemas import CountryOut

router = APIRouter()

# 国家中心坐标（供 3D 地球转动定位；取地理/人口中心，人工校准）
COUNTRY_CENTER = {
    "CN": (104.2, 35.9), "US": (-98.6, 39.8), "IN": (79.0, 22.6), "GB": (-1.6, 52.5),
    "AU": (134.4, -25.2), "CA": (-106.3, 56.1), "JP": (138.3, 36.5), "DE": (10.4, 51.2),
    "FR": (2.2, 46.6), "NL": (5.4, 52.2), "KR": (127.9, 36.5), "SG": (103.8, 1.35),
    "IE": (-8.2, 53.2), "SE": (15.2, 62.2), "RU": (37.6, 55.8), "PL": (19.1, 52.1),
    "CH": (8.2, 46.8), "IT": (12.5, 42.7), "ES": (-3.7, 40.3), "ID": (113.9, -2.5),
    "MY": (102.3, 4.2), "FI": (25.9, 62.2), "AT": (14.6, 47.5), "TH": (100.9, 15.9),
}


@router.get("/countries", response_model=List[CountryOut])
def list_countries(db: Session = Depends(get_session)):
    """返回国家列表 + 各国数据中心数 + 中心坐标"""
    rows = (
        db.query(
            DataCenter.country,
            DataCenter.country_code,
            func.count(DataCenter.id),
            func.min(DataCenter.year),
            func.max(DataCenter.year),
        )
        .group_by(DataCenter.country_code)
        .all()
    )
    result = []
    for country_zh, code, count, y_min, y_max in rows:
        # 运营方类型聚合
        types = (
            db.query(DataCenter.operator_type)
            .filter(DataCenter.country_code == code)
            .distinct()
            .all()
        )
        op_types = [t[0] for t in types if t[0]]
        # 中心坐标
        cx, cy = COUNTRY_CENTER.get(code, (0, 0))
        result.append(
            CountryOut(
                code=code,
                name_zh=country_zh,
                name_en=code,  # 由前端映射表转换为英文名
                count=count,
                year_min=y_min,
                year_max=y_max,
                lon=cx,
                lat=cy,
                operator_types=op_types,
            )
        )
    # 按数量降序
    result.sort(key=lambda c: -c.count)
    return result
