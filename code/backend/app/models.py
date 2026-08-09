#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据模型（SQLAlchemy ORM）"""
from sqlalchemy import Column, Integer, Float, String, Text

from app.database import Base


class DataCenter(Base):
    """数据中心表：全球 220+ 数据中心名录"""
    __tablename__ = "data_centers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    country = Column(String(50), nullable=False, index=True)      # 中文名
    country_code = Column(String(5), nullable=False, index=True)  # ISO 2字母
    city = Column(String(100), nullable=False, default="")
    lon = Column(Float, nullable=False)      # 经度
    lat = Column(Float, nullable=False)      # 纬度
    year = Column(Integer, nullable=True)    # 建成年份（可为空）
    operator = Column(String(200), nullable=False, default="")
    operator_type = Column(String(50), nullable=False, default="")
    scale = Column(Text, nullable=False, default="待核实")
    features = Column(Text, nullable=False, default="[]")  # JSON 数组字符串
    source = Column(Text, nullable=False, default="待核实")
