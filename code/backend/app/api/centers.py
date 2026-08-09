#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
/api/centers — 数据中心列表与详情
"""
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import DataCenter
from app.schemas import DataCenterBrief, DataCenterOut

router = APIRouter()


def _to_brief(dc: DataCenter) -> DataCenterBrief:
    return DataCenterBrief(
        id=dc.id, name=dc.name, city=dc.city,
        lon=dc.lon, lat=dc.lat, year=dc.year, operator_type=dc.operator_type,
    )


def _to_out(dc: DataCenter) -> DataCenterOut:
    try:
        features = json.loads(dc.features) if dc.features else []
    except Exception:
        features = []
    return DataCenterOut(
        id=dc.id, name=dc.name, country=dc.country, country_code=dc.country_code,
        city=dc.city, lon=dc.lon, lat=dc.lat, year=dc.year,
        operator=dc.operator, operator_type=dc.operator_type,
        scale=dc.scale, features=features, source=dc.source,
    )


@router.get("/centers", response_model=List[DataCenterBrief])
def list_centers(
    country: Optional[str] = Query(None, description="国家代码，如 US/CN"),
    operator_type: Optional[str] = Query(None, description="运营方性质筛选"),
    year_from: Optional[int] = Query(None),
    year_to: Optional[int] = Query(None),
    db: Session = Depends(get_session),
):
    """数据中心列表（支持按国家/类型/年份筛选）"""
    q = db.query(DataCenter)
    if country:
        q = q.filter(DataCenter.country_code == country.upper())
    if operator_type:
        q = q.filter(DataCenter.operator_type == operator_type)
    if year_from is not None:
        q = q.filter(DataCenter.year >= year_from)
    if year_to is not None:
        q = q.filter(DataCenter.year <= year_to)
    rows = q.order_by(DataCenter.country_code, DataCenter.year).all()
    return [_to_brief(dc) for dc in rows]


@router.get("/centers/{center_id}", response_model=DataCenterOut)
def get_center(center_id: int, db: Session = Depends(get_session)):
    """单个数据中心详情（详情卡片）"""
    dc = db.get(DataCenter, center_id)
    if dc is None:
        raise HTTPException(status_code=404, detail="数据中心不存在")
    return _to_out(dc)
