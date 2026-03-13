"""清空数据库重新抓取"""
import asyncio
import aiosqlite
from server.config import DATABASE_PATH

async def reset():
    async with aiosqlite.connect(str(DATABASE_PATH)) as db:
        # 删除所有投递记录
        await db.execute("DELETE FROM job_applies")
        # 删除所有公司
        await db.execute("DELETE FROM companies")
        # 删除所有HR
        await db.execute("DELETE FROM hrs")
        # 重置自增ID
        await db.execute("DELETE FROM sqlite_sequence WHERE name IN ('job_applies', 'companies', 'hrs')")
        await db.commit()
        
        # 验证
        cursor = await db.execute("SELECT COUNT(*) FROM job_applies")
        count = (await cursor.fetchone())[0]
        print(f"数据库已清空，当前投递记录: {count} 条")

if __name__ == "__main__":
    asyncio.run(reset())
