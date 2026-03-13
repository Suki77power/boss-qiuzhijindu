"""数据库操作模块"""
import aiosqlite
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from .config import DATABASE_PATH
from .models import (
    JobApply, JobApplyCreate, Company, CompanyCreate,
    HR, HRCreate, ChatMessage, ChatMessageCreate, ApplyStatus
)


# 数据库表结构
CREATE_TABLES_SQL = """
-- 公司信息表
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    scale TEXT,
    industry TEXT,
    finance_stage TEXT,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- HR信息表
CREATE TABLE IF NOT EXISTS hrs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    title TEXT,
    active_status TEXT,
    reply_rate REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 投递记录表
CREATE TABLE IF NOT EXISTS job_applies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    boss_job_id TEXT,
    job_title TEXT NOT NULL,
    salary_range TEXT,
    salary_min INTEGER,
    salary_max INTEGER,
    location TEXT,
    apply_time TIMESTAMP NOT NULL,
    status TEXT NOT NULL DEFAULT 'applied',
    company_id INTEGER,
    hr_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id),
    FOREIGN KEY (hr_id) REFERENCES hrs(id)
);

-- 聊天记录表
CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    apply_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    sender_type TEXT NOT NULL,
    sent_time TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (apply_id) REFERENCES job_applies(id) ON DELETE CASCADE
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_applies_status ON job_applies(status);
CREATE INDEX IF NOT EXISTS idx_applies_time ON job_applies(apply_time);
CREATE INDEX IF NOT EXISTS idx_applies_company ON job_applies(company_id);
CREATE INDEX IF NOT EXISTS idx_messages_apply ON chat_messages(apply_id);
"""


