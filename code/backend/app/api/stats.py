#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
/api/countries/{code}/stats — 国家统计（年份分布 + 类型分布 + 数据中心列表）
"""
import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import DataCenter
from app.schemas import CountryStats, DataCenterBrief

router = APIRouter()

COUNTRY_ZH = {}


def _brief(dc: DataCenter) -> DataCenterBrief:
    return DataCenterBrief(
        id=dc.id, name=dc.name, city=dc.city,
        lon=dc.lon, lat=dc.lat, year=dc.year, operator_type=dc.operator_type,
    )


@router.get("/countries/{code}/stats", response_model=CountryStats)
def country_stats(code: str, db: Session = Depends(get_session)):
    """某国数据中心统计：年份分布、类型分布、列表"""
    code = code.upper()
    rows = db.query(DataCenter).filter(DataCenter.country_code == code).all()
    if not rows:
        raise HTTPException(status_code=404, detail="该国家/地区暂无数据中心数据")

    year_dist = {}
    type_dist = {}
    centers = []
    for dc in rows:
        y = dc.year
        year_dist[str(y) if y else "待核实"] = year_dist.get(str(y) if y else "待核实", 0) + 1
        t = dc.operator_type or "其他"
        type_dist[t] = type_dist.get(t, 0) + 1
        centers.append(_brief(dc))

    return CountryStats(
        code=code,
        name_zh=rows[0].country,
        name_en=code,
        total=len(rows),
        year_distribution=dict(sorted(year_dist.items(), key=lambda x: x[0])),
        type_distribution=type_dist,
        centers=centers,
    )
