#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""后端 API 测试（pytest + httpx）"""
import os
import sys
import tempfile

import pytest

# 必须在 import app.main 之前设置临时库环境变量
_TMP_DB = os.path.join(tempfile.mkdtemp(), "test.sqlite3")
os.environ["P1_DB_PATH"] = _TMP_DB

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db
from app.models import DataCenter


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        # 灌入 3 条测试数据
        from app.database import SessionLocal
        db = SessionLocal()
        samples = [
            dict(name="测试甲中心", country="中国", country_code="CN", city="北京",
                 lon=116.4, lat=39.9, year=2016, operator="测试云",
                 operator_type="互联网云厂商", scale="1000机架",
                 features='["AI智算","绿色"]', source="测试来源"),
            dict(name="测试乙中心", country="美国", country_code="US", city="弗吉尼亚",
                 lon=-77.5, lat=39.0, year=2020, operator="测试AWS",
                 operator_type="互联网云厂商", scale="2000机架",
                 features='["通用云"]', source="测试来源2"),
            dict(name="测试丙中心", country="印度", country_code="IN", city="孟买",
                 lon=72.9, lat=19.1, year=None, operator="测试IDC",
                 operator_type="第三方IDC", scale="待核实",
                 features='[]', source="测试来源3"),
        ]
        for s in samples:
            db.add(DataCenter(**s))
        db.commit()
        yield c
        db.close()


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_countries(client):
    r = client.get("/api/countries")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    codes = {c["code"] for c in data}
    assert "CN" in codes and "US" in codes and "IN" in codes
    cn = next(c for c in data if c["code"] == "CN")
    assert cn["count"] == 1
    assert cn["lon"] != 0  # 有中心坐标


def test_centers_filter(client):
    r = client.get("/api/centers", params={"country": "US"})
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 1
    assert data[0]["name"] == "测试乙中心"


def test_center_detail(client):
    r = client.get("/api/centers/1")
    assert r.status_code == 200
    d = r.json()
    assert d["name"] == "测试甲中心"
    assert d["features"] == ["AI智算", "绿色"]
    assert d["year"] == 2016


def test_center_not_found(client):
    r = client.get("/api/centers/99999")
    assert r.status_code == 404


def test_country_stats(client):
    r = client.get("/api/countries/IN/stats")
    assert r.status_code == 200
    d = r.json()
    assert d["total"] == 1
    assert "待核实" in d["year_distribution"]
    assert d["type_distribution"] == {"第三方IDC": 1}
    assert len(d["centers"]) == 1


def test_stats_not_found(client):
    r = client.get("/api/countries/XX/stats")
    assert r.status_code == 404
