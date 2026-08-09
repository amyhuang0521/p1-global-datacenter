#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pydantic 响应模型"""
from typing import List, Optional

from pydantic import BaseModel


class DataCenterOut(BaseModel):
    """数据中心完整信息（详情卡片）"""
    id: int
    name: str
    country: str
    country_code: str
    city: str
    lon: float
    lat: float
    year: Optional[int] = None
    operator: str
    operator_type: str
    scale: str
    features: List[str]
    source: str


class DataCenterBrief(BaseModel):
    """数据中心简要信息（列表/地图点）"""
    id: int
    name: str
    city: str
    lon: float
    lat: float
    year: Optional[int] = None
    operator_type: str


class CountryOut(BaseModel):
    """国家/地区聚合信息（3D 地球用）"""
    code: str
    name_zh: str
    name_en: str
    count: int
    year_min: Optional[int] = None
    year_max: Optional[int] = None
    lon: float   # 国家中心经度
    lat: float   # 国家中心纬度
    operator_types: List[str]


class CountryStats(BaseModel):
    """国家统计（年份分布 + 类型分布）"""
    code: str
    name_zh: str
    name_en: str
    total: int
    year_distribution: dict
    type_distribution: dict
    centers: List[DataCenterBrief]
