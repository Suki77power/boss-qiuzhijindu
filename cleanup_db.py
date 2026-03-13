"""清理数据库中的重复记录"""
import asyncio
import aiosqlite
from server.config import DATABASE_PATH

async def cleanup():
    async with aiosqlite.connect(str(DATABASE_PATH)) as db:
        db.row_factory = aiosqlite.Row
        
        # 查找重复记录（按 job_title + company_id 分组）
        cursor = await db.execute("""
            SELECT job_title, company_id, COUNT(*) as cnt,
                   GROUP_CONCAT(id) as ids,
                   MIN(created_at) as first_created
            FROM job_applies
            GROUP BY job_title, company_id
            HAVING cnt > 1
        """)
        
        duplicates = await cursor.fetchall()
        
        deleted = 0
        for row in duplicates:
            ids = row['ids'].split(',')
            # 保留第一个，删除其余的
            keep_id = min(int(id) for id in ids)
            delete_ids = [int(id) for id in ids if int(id) != keep_id]
            
            for del_id in delete_ids:
                await db.execute("DELETE FROM job_applies WHERE id = ?", (del_id,))
                deleted += 1
            
            print(f"职位 '{row['job_title']}' (company_id={row['company_id']}): 保留 ID {keep_id}, 删除 {len(delete_ids)} 条重复")
        
        await db.commit()
        print(f"\n共清理 {deleted} 条重复记录")
        
        # 显示剩余记录数
        cursor = await db.execute("SELECT COUNT(*) FROM job_applies")
        count = (await cursor.fetchone())[0]
        print(f"当前共有 {count} 条投递记录")

if __name__ == "__main__":
    asyncio.run(cleanup())
