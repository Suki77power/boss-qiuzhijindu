"""FastAPI 应用入口"""
from contextlib import asynccontextmanager
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from server.config import API_PREFIX, BASE_DIR
from server.database import db
from server.analyzer import analyzer
from server.models import (
    JobApply, JobApplyCreate, JobApplyUpdate, ChatMessage, ChatMessageCreate,
    StatsOverview, ApplyStatus
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    await db.init()
    print("Database initialized")
    yield
    # 关闭时清理
    print("Shutting down...")


app = FastAPI(
    title="BossZhipin Analyzer API",
    description="Boss 直聘求职反馈分析系统 API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 配置（允许浏览器插件访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为插件来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== API 路由 ==============

@app.post(f"{API_PREFIX}/applies", response_model=JobApply)
async def create_apply(apply: JobApplyCreate):
    """创建投递记录"""
    try:
        result = await db.create_apply(apply)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/applies", response_model=List[JobApply])
async def get_applies(
    status: Optional[ApplyStatus] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """获取投递记录列表"""
    try:
        results = await db.get_applies(status=status, limit=limit, offset=offset)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/applies/{{apply_id}}", response_model=JobApply)
async def get_apply(apply_id: int):
    """获取单个投递记录"""
    result = await db.get_apply(apply_id)
    if not result:
        raise HTTPException(status_code=404, detail="Apply not found")
    return result


@app.patch(f"{API_PREFIX}/applies/{{apply_id}}/status")
async def update_apply_status(apply_id: int, status: ApplyStatus):
    """更新投递状态"""
    result = await db.update_apply_status(apply_id, status)
    if not result:
        raise HTTPException(status_code=404, detail="Apply not found")
    return result


@app.put(f"{API_PREFIX}/applies/{{apply_id}}")
async def update_apply(apply_id: int, update_data: JobApplyUpdate):
    """更新投递记录（支持状态和时间）"""
    from datetime import datetime
    time_obj = None
    if update_data.apply_time:
        try:
            time_obj = datetime.fromisoformat(update_data.apply_time.replace('Z', '+00:00'))
        except:
            pass
    result = await db.update_apply(apply_id, status=update_data.status, apply_time=time_obj)
    if not result:
        raise HTTPException(status_code=404, detail="Apply not found")
    return result


@app.post(f"{API_PREFIX}/chat-messages", response_model=ChatMessage)
async def create_chat_message(message: ChatMessageCreate):
    """创建聊天记录"""
    try:
        result = await db.create_chat_message(message)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/chat-messages/{{apply_id}}", response_model=List[ChatMessage])
async def get_chat_messages(apply_id: int):
    """获取投递相关的聊天记录"""
    try:
        results = await db.get_chat_messages(apply_id)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/stats/overview")
async def get_stats_overview():
    """获取总览统计"""
    try:
        stats = await analyzer.get_overview_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/stats/timeline")
async def get_timeline_stats(days: int = Query(30, ge=7, le=90)):
    """获取时间线分析"""
    try:
        stats = await analyzer.get_timeline_analysis(days)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/stats/companies")
async def get_company_stats():
    """获取公司维度分析"""
    try:
        stats = await analyzer.get_company_analysis()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{API_PREFIX}/stats/salary")
async def get_salary_stats():
    """获取薪资维度分析"""
    try:
        stats = await analyzer.get_salary_analysis()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============== 健康检查 ==============

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


# ============== 静态文件服务 ==============

# 挂载 dashboard 目录为静态文件
dashboard_path = BASE_DIR / "dashboard"
if dashboard_path.exists():
    app.mount("/dashboard", StaticFiles(directory=str(dashboard_path), html=True), name="dashboard")


# ============== 主入口 ==============

if __name__ == "__main__":
    import uvicorn
    from server.config import API_HOST, API_PORT

    uvicorn.run(
        "server.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )
