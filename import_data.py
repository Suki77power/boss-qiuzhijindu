"""
手动导入投递数据到系统
你可以按此格式添加自己的投递记录
"""
import asyncio
import httpx

API_BASE = "http://127.0.0.1:8765"

# 你的投递数据 - 按此格式添加
my_applies = [
    {
        "boss_job_id": "job_001",
        "job_title": "Python开发工程师",
        "salary_range": "20-30K",
        "salary_min": 20000,
        "salary_max": 30000,
        "location": "北京",
        "apply_time": "2026-03-01T10:00:00",
        "status": "applied",  # applied:已投递, replied:已回复, interview_invited:面试邀请
        "company": {
            "name": "示例科技公司",
            "scale": "100-499人",
            "industry": "互联网",
            "finance_stage": "B轮"
        },
        "hr": {
            "name": "张HR",
            "title": "招聘专员",
            "active_status": "今日活跃",
            "reply_rate": 0.85
        }
    },
    # 添加更多记录...
]


async def import_data():
    async with httpx.AsyncClient() as client:
        for apply in my_applies:
            try:
                response = await client.post(
                    f"{API_BASE}/api/v1/applies",
                    json=apply
                )
                if response.status_code == 200:
                    print(f"✓ 导入成功: {apply['job_title']} @ {apply['company']['name']}")
                else:
                    print(f"✗ 导入失败: {apply['job_title']} - {response.text}")
            except Exception as e:
                print(f"✗ 错误: {e}")


if __name__ == "__main__":
    print("开始导入数据...")
    asyncio.run(import_data())
    print("\n导入完成！")
    print(f"仪表板: http://127.0.0.1:8765/dashboard/")
