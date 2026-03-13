"""数据库测试"""
import pytest
import pytest_asyncio
import asyncio
from datetime import datetime
from server.database import Database
from server.models import (
    CompanyCreate, HRCreate, JobApplyCreate,
    ChatMessageCreate, ApplyStatus
)


@pytest_asyncio.fixture
async def test_db():
    """创建测试数据库（使用项目目录下的临时文件）"""
    import tempfile
    import os

    # 在项目目录下创建临时数据库文件
    test_db_path = os.path.join(os.path.dirname(__file__), "..", "data", "test.db")
    test_db_path = os.path.abspath(test_db_path)

    # 如果存在则删除旧文件
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

    database = Database(test_db_path)
    await database.init()
    yield database

    # 测试完成后清理
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


@pytest.mark.asyncio
async def test_init_database(test_db):
    """测试数据库初始化"""
    assert test_db is not None


@pytest.mark.asyncio
async def test_create_company(test_db):
    """测试创建公司"""
    db = test_db

    company = CompanyCreate(
        name="测试公司",
        scale="100-499人",
        industry="互联网",
        finance_stage="B轮"
    )

    result = await db.get_or_create_company(company)
    assert result.id is not None
    assert result.name == "测试公司"
    assert result.scale == "100-499人"


@pytest.mark.asyncio
async def test_create_hr(test_db):
    """测试创建HR"""
    db = test_db

    hr = HRCreate(
        name="张HR",
        title="招聘经理",
        active_status="刚刚活跃",
        reply_rate=0.85
    )

    result = await db.get_or_create_hr(hr)
    assert result.id is not None
    assert result.name == "张HR"
    assert result.reply_rate == 0.85


@pytest.mark.asyncio
async def test_create_apply(test_db):
    """测试创建投递记录"""
    db = test_db

    apply = JobApplyCreate(
        boss_job_id="test123",
        job_title="Python工程师",
        salary_range="15-25K",
        salary_min=15000,
        salary_max=25000,
        location="北京",
        apply_time=datetime.now(),
        status=ApplyStatus.APPLIED,
        company=CompanyCreate(name="测试公司", scale="100-499人"),
        hr=HRCreate(name="张HR", title="招聘经理")
    )

    result = await db.create_apply(apply)
    assert result.id is not None
    assert result.job_title == "Python工程师"
    assert result.company is not None
    assert result.company.name == "测试公司"
    assert result.hr is not None
    assert result.hr.name == "张HR"


@pytest.mark.asyncio
async def test_get_stats_overview(test_db):
    """测试统计查询"""
    db = test_db

    # 创建测试数据
    for i in range(5):
        apply = JobApplyCreate(
            job_title=f"职位{i}",
            apply_time=datetime.now(),
            status=ApplyStatus.APPLIED if i < 3 else ApplyStatus.REPLIED
        )
        await db.create_apply(apply)

    stats = await db.get_stats_overview()
    assert stats['total_applies'] == 5
    assert stats['status_counts']['applied'] == 3
    assert stats['status_counts']['replied'] == 2
    assert stats['reply_rate'] == 0.4  # 2/5
