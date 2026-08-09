#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI 应用入口
运行：uvicorn app.main:app --host 127.0.0.1 --port 8000
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db, get_session
from app.api import countries, centers, stats

DB_PATH = os.environ.get(
    "P1_DB_PATH",
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
        "data", "db.sqlite3"
    ),
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时初始化数据库（若不存在则建表）"""
    init_db(DB_PATH)
    yield


app = FastAPI(
    title="全球大数据中心分布 API",
    description="数据中心名录 / 国家聚合 / 详情卡片 数据服务",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS：允许前端跨域（开发期 Vite:5173；生产走 Nginx 同域无需放开）
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        os.environ.get("P1_FRONTEND_ORIGIN", ""),
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(countries.router, prefix="/api", tags=["countries"])
app.include_router(centers.router, prefix="/api", tags=["centers"])
app.include_router(stats.router, prefix="/api", tags=["stats"])


@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok", "db": DB_PATH}