class Database:
    """数据库管理类"""

    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path

    async def init(self):
        """初始化数据库，创建表结构"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript(CREATE_TABLES_SQL)
            await db.commit()

    @asynccontextmanager
    async def get_db(self):
        """获取数据库连接上下文管理器"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            yield db

    # ============== 公司操作 ==============

    async def get_or_create_company(self, company: CompanyCreate) -> Company:
        """获取或创建公司"""
        async with self.get_db() as db:
            # 先查询
            cursor = await db.execute(
                "SELECT * FROM companies WHERE name = ?",
                (company.name,)
            )
            row = await cursor.fetchone()

            if row:
                return Company(**dict(row))

            # 创建新记录
            cursor = await db.execute(
                """INSERT INTO companies (name, scale, industry, finance_stage, address)
                   VALUES (?, ?, ?, ?, ?)""",
                (company.name, company.scale, company.industry,
                 company.finance_stage, company.address)
            )
            await db.commit()

            company_id = cursor.lastrowid
            return Company(
                id=company_id,
                name=company.name,
                scale=company.scale,
                industry=company.industry,
                finance_stage=company.finance_stage,
                address=company.address
            )

    # ============== HR操作 ==============

    async def get_or_create_hr(self, hr: HRCreate) -> HR:
        """获取或创建HR"""
        async with self.get_db() as db:
            # 先查询（按名称匹配）
            cursor = await db.execute(
                "SELECT * FROM hrs WHERE name = ?",
                (hr.name,)
            )
            row = await cursor.fetchone()

            if row:
                return HR(**dict(row))

            # 创建新记录
            cursor = await db.execute(
                """INSERT INTO hrs (name, title, active_status, reply_rate)
                   VALUES (?, ?, ?, ?)""",
                (hr.name, hr.title, hr.active_status, hr.reply_rate)
            )
            await db.commit()

            hr_id = cursor.lastrowid
            return HR(
                id=hr_id,
                name=hr.name,
                title=hr.title,
                active_status=hr.active_status,
                reply_rate=hr.reply_rate
            )

    # ============== 投递记录操作 ==============

    async def create_apply(self, apply: JobApplyCreate) -> JobApply:
        """创建投递记录"""
        async with self.get_db() as db:
            # 处理公司和HR
            company_id = None
            hr_id = None

            if apply.company:
                company = await self.get_or_create_company(apply.company)
                company_id = company.id

            if apply.hr:
                hr = await self.get_or_create_hr(apply.hr)
                hr_id = hr.id

            # 检查是否已存在相同投递（通过 boss_job_id 或 职位+公司+HR 组合）
            existing = None

            if apply.boss_job_id:
                cursor = await db.execute(
                    "SELECT id FROM job_applies WHERE boss_job_id = ?",
                    (apply.boss_job_id,)
                )
                existing = await cursor.fetchone()

            # 如果没有 boss_job_id 或没找到，通过组合条件查找
            if not existing and apply.company and apply.company.name:
                cursor = await db.execute(
                    """SELECT ja.id FROM job_applies ja
                       LEFT JOIN companies c ON ja.company_id = c.id
                       LEFT JOIN hrs h ON ja.hr_id = h.id
                       WHERE ja.job_title = ? AND c.name = ?
                       AND (ja.apply_time > datetime('now', '-1 day')
                            OR ja.created_at > datetime('now', '-1 day'))""",
                    (apply.job_title, apply.company.name)
                )
                existing = await cursor.fetchone()

            if existing:
                # 只更新状态（如果新状态更靠后）
                cursor = await db.execute(
                    "SELECT status FROM job_applies WHERE id = ?",
                    (existing['id'],)
                )
                current_status = (await cursor.fetchone())['status']

                # 状态优先级：applied < read < replied < interview_invited < offer
                status_priority = {
                    'applied': 1, 'read': 2, 'replied': 3,
                    'interview_invited': 4, 'interview_completed': 5,
                    'offer': 6, 'rejected': 5, 'no_response': 0
                }

                new_priority = status_priority.get(apply.status, 0)
                old_priority = status_priority.get(current_status, 0)

                if new_priority > old_priority:
                    await db.execute(
                        """UPDATE job_applies
                           SET status = ?, updated_at = ?
                           WHERE id = ?""",
                        (apply.status, datetime.now(), existing['id'])
                    )
                    await db.commit()

                # 返回更新后的记录（包含company和hr信息）
                return await self.get_apply(existing['id'])

            # 创建新记录
            cursor = await db.execute(
                """INSERT INTO job_applies
                   (boss_job_id, job_title, salary_range, salary_min, salary_max,
                    location, apply_time, status, company_id, hr_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (apply.boss_job_id, apply.job_title, apply.salary_range,
                 apply.salary_min, apply.salary_max, apply.location,
                 apply.apply_time, apply.status, company_id, hr_id)
            )
            await db.commit()

            apply_id = cursor.lastrowid

            # 获取完整记录
            cursor = await db.execute(
                """SELECT ja.*, c.name as company_name, c.scale, c.industry,
                          c.finance_stage, c.address,
                          h.name as hr_name, h.title as hr_title,
                          h.active_status, h.reply_rate
                   FROM job_applies ja
                   LEFT JOIN companies c ON ja.company_id = c.id
                   LEFT JOIN hrs h ON ja.hr_id = h.id
                   WHERE ja.id = ?""",
                (apply_id,)
            )
            row = await cursor.fetchone()
            return self._row_to_apply(row)

    async def get_apply(self, apply_id: int) -> Optional[JobApply]:
        """获取单个投递记录"""
        async with self.get_db() as db:
            cursor = await db.execute(
                """SELECT ja.*, c.name as company_name, c.scale, c.industry,
                          c.finance_stage, c.address,
                          h.name as hr_name, h.title as hr_title,
                          h.active_status, h.reply_rate
                   FROM job_applies ja
                   LEFT JOIN companies c ON ja.company_id = c.id
                   LEFT JOIN hrs h ON ja.hr_id = h.id
                   WHERE ja.id = ?""",
                (apply_id,)
            )
            row = await cursor.fetchone()
            if row:
                return self._row_to_apply(row)
            return None

    async def get_applies(
        self,
        status: Optional[ApplyStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[JobApply]:
        """获取投递记录列表"""
        async with self.get_db() as db:
            query = """SELECT ja.*, c.name as company_name, c.scale, c.industry,
                              c.finance_stage, c.address,
                              h.name as hr_name, h.title as hr_title,
                              h.active_status, h.reply_rate
                       FROM job_applies ja
                       LEFT JOIN companies c ON ja.company_id = c.id
                       LEFT JOIN hrs h ON ja.hr_id = h.id"""
            params = []

            if status:
                query += " WHERE ja.status = ?"
                params.append(status)

            query += " ORDER BY ja.apply_time DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor = await db.execute(query, params)
            rows = await cursor.fetchall()
            return [self._row_to_apply(row) for row in rows]

    async def update_apply_status(
        self,
        apply_id: int,
        status: ApplyStatus
    ) -> Optional[JobApply]:
        """更新投递状态"""
        async with self.get_db() as db:
            await db.execute(
                """UPDATE job_applies
                   SET status = ?, updated_at = ?
                   WHERE id = ?""",
                (status, datetime.now(), apply_id)
            )
            await db.commit()
            return await self.get_apply(apply_id)

    async def update_apply(
        self,
        apply_id: int,
        status: Optional[ApplyStatus] = None,
        apply_time: Optional[datetime] = None
    ) -> Optional[JobApply]:
        """更新投递记录（支持状态和时间）"""
        async with self.get_db() as db:
            updates = []
            params = []

            if status is not None:
                updates.append("status = ?")
                params.append(status)
            if apply_time is not None:
                updates.append("apply_time = ?")
                params.append(apply_time)

            if not updates:
                return await self.get_apply(apply_id)

            updates.append("updated_at = ?")
            params.append(datetime.now())
            params.append(apply_id)

            query = f"""UPDATE job_applies
                       SET {', '.join(updates)}
                       WHERE id = ?"""

            await db.execute(query, params)
            await db.commit()
            return await self.get_apply(apply_id)

    # ============== 聊天记录操作 ==============

    async def create_chat_message(self, message: ChatMessageCreate) -> ChatMessage:
        """创建聊天记录"""
        async with self.get_db() as db:
            cursor = await db.execute(
                """INSERT INTO chat_messages (apply_id, content, sender_type, sent_time)
                   VALUES (?, ?, ?, ?)""",
                (message.apply_id, message.content,
                 message.sender_type, message.sent_time)
            )
            await db.commit()

            message_id = cursor.lastrowid
            return ChatMessage(
                id=message_id,
                apply_id=message.apply_id,
                content=message.content,
                sender_type=message.sender_type,
                sent_time=message.sent_time
            )

    async def get_chat_messages(self, apply_id: int) -> List[ChatMessage]:
        """获取投递相关的聊天记录"""
        async with self.get_db() as db:
            cursor = await db.execute(
                """SELECT * FROM chat_messages
                   WHERE apply_id = ?
                   ORDER BY sent_time""",
                (apply_id,)
            )
            rows = await cursor.fetchall()
            return [ChatMessage(**dict(row)) for row in rows]

    # ============== 统计查询 ==============

    async def get_stats_overview(self) -> Dict[str, Any]:
        """获取总览统计"""
        async with self.get_db() as db:
            # 总投递数
            cursor = await db.execute("SELECT COUNT(*) FROM job_applies")
            total = (await cursor.fetchone())[0]

            # 各状态数量
            cursor = await db.execute(
                """SELECT status, COUNT(*) as count
                   FROM job_applies
                   GROUP BY status"""
            )
            status_counts = {row[0]: row[1] for row in await cursor.fetchall()}

            # 计算比率
            replied = status_counts.get('replied', 0) +                      status_counts.get('interview_invited', 0) +                      status_counts.get('interview_completed', 0) +                      status_counts.get('offer', 0)

            interview = status_counts.get('interview_invited', 0) +                        status_counts.get('interview_completed', 0) +                        status_counts.get('offer', 0)

            offer = status_counts.get('offer', 0)

            return {
                'total_applies': total,
                'status_counts': status_counts,
                'reply_rate': replied / total if total > 0 else 0,
                'interview_rate': interview / total if total > 0 else 0,
                'offer_rate': offer / total if total > 0 else 0
            }

    # ============== 辅助方法 ==============

    def _row_to_apply(self, row: aiosqlite.Row) -> JobApply:
        """将数据库行转换为 JobApply 对象"""
        data = dict(row)

        # 构建公司对象
        company = None
        if data.get('company_name'):
            company = Company(
                id=data.get('company_id'),
                name=data.get('company_name'),
                scale=data.get('scale'),
                industry=data.get('industry'),
                finance_stage=data.get('finance_stage'),
                address=data.get('address')
            )

        # 构建HR对象
        hr = None
        if data.get('hr_name'):
            hr = HR(
                id=data.get('hr_id'),
                name=data.get('hr_name'),
                title=data.get('hr_title'),
                active_status=data.get('active_status'),
                reply_rate=data.get('reply_rate')
            )

        return JobApply(
            id=data['id'],
            boss_job_id=data.get('boss_job_id'),
            job_title=data['job_title'],
            salary_range=data.get('salary_range'),
            salary_min=data.get('salary_min'),
            salary_max=data.get('salary_max'),
            location=data.get('location'),
            apply_time=data['apply_time'],
            status=data['status'],
            company_id=data.get('company_id'),
            hr_id=data.get('hr_id'),
            company=company,
            hr=hr
        )


# 全局数据库实例
db = Database()
