#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据库连接与会话管理（SQLAlchemy 2.0）"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DB_PATH = None  # 由 init_db 设置


class Base(DeclarativeBase):
    pass


def init_db(db_path: str):
    """初始化全局引擎与建表"""
    global DB_PATH, engine, SessionLocal
    DB_PATH = db_path
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)


def get_session():
    """FastAPI 依赖：提供数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
