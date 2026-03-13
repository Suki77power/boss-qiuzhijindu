"""API 测试"""
import pytest
import pytest_asyncio
from datetime import datetime
from httpx import AsyncClient, ASGITransport
from server.main import app
from server.models import ApplyStatus


@pytest_asyncio.fixture
async def client():
    """创建测试客户端"""
    # 确保数据库已初始化
    from server.database import db
    await db.init()

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client):
    """测试健康检查"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_create_apply(client):
    """测试创建投递记录"""
    apply_data = {
        "boss_job_id": "test456",
        "job_title": "后端开发工程师",
        "salary_range": "20-35K",
        "salary_min": 20000,
        "salary_max": 35000,
        "location": "上海",
        "apply_time": datetime.now().isoformat(),
        "status": "applied",
        "company": {
            "name": "测试科技公司",
            "scale": "500-999人",
            "industry": "软件服务",
            "finance_stage": "C轮"
        },
        "hr": {
            "name": "李HR",
            "title": "高级招聘专员",
            "active_status": "今日活跃",
            "reply_rate": 0.92
        }
    }

    response = await client.post("/api/v1/applies", json=apply_data)
    assert response.status_code == 200
    data = response.json()
    assert data["job_title"] == "后端开发工程师"
    assert data["company"]["name"] == "测试科技公司"


@pytest.mark.asyncio
async def test_get_applies(client):
    """测试获取投递列表"""
    response = await client.get("/api/v1/applies")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_stats_overview(client):
    """测试统计接口"""
    response = await client.get("/api/v1/stats/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_applies" in data
    assert "status_counts" in data
    assert "reply_rate" in data
