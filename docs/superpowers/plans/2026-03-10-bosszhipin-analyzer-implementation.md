# Boss 直聘求职反馈分析系统 - 实施计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个完整的 boss 直聘求职反馈分析系统，包含浏览器插件数据采集、Python 后端存储分析、CLI 工具和 Web 仪表板。

**架构:** 浏览器插件捕获数据 → FastAPI 后端接收存储 → SQLite + JSON 缓存 → CLI/Web 展示分析结果。所有组件本地运行，保护隐私。

**技术栈:** Python 3.11+, FastAPI, aiosqlite, pandas, typer, rich, JavaScript (Manifest V3), Chart.js

---

## 文件结构规划

```
bosszhipin/
├── plugin/                     # 浏览器插件 (Chrome/Firefox)
│   ├── manifest.json           # 插件配置
│   ├── content.js              # 页面内容监听脚本
│   ├── extractor.js            # 数据提取逻辑
│   ├── api-client.js           # 与后端 API 通信
│   └── popup.html              # 插件弹窗界面
├── server/                     # Python 后端服务
│   ├── __init__.py
│   ├── main.py                 # FastAPI 应用入口
│   ├── config.py               # 配置管理
│   ├── models.py               # Pydantic 数据模型
│   ├── database.py             # 数据库操作 (SQLite)
│   ├── cache.py                # JSON 缓存管理
│   ├── analyzer.py             # 数据分析引擎
│   └── cli.py                  # CLI 工具入口
├── dashboard/                  # Web 仪表板 (纯前端)
│   ├── index.html              # 主页面
│   ├── css/
│   │   └── style.css           # 样式文件
│   └── js/
│       ├── api.js              # API 客户端
│       ├── charts.js           # 图表渲染
│       └── app.js              # 主应用逻辑
├── tests/                      # 测试目录
│   ├── __init__.py
│   ├── test_database.py
│   ├── test_analyzer.py
│   └── test_api.py
├── data/                       # 数据存储 (gitignore)
│   ├── .gitkeep
│   └── cache/                  # JSON 缓存
├── requirements.txt            # Python 依赖
├── .gitignore
└── README.md                   # 使用说明
```

---

## Chunk 1: 项目基础结构

### Task 1: 创建项目基础文件

**Files:**
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `README.md`
- Create: `data/.gitkeep`
- Create: `data/cache/.gitkeep`

- [ ] **Step 1: 创建 .gitignore**

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/

# Data files (user data, don't commit)
data/*.db
data/*.sqlite
data/cache/*.json

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
```

- [ ] **Step 2: 创建 requirements.txt**

```
# Web Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0

# Database
aiosqlite==0.19.0

# Data Analysis
pandas==2.2.0
numpy==1.26.3

# CLI
click==8.1.7
rich==13.7.0
typer==0.9.0

# Utils
python-dateutil==2.8.2
pydantic==2.5.3

# Dev & Test
pytest==7.4.4
pytest-asyncio==0.23.3
httpx==0.26.0
```

- [ ] **Step 3: 创建基础 README.md**

```markdown
# Boss 直聘求职反馈分析系统

自动捕获和分析 boss 直聘投递反馈数据，帮助优化求职策略。

## 功能特性

- 浏览器插件自动捕获投递数据
- 多维度统计分析（时间、公司、职位、HR）
- CLI 快速查看关键指标
- Web 仪表板可视化分析
- 纯本地存储，保护隐私

## 快速开始

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 启动后端服务

```bash
python -m server.main
```

### 3. 安装浏览器插件

1. 打开 Chrome/Firefox 扩展管理页面
2. 开启"开发者模式"
3. 加载已解压的扩展程序，选择 `plugin/` 目录

### 4. 使用 CLI 查看统计

```bash
python -m server.cli stats
```

### 5. 打开 Web 仪表板

访问 http://localhost:8765/dashboard/

## 项目结构

- `plugin/` - 浏览器插件
- `server/` - Python 后端服务
- `dashboard/` - Web 仪表板
- `data/` - 本地数据存储

## 数据隐私

所有数据仅存储在本地，不上传任何云端服务。
```

- [ ] **Step 4: 创建目录占位文件**

```bash
touch data/.gitkeep
touch data/cache/.gitkeep
```

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "chore: initialize project structure"
```

---

## Chunk 2: 数据库层

### Task 2: 创建数据库模型和连接

**Files:**
- Create: `server/__init__.py`
- Create: `server/config.py`
- Create: `server/models.py`
- Create: `server/database.py`
- Create: `tests/test_database.py`

- [ ] **Step 1: 创建 config.py**

```python
"""配置管理"""
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 数据目录
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"

# 数据库路径
DATABASE_PATH = DATA_DIR / "bosszhipin.db"

# API 配置
API_HOST = "127.0.0.1"
API_PORT = 8765
API_PREFIX = "/api/v1"

# 确保目录存在
DATA_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)
```

- [ ] **Step 2: 创建 models.py (Pydantic 模型)**

```python
"""数据模型定义"""
from datetime import datetime
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


class ApplyStatus(str, Enum):
    """投递状态枚举"""
    APPLIED = "applied"           # 已投递
    READ = "read"                 # 对方已读
    REPLIED = "replied"           # HR回复
    INTERVIEW_INVITED = "interview_invited"  # 约面试
    INTERVIEW_COMPLETED = "interview_completed"  # 面试完成
    REJECTED = "rejected"         # 不合适
    OFFER = "offer"               # 录用
    NO_RESPONSE = "no_response"   # 无回应


class CompanyBase(BaseModel):
    """公司基础信息"""
    name: str = Field(..., description="公司名称")
    scale: Optional[str] = Field(None, description="公司规模")
    industry: Optional[str] = Field(None, description="所属行业")
    finance_stage: Optional[str] = Field(None, description="融资阶段")
    address: Optional[str] = Field(None, description="公司地址")


class CompanyCreate(CompanyBase):
    pass


class Company(CompanyBase):
    """公司模型"""
    id: int

    class Config:
        from_attributes = True


class HRBase(BaseModel):
    """HR基础信息"""
    name: str = Field(..., description="HR姓名")
    title: Optional[str] = Field(None, description="HR职位")
    active_status: Optional[str] = Field(None, description="活跃状态")
    reply_rate: Optional[float] = Field(None, description="回复率")


class HRCreate(HRBase):
    pass


class HR(HRBase):
    """HR模型"""
    id: int

    class Config:
        from_attributes = True


class JobApplyBase(BaseModel):
    """投递记录基础信息"""
    boss_job_id: Optional[str] = Field(None, description="boss职位ID")
    job_title: str = Field(..., description="职位名称")
    salary_range: Optional[str] = Field(None, description="薪资范围文本")
    salary_min: Optional[int] = Field(None, description="薪资下限")
    salary_max: Optional[int] = Field(None, description="薪资上限")
    location: Optional[str] = Field(None, description="工作地点")
    apply_time: datetime = Field(..., description="投递时间")
    status: ApplyStatus = Field(default=ApplyStatus.APPLIED, description="当前状态")


class JobApplyCreate(JobApplyBase):
    company: Optional[CompanyCreate] = None
    hr: Optional[HRCreate] = None


class JobApply(JobApplyBase):
    """投递记录模型"""
    id: int
    company_id: Optional[int] = None
    hr_id: Optional[int] = None
    company: Optional[Company] = None
    hr: Optional[HR] = None

    class Config:
        from_attributes = True


class ChatMessageBase(BaseModel):
    """聊天消息基础信息"""
    content: str = Field(..., description="消息内容")
    sender_type: str = Field(..., description="发送方: me/hr/system")
    sent_time: datetime = Field(..., description="发送时间")


class ChatMessageCreate(ChatMessageBase):
    apply_id: int = Field(..., description="关联投递记录ID")


class ChatMessage(ChatMessageBase):
    """聊天消息模型"""
    id: int
    apply_id: int

    class Config:
        from_attributes = True


class StatsOverview(BaseModel):
    """总览统计"""
    total_applies: int
    status_counts: dict
    reply_rate: float
    interview_rate: float
    offer_rate: float
```

- [ ] **Step 3: 创建 database.py**

```python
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

            # 检查是否已存在相同投递
            if apply.boss_job_id:
                cursor = await db.execute(
                    "SELECT id FROM job_applies WHERE boss_job_id = ?",
                    (apply.boss_job_id,)
                )
                existing = await cursor.fetchone()
                if existing:
                    # 更新状态
                    await db.execute(
                        """UPDATE job_applies
                           SET status = ?, updated_at = ?
                           WHERE id = ?""",
                        (apply.status, datetime.now(), existing['id'])
                    )
                    await db.commit()

                    # 返回更新后的记录
                    cursor = await db.execute(
                        "SELECT * FROM job_applies WHERE id = ?",
                        (existing['id'],)
                    )
                    row = await cursor.fetchone()
                    return JobApply(**dict(row))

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
            replied = status_counts.get('replied', 0) + \
                     status_counts.get('interview_invited', 0) + \
                     status_counts.get('interview_completed', 0) + \
                     status_counts.get('offer', 0)

            interview = status_counts.get('interview_invited', 0) + \
                       status_counts.get('interview_completed', 0) + \
                       status_counts.get('offer', 0)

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
```

- [ ] **Step 4: 创建测试文件 test_database.py**

```python
"""数据库测试"""
import pytest
import asyncio
from datetime import datetime
from server.database import Database
from server.models import (
    CompanyCreate, HRCreate, JobApplyCreate,
    ChatMessageCreate, ApplyStatus
)


@pytest.fixture
async def test_db(tmp_path):
    """创建测试数据库"""
    db_path = tmp_path / "test.db"
    database = Database(str(db_path))
    await database.init()
    return database


@pytest.mark.asyncio
async def test_init_database(test_db):
    """测试数据库初始化"""
    db = await test_db
    assert db is not None


@pytest.mark.asyncio
async def test_create_company(test_db):
    """测试创建公司"""
    db = await test_db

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
    db = await test_db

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
    db = await test_db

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
    db = await test_db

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
```

- [ ] **Step 5: 运行测试**

```bash
cd F:/SK/AI_test/bosszhipin
python -m pytest tests/test_database.py -v
```

Expected: All tests PASS

- [ ] **Step 6: Commit**

```bash
git add server/ tests/
git commit -m "feat: add database models and operations"
```

---

## Chunk 3: FastAPI 后端服务

### Task 3: 创建 FastAPI 应用

**Files:**
- Create: `server/main.py`
- Create: `tests/test_api.py`

- [ ] **Step 1: 创建 main.py**

```python
"""FastAPI 应用入口"""
from contextlib import asynccontextmanager
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .config import API_PREFIX, BASE_DIR
from .database import db
from .models import (
    JobApply, JobApplyCreate, ChatMessage, ChatMessageCreate,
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
        stats = await db.get_stats_overview()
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
    from .config import API_HOST, API_PORT

    uvicorn.run(
        "server.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )
```

- [ ] **Step 2: 创建 API 测试**

```python
"""API 测试"""
import pytest
from datetime import datetime
from httpx import AsyncClient, ASGITransport
from server.main import app
from server.models import ApplyStatus


@pytest.fixture
async def client():
    """创建测试客户端"""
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
```

- [ ] **Step 3: 运行 API 测试**

```bash
python -m pytest tests/test_api.py -v
```

Expected: All tests PASS

- [ ] **Step 4: 手动测试服务启动**

```bash
python -m server.main
```

在另一个终端测试：
```bash
curl http://localhost:8765/health
```

Expected: `{"status":"ok","timestamp":"..."}`

- [ ] **Step 5: Commit**

```bash
git add server/main.py tests/test_api.py
git commit -m "feat: add FastAPI backend service"
```

---

## Chunk 4: CLI 工具

### Task 4: 创建命令行工具

**Files:**
- Create: `server/cli.py`

- [ ] **Step 1: 创建 cli.py**

```python
"""CLI 工具入口"""
import asyncio
from typing import Optional
from datetime import datetime, timedelta

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from .database import db
from .config import DATABASE_PATH


app = typer.Typer(help="Boss 直聘求职反馈分析 CLI")
console = Console()


def init_db():
    """初始化数据库"""
    asyncio.run(db.init())


@app.command()
def stats(
    days: Optional[int] = typer.Option(None, "--days", "-d", help="最近 N 天的统计")
):
    """查看投递统计总览"""
    init_db()

    async def _get_stats():
        return await db.get_stats_overview()

    with console.status("[bold green]正在加载统计数据..."):
        stats_data = asyncio.run(_get_stats())

    # 总览面板
    total = stats_data['total_applies']
    reply_rate = stats_data['reply_rate'] * 100
    interview_rate = stats_data['interview_rate'] * 100
    offer_rate = stats_data['offer_rate'] * 100

    overview = Panel(
        f"[bold]总投递数:[/bold] {total}\n"
        f"[bold]回复率:[/bold] {reply_rate:.1f}%\n"
        f"[bold]面试率:[/bold] {interview_rate:.1f}%\n"
        f"[bold]录用率:[/bold] {offer_rate:.1f}%",
        title="投递总览",
        border_style="blue"
    )
    console.print(overview)

    # 状态分布表
    table = Table(title="状态分布")
    table.add_column("状态", style="cyan")
    table.add_column("数量", justify="right", style="magenta")
    table.add_column("占比", justify="right", style="green")

    status_names = {
        'applied': '已投递',
        'read': '对方已读',
        'replied': 'HR回复',
        'interview_invited': '约面试',
        'interview_completed': '面试完成',
        'rejected': '不合适',
        'offer': '录用',
        'no_response': '无回应'
    }

    for status, count in sorted(
        stats_data['status_counts'].items(),
        key=lambda x: x[1],
        reverse=True
    ):
        name = status_names.get(status, status)
        percentage = (count / total * 100) if total > 0 else 0
        table.add_row(name, str(count), f"{percentage:.1f}%")

    console.print(table)


@app.command()
def list(
    status: Optional[str] = typer.Option(None, "--status", "-s", help="按状态筛选"),
    limit: int = typer.Option(20, "--limit", "-n", help="显示数量"),
    recent: bool = typer.Option(False, "--recent", "-r", help="只显示最近7天")
):
    """查看投递记录列表"""
    init_db()

    async def _get_list():
        from .models import ApplyStatus
        status_enum = None
        if status:
            try:
                status_enum = ApplyStatus(status)
            except ValueError:
                console.print(f"[red]无效的状态: {status}[/red]")
                return []
        return await db.get_applies(status=status_enum, limit=limit)

    with console.status("[bold green]正在加载投递记录..."):
        applies = asyncio.run(_get_list())

    if not applies:
        console.print("[yellow]暂无投递记录[/yellow]")
        return

    table = Table(title=f"投递记录 (共 {len(applies)} 条)")
    table.add_column("ID", style="dim", width=6)
    table.add_column("职位", style="cyan")
    table.add_column("公司", style="blue")
    table.add_column("薪资", style="green")
    table.add_column("状态", style="magenta")
    table.add_column("投递时间", style="yellow")

    status_colors = {
        'applied': 'white',
        'read': 'blue',
        'replied': 'green',
        'interview_invited': 'cyan',
        'interview_completed': 'bright_cyan',
        'rejected': 'red',
        'offer': 'bright_green',
        'no_response': 'dim'
    }

    status_names = {
        'applied': '已投递',
        'read': '已读',
        'replied': '已回复',
        'interview_invited': '约面试',
        'interview_completed': '已面试',
        'rejected': '不合适',
        'offer': '录用',
        'no_response': '无回应'
    }

    for apply in applies:
        company_name = apply.company.name if apply.company else "未知"
        status_name = status_names.get(apply.status, apply.status)
        status_color = status_colors.get(apply.status, 'white')

        table.add_row(
            str(apply.id),
            apply.job_title[:20] + "..." if len(apply.job_title) > 20 else apply.job_title,
            company_name[:15] + "..." if len(company_name) > 15 else company_name,
            apply.salary_range or "-",
            f"[{status_color}]{status_name}[/{status_color}]",
            apply.apply_time.strftime("%m-%d %H:%M")
        )

    console.print(table)


@app.command()
def db_info():
    """查看数据库信息"""
    console.print(Panel(
        f"[bold]数据库路径:[/bold] {DATABASE_PATH}\n"
        f"[bold]文件大小:[/bold] {DATABASE_PATH.stat().st_size / 1024:.1f} KB"
        if DATABASE_PATH.exists() else "[yellow]数据库尚未创建[/yellow]",
        title="数据库信息",
        border_style="green"
    ))


@app.command()
def init():
    """初始化数据库"""
    with console.status("[bold green]正在初始化数据库..."):
        init_db()
    console.print("[green]数据库初始化完成！[/green]")


if __name__ == "__main__":
    app()
```

- [ ] **Step 2: 测试 CLI 命令**

```bash
# 初始化数据库
python -m server.cli init

# 查看统计
python -m server.cli stats

# 查看投递列表
python -m server.cli list

# 查看数据库信息
python -m server.cli db-info
```

- [ ] **Step 3: Commit**

```bash
git add server/cli.py
git commit -m "feat: add CLI tool with rich output"
```

---

## Chunk 5: 浏览器插件

### Task 5: 创建浏览器插件基础结构

**Files:**
- Create: `plugin/manifest.json`
- Create: `plugin/content.js`
- Create: `plugin/extractor.js`
- Create: `plugin/api-client.js`
- Create: `plugin/popup.html`

- [ ] **Step 1: 创建 manifest.json**

```json
{
  "manifest_version": 3,
  "name": "BossZhipin Analyzer",
  "version": "1.0.0",
  "description": "自动捕获和分析 boss 直聘投递数据",
  "permissions": [
    "activeTab",
    "storage"
  ],
  "host_permissions": [
    "https://www.zhipin.com/*",
    "http://localhost:8765/*"
  ],
  "content_scripts": [
    {
      "matches": [
        "https://www.zhipin.com/web/geek/chat*"
      ],
      "js": [
        "extractor.js",
        "api-client.js",
        "content.js"
      ],
      "run_at": "document_idle"
    }
  ],
  "action": {
    "default_popup": "popup.html",
    "default_title": "BossZhipin Analyzer"
  },
  "icons": {
    "16": "icon16.png",
    "48": "icon48.png",
    "128": "icon128.png"
  }
}
```

- [ ] **Step 2: 创建 extractor.js**

```javascript
/**
 * 数据提取模块
 * 负责从 boss 直聘页面提取结构化数据
 */

const Extractor = {
    /**
     * 提取沟通列表中的所有投递信息
     */
    extractChatList() {
        const items = [];
        const chatItems = document.querySelectorAll('.chat-item');

        chatItems.forEach(item => {
            try {
                const apply = this.extractChatItem(item);
                if (apply) {
                    items.push(apply);
                }
            } catch (e) {
                console.error('提取单个项目失败:', e);
            }
        });

        return items;
    },

    /**
     * 提取单个沟通项目
     */
    extractChatItem(item) {
        // 职位名称
        const jobTitleEl = item.querySelector('.job-name, .title-text');
        if (!jobTitleEl) return null;

        const jobTitle = jobTitleEl.textContent.trim();

        // 公司名称
        const companyEl = item.querySelector('.company-name, .sub-title');
        const companyName = companyEl ? companyEl.textContent.trim() : '';

        // 薪资
        const salaryEl = item.querySelector('.salary');
        const salaryRange = salaryEl ? salaryEl.textContent.trim() : '';

        // 解析薪资范围
        const { salaryMin, salaryMax } = this.parseSalary(salaryRange);

        // 地点
        const locationEl = item.querySelector('.location');
        const location = locationEl ? locationEl.textContent.trim() : '';

        // 状态
        const statusEl = item.querySelector('.status, .badge');
        const statusText = statusEl ? statusEl.textContent.trim() : '';
        const status = this.parseStatus(statusText);

        // HR 信息
        const hrEl = item.querySelector('.hr-name, .name');
        const hrName = hrEl ? hrEl.textContent.trim() : '';

        // 时间
        const timeEl = item.querySelector('.time');
        const timeText = timeEl ? timeEl.textContent.trim() : '';
        const applyTime = this.parseTime(timeText);

        return {
            job_title: jobTitle,
            company: {
                name: companyName
            },
            hr: {
                name: hrName
            },
            salary_range: salaryRange,
            salary_min: salaryMin,
            salary_max: salaryMax,
            location: location,
            status: status,
            apply_time: applyTime.toISOString()
        };
    },

    /**
     * 解析薪资字符串
     * 支持格式: "15-25K", "20K-35K", "25K", "面议"
     */
    parseSalary(salaryStr) {
        if (!salaryStr || salaryStr.includes('面议')) {
            return { salaryMin: null, salaryMax: null };
        }

        // 提取数字
        const matches = salaryStr.match(/(\d+)[^\d]*(\d*)/);
        if (!matches) {
            return { salaryMin: null, salaryMax: null };
        }

        let min = parseInt(matches[1]);
        let max = matches[2] ? parseInt(matches[2]) : min;

        // 如果是 K 单位，转换为数值
        if (salaryStr.includes('K') || salaryStr.includes('k')) {
            min *= 1000;
            max *= 1000;
        }

        return { salaryMin: min, salaryMax: max };
    },

    /**
     * 解析状态文本
     */
    parseStatus(statusText) {
        const statusMap = {
            '已投递': 'applied',
            '对方已读': 'read',
            '已读': 'read',
            'HR回复': 'replied',
            '已回复': 'replied',
            '约面试': 'interview_invited',
            '面试': 'interview_invited',
            '不合适': 'rejected',
            '录用': 'offer',
            'Offer': 'offer'
        };

        for (const [key, value] of Object.entries(statusMap)) {
            if (statusText.includes(key)) {
                return value;
            }
        }

        return 'applied';
    },

    /**
     * 解析时间文本
     */
    parseTime(timeText) {
        const now = new Date();

        if (!timeText) {
            return now;
        }

        // "今天 10:30"
        if (timeText.includes('今天')) {
            const timeMatch = timeText.match(/(\d{1,2}):(\d{2})/);
            if (timeMatch) {
                now.setHours(parseInt(timeMatch[1]), parseInt(timeMatch[2]));
                return now;
            }
        }

        // "昨天"
        if (timeText.includes('昨天')) {
            now.setDate(now.getDate() - 1);
            return now;
        }

        // "03-10"
        const dateMatch = timeText.match(/(\d{2})-(\d{2})/);
        if (dateMatch) {
            const month = parseInt(dateMatch[1]) - 1;
            const day = parseInt(dateMatch[2]);
            now.setMonth(month, day);
            return now;
        }

        return now;
    },

    /**
     * 提取公司详情（在详情页）
     */
    extractCompanyDetail() {
        const scaleEl = document.querySelector('.company-scale, .scale');
        const industryEl = document.querySelector('.company-industry, .industry');
        const stageEl = document.querySelector('.company-stage, .finance-stage');

        return {
            scale: scaleEl ? scaleEl.textContent.trim() : '',
            industry: industryEl ? industryEl.textContent.trim() : '',
            finance_stage: stageEl ? stageEl.textContent.trim() : ''
        };
    },

    /**
     * 提取聊天记录
     */
    extractChatMessages() {
        const messages = [];
        const messageEls = document.querySelectorAll('.message-item, .chat-message');

        messageEls.forEach(el => {
            const isMe = el.classList.contains('me') || el.classList.contains('self');
            const contentEl = el.querySelector('.content, .text');
            const timeEl = el.querySelector('.time');

            if (contentEl) {
                messages.push({
                    content: contentEl.textContent.trim(),
                    sender_type: isMe ? 'me' : 'hr',
                    sent_time: timeEl ? timeEl.textContent.trim() : new Date().toISOString()
                });
            }
        });

        return messages;
    }
};

// 导出模块
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Extractor;
}
```

- [ ] **Step 3: 创建 api-client.js**

```javascript
/**
 * API 客户端
 * 负责与本地后端服务通信
 */

const APIClient = {
    BASE_URL: 'http://localhost:8765/api/v1',

    /**
     * 发送投递数据到后端
     */
    async sendApply(applyData) {
        try {
            const response = await fetch(`${this.BASE_URL}/applies`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(applyData)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('发送投递数据失败:', error);
            throw error;
        }
    },

    /**
     * 批量发送投递数据
     */
    async sendApplies(applyList) {
        const results = [];
        for (const apply of applyList) {
            try {
                const result = await this.sendApply(apply);
                results.push(result);
            } catch (error) {
                console.error('发送单个投递失败:', apply, error);
            }
        }
        return results;
    },

    /**
     * 获取统计数据
     */
    async getStats() {
        try {
            const response = await fetch(`${this.BASE_URL}/stats/overview`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('获取统计失败:', error);
            throw error;
        }
    },

    /**
     * 检查后端服务是否可用
     */
    async checkHealth() {
        try {
            const response = await fetch('http://localhost:8765/health', {
                method: 'GET',
                timeout: 3000
            });
            return response.ok;
        } catch (error) {
            return false;
        }
    }
};

// 导出模块
if (typeof module !== 'undefined' && module.exports) {
    module.exports = APIClient;
}
```

- [ ] **Step 4: 创建 content.js**

```javascript
/**
 * 内容脚本
 * 在 boss 直聘页面运行，监听数据变化并发送到后端
 */

(function() {
    'use strict';

    console.log('[BossZhipin Analyzer] 插件已加载');

    let lastData = null;
    let syncInterval = null;

    /**
     * 同步数据到后端
     */
    async function syncData() {
        try {
            // 检查后端是否可用
            const isHealthy = await APIClient.checkHealth();
            if (!isHealthy) {
                console.warn('[BossZhipin Analyzer] 后端服务未启动');
                return;
            }

            // 提取数据
            const applies = Extractor.extractChatList();

            if (applies.length === 0) {
                return;
            }

            // 检查数据是否有变化
            const currentData = JSON.stringify(applies);
            if (currentData === lastData) {
                return; // 数据未变化
            }

            console.log(`[BossZhipin Analyzer] 发现 ${applies.length} 条投递记录`);

            // 发送到后端
            const results = await APIClient.sendApplies(applies);
            console.log(`[BossZhipin Analyzer] 成功同步 ${results.length} 条记录`);

            // 更新最后数据
            lastData = currentData;

            // 显示提示
            showNotification(`已同步 ${results.length} 条投递记录`);

        } catch (error) {
            console.error('[BossZhipin Analyzer] 同步失败:', error);
        }
    }

    /**
     * 显示通知
     */
    function showNotification(message) {
        // 检查是否已有通知元素
        let notif = document.getElementById('boss-analyzer-notif');

        if (!notif) {
            notif = document.createElement('div');
            notif.id = 'boss-analyzer-notif';
            notif.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                background: #00b578;
                color: white;
                padding: 12px 20px;
                border-radius: 8px;
                font-size: 14px;
                z-index: 999999;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                transition: opacity 0.3s;
            `;
            document.body.appendChild(notif);
        }

        notif.textContent = message;
        notif.style.opacity = '1';

        // 3秒后隐藏
        setTimeout(() => {
            notif.style.opacity = '0';
        }, 3000);
    }

    /**
     * 初始化
     */
    function init() {
        console.log('[BossZhipin Analyzer] 初始化...');

        // 立即同步一次
        syncData();

        // 定期同步（每30秒）
        syncInterval = setInterval(syncData, 30000);

        // 监听页面变化（使用 MutationObserver）
        const observer = new MutationObserver((mutations) => {
            // 检查是否有新的聊天项
            const hasNewItems = mutations.some(mutation => {
                return Array.from(mutation.addedNodes).some(node => {
                    return node.classList && node.classList.contains('chat-item');
                });
            });

            if (hasNewItems) {
                console.log('[BossZhipin Analyzer] 检测到新数据，准备同步');
                // 延迟同步，等待数据渲染完成
                setTimeout(syncData, 1000);
            }
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        console.log('[BossZhipin Analyzer] 初始化完成');
    }

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // 页面卸载时清理
    window.addEventListener('beforeunload', () => {
        if (syncInterval) {
            clearInterval(syncInterval);
        }
    });

})();
```

- [ ] **Step 5: 创建 popup.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BossZhipin Analyzer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            width: 320px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
        }

        .header {
            background: linear-gradient(135deg, #00b578 0%, #00a060 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }

        .header h1 {
            font-size: 18px;
            margin-bottom: 5px;
        }

        .header p {
            font-size: 12px;
            opacity: 0.9;
        }

        .status {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            margin-top: 10px;
            font-size: 12px;
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #ff4d4f;
        }

        .status-dot.connected {
            background: #52c41a;
        }

        .content {
            padding: 15px;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 15px;
        }

        .stat-card {
            background: white;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }

        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #00b578;
        }

        .stat-label {
            font-size: 12px;
            color: #666;
            margin-top: 5px;
        }

        .actions {
            display: flex;
            gap: 10px;
        }

        .btn {
            flex: 1;
            padding: 12px;
            border: none;
            border-radius: 6px;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.2s;
        }

        .btn-primary {
            background: #00b578;
            color: white;
        }

        .btn-primary:hover {
            background: #00a060;
        }

        .btn-secondary {
            background: white;
            color: #333;
            border: 1px solid #ddd;
        }

        .btn-secondary:hover {
            background: #f5f5f5;
        }

        .info {
            margin-top: 15px;
            padding: 10px;
            background: #e6f7ff;
            border-radius: 6px;
            font-size: 12px;
            color: #666;
        }

        .loading {
            text-align: center;
            padding: 20px;
            color: #999;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>BossZhipin Analyzer</h1>
        <p>求职反馈分析助手</p>
        <div class="status">
            <span class="status-dot" id="status-dot"></span>
            <span id="status-text">检查连接中...</span>
        </div>
    </div>

    <div class="content">
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value" id="total-count">-</div>
                <div class="stat-label">总投递</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="reply-rate">-%</div>
                <div class="stat-label">回复率</div>
            </div>
        </div>

        <div class="actions">
            <button class="btn btn-primary" id="btn-sync">立即同步</button>
            <button class="btn btn-secondary" id="btn-dashboard">查看详情</button>
        </div>

        <div class="info">
            💡 提示：打开 boss 直聘沟通页面，数据会自动同步
        </div>
    </div>

    <script>
        // 检查后端连接状态
        async function checkConnection() {
            try {
                const response = await fetch('http://localhost:8765/health');
                const connected = response.ok;

                const dot = document.getElementById('status-dot');
                const text = document.getElementById('status-text');

                if (connected) {
                    dot.classList.add('connected');
                    text.textContent = '已连接';
                    loadStats();
                } else {
                    dot.classList.remove('connected');
                    text.textContent = '未连接';
                }
            } catch (error) {
                document.getElementById('status-dot').classList.remove('connected');
                document.getElementById('status-text').textContent = '服务未启动';
            }
        }

        // 加载统计数据
        async function loadStats() {
            try {
                const response = await fetch('http://localhost:8765/api/v1/stats/overview');
                const data = await response.json();

                document.getElementById('total-count').textContent = data.total_applies;
                document.getElementById('reply-rate').textContent =
                    (data.reply_rate * 100).toFixed(1) + '%';
            } catch (error) {
                console.error('加载统计失败:', error);
            }
        }

        // 同步按钮
        document.getElementById('btn-sync').addEventListener('click', () => {
            // 向当前标签页发送同步消息
            chrome.tabs.query({active: true, currentWindow: true}, (tabs) => {
                if (tabs[0] && tabs[0].url.includes('zhipin.com')) {
                    chrome.tabs.sendMessage(tabs[0].id, {action: 'sync'});
                } else {
                    alert('请先打开 boss 直聘沟通页面');
                }
            });
        });

        // 仪表板按钮
        document.getElementById('btn-dashboard').addEventListener('click', () => {
            chrome.tabs.create({url: 'http://localhost:8765/dashboard/'});
        });

        // 初始化
        checkConnection();
    </script>
</body>
</html>
```

- [ ] **Step 6: Commit**

```bash
git add plugin/
git commit -m "feat: add browser extension for data collection"
```

---

## Chunk 6: Web 仪表板

### Task 6: 创建 Web 仪表板

**Files:**
- Create: `dashboard/css/style.css`
- Create: `dashboard/js/api.js`
- Create: `dashboard/js/charts.js`
- Create: `dashboard/js/app.js`
- Create: `dashboard/index.html`

- [ ] **Step 1: 创建 style.css**

```css
/* 基础样式 */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --primary: #00b578;
    --primary-dark: #00a060;
    --secondary: #1890ff;
    --success: #52c41a;
    --warning: #faad14;
    --error: #ff4d4f;
    --text: #262626;
    --text-secondary: #595959;
    --border: #d9d9d9;
    --bg: #f5f5f5;
    --card-bg: #ffffff;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
}

/* 布局 */
.container {
    max-width: 1400px;
    margin: 0 auto;
    padding: 20px;
}

/* 头部 */
.header {
    background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
    color: white;
    padding: 30px 0;
    margin-bottom: 30px;
}

.header h1 {
    font-size: 28px;
    font-weight: 600;
}

.header p {
    opacity: 0.9;
    margin-top: 5px;
}

/* 统计卡片 */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 20px;
    margin-bottom: 30px;
}

.stat-card {
    background: var(--card-bg);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 16px rgba(0,0,0,0.12);
}

.stat-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
}

.stat-icon {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
}

.stat-icon.blue { background: #e6f7ff; }
.stat-icon.green { background: #f6ffed; }
.stat-icon.orange { background: #fff7e6; }
.stat-icon.red { background: #fff1f0; }

.stat-title {
    font-size: 14px;
    color: var(--text-secondary);
}

.stat-value {
    font-size: 32px;
    font-weight: 700;
    color: var(--text);
}

.stat-change {
    font-size: 13px;
    margin-top: 8px;
}

.stat-change.positive { color: var(--success); }
.stat-change.negative { color: var(--error); }

/* 图表卡片 */
.chart-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
    gap: 20px;
    margin-bottom: 30px;
}

.chart-card {
    background: var(--card-bg);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.chart-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.chart-title {
    font-size: 16px;
    font-weight: 600;
}

.chart-container {
    position: relative;
    height: 300px;
}

/* 表格 */
.table-card {
    background: var(--card-bg);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th, td {
    padding: 12px 16px;
    text-align: left;
    border-bottom: 1px solid var(--border);
}

th {
    font-weight: 600;
    color: var(--text-secondary);
    font-size: 13px;
    text-transform: uppercase;
}

tr:hover {
    background: #fafafa;
}

/* 状态标签 */
.status-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
}

.status-badge.applied { background: #f0f0f0; color: #595959; }
.status-badge.read { background: #e6f7ff; color: #1890ff; }
.status-badge.replied { background: #f6ffed; color: #52c41a; }
.status-badge.interview { background: #e6fffb; color: #13c2c2; }
.status-badge.offer { background: #f6ffed; color: #389e0d; }
.status-badge.rejected { background: #fff1f0; color: #cf1322; }

/* 加载状态 */
.loading {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 200px;
    color: var(--text-secondary);
}

.spinner {
    width: 40px;
    height: 40px;
    border: 3px solid var(--border);
    border-top-color: var(--primary);
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin-right: 12px;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* 响应式 */
@media (max-width: 768px) {
    .container {
        padding: 10px;
    }

    .stats-grid {
        grid-template-columns: 1fr;
    }

    .chart-grid {
        grid-template-columns: 1fr;
    }
}
```

- [ ] **Step 2: 创建 api.js**

```javascript
/**
 * API 客户端
 */
const API = {
    BASE_URL: '/api/v1',

    async request(endpoint, options = {}) {
        const url = `${this.BASE_URL}${endpoint}`;
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json'
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        return response.json();
    },

    // 统计数据
    getOverview() {
        return this.request('/stats/overview');
    },

    // 投递记录
    getApplies(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/applies?${query}`);
    },

    // 单个投递
    getApply(id) {
        return this.request(`/applies/${id}`);
    },

    // 聊天记录
    getChatMessages(applyId) {
        return this.request(`/chat-messages/${applyId}`);
    }
};
```

- [ ] **Step 3: 创建 charts.js**

```javascript
/**
 * 图表渲染模块
 */
const Charts = {
    // 状态分布饼图
    renderStatusPie(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');

        const labels = {
            'applied': '已投递',
            'read': '已读',
            'replied': '已回复',
            'interview_invited': '约面试',
            'interview_completed': '已面试',
            'rejected': '不合适',
            'offer': '录用',
            'no_response': '无回应'
        };

        const colors = {
            'applied': '#d9d9d9',
            'read': '#69c0ff',
            'replied': '#95de64',
            'interview_invited': '#5cdbd3',
            'interview_completed': '#36cfc9',
            'rejected': '#ff7875',
            'offer': '#73d13d',
            'no_response': '#bfbfbf'
        };

        const entries = Object.entries(data.status_counts || {})
            .filter(([_, count]) => count > 0)
            .sort((a, b) => b[1] - a[1]);

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: entries.map(([status, _]) => labels[status] || status),
                datasets: [{
                    data: entries.map(([_, count]) => count),
                    backgroundColor: entries.map(([status, _]) => colors[status] || '#999'),
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            padding: 15,
                            font: { size: 12 }
                        }
                    }
                }
            }
        });
    },

    // 趋势折线图
    renderTrendLine(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');

        // 生成最近30天的日期
        const dates = [];
        const today = new Date();
        for (let i = 29; i >= 0; i--) {
            const d = new Date(today);
            d.setDate(d.getDate() - i);
            dates.push(d.toISOString().split('T')[0]);
        }

        // 模拟数据（实际应从API获取）
        const applyData = dates.map(() => Math.floor(Math.random() * 5));
        const replyData = dates.map(() => Math.floor(Math.random() * 3));

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: dates.map(d => d.slice(5)), // 显示 MM-DD
                datasets: [
                    {
                        label: '投递数',
                        data: applyData,
                        borderColor: '#00b578',
                        backgroundColor: 'rgba(0, 181, 120, 0.1)',
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: '回复数',
                        data: replyData,
                        borderColor: '#1890ff',
                        backgroundColor: 'rgba(24, 144, 255, 0.1)',
                        fill: true,
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                plugins: {
                    legend: {
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                }
            }
        });
    },

    // 公司规模柱状图
    renderCompanyScaleBar(canvasId, data) {
        const ctx = document.getElementById(canvasId).getContext('2d');

        // 模拟数据
        const scales = ['0-20人', '20-99人', '100-499人', '500-999人', '1000人以上'];
        const rates = [15, 25, 35, 28, 20]; // 回复率

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: scales,
                datasets: [{
                    label: '回复率 (%)',
                    data: rates,
                    backgroundColor: '#00b578',
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: value => value + '%'
                        }
                    }
                }
            }
        });
    }
};
```

- [ ] **Step 4: 创建 app.js**

```javascript
/**
 * 主应用逻辑
 */
const App = {
    async init() {
        try {
            await this.loadOverview();
            await this.loadRecentApplies();
            this.initCharts();
        } catch (error) {
            console.error('初始化失败:', error);
            this.showError('加载数据失败，请刷新重试');
        }
    },

    async loadOverview() {
        const data = await API.getOverview();

        // 更新统计卡片
        document.getElementById('total-count').textContent = data.total_applies;
        document.getElementById('reply-rate').textContent =
            (data.reply_rate * 100).toFixed(1) + '%';
        document.getElementById('interview-rate').textContent =
            (data.interview_rate * 100).toFixed(1) + '%';
        document.getElementById('offer-count').textContent =
            data.status_counts?.offer || 0;

        return data;
    },

    async loadRecentApplies() {
        const applies = await API.getApplies({ limit: 10 });
        const tbody = document.getElementById('applies-table-body');

        const statusMap = {
            'applied': { text: '已投递', class: 'applied' },
            'read': { text: '已读', class: 'read' },
            'replied': { text: '已回复', class: 'replied' },
            'interview_invited': { text: '约面试', class: 'interview' },
            'interview_completed': { text: '已面试', class: 'interview' },
            'rejected': { text: '不合适', class: 'rejected' },
            'offer': { text: '录用', class: 'offer' },
            'no_response': { text: '无回应', class: 'applied' }
        };

        tbody.innerHTML = applies.map(apply => {
            const status = statusMap[apply.status] || { text: apply.status, class: '' };
            const company = apply.company?.name || '未知';

            return `
                <tr>
                    <td>${apply.job_title}</td>
                    <td>${company}</td>
                    <td>${apply.salary_range || '-'}</td>
                    <td><span class="status-badge ${status.class}">${status.text}</span></td>
                    <td>${new Date(apply.apply_time).toLocaleDateString()}</td>
                </tr>
            `;
        }).join('');
    },

    initCharts() {
        // 加载图表数据并渲染
        API.getOverview().then(data => {
            Charts.renderStatusPie('status-chart', data);
            Charts.renderTrendLine('trend-chart', data);
            Charts.renderCompanyScaleBar('company-chart', data);
        });
    },

    showError(message) {
        // 简单的错误提示
        alert(message);
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});
```

- [ ] **Step 5: 创建 index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BossZhipin Analyzer - 求职反馈分析</title>
    <link rel="stylesheet" href="css/style.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
</head>
<body>
    <!-- 头部 -->
    <header class="header">
        <div class="container">
            <h1>BossZhipin Analyzer</h1>
            <p>求职投递数据分析仪表板</p>
        </div>
    </header>

    <div class="container">
        <!-- 统计卡片 -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon blue">📮</div>
                    <div>
                        <div class="stat-title">总投递数</div>
                        <div class="stat-value" id="total-count">-</div>
                    </div>
                </div>
            </div>

            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon green">💬</div>
                    <div>
                        <div class="stat-title">回复率</div>
                        <div class="stat-value" id="reply-rate">-%</div>
                    </div>
                </div>
            </div>

            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon orange">🤝</div>
                    <div>
                        <div class="stat-title">面试率</div>
                        <div class="stat-value" id="interview-rate">-%</div>
                    </div>
                </div>
            </div>

            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon green">🎉</div>
                    <div>
                        <div class="stat-title">录用数</div>
                        <div class="stat-value" id="offer-count">-</div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 图表区域 -->
        <div class="chart-grid">
            <div class="chart-card">
                <div class="chart-header">
                    <h3 class="chart-title">状态分布</h3>
                </div>
                <div class="chart-container">
                    <canvas id="status-chart"></canvas>
                </div>
            </div>

            <div class="chart-card">
                <div class="chart-header">
                    <h3 class="chart-title">投递趋势 (30天)</h3>
                </div>
                <div class="chart-container">
                    <canvas id="trend-chart"></canvas>
                </div>
            </div>

            <div class="chart-card">
                <div class="chart-header">
                    <h3 class="chart-title">公司规模回复率</h3>
                </div>
                <div class="chart-container">
                    <canvas id="company-chart"></canvas>
                </div>
            </div>
        </div>

        <!-- 最近投递 -->
        <div class="table-card">
            <div class="chart-header">
                <h3 class="chart-title">最近投递</h3>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>职位</th>
                        <th>公司</th>
                        <th>薪资</th>
                        <th>状态</th>
                        <th>投递时间</th>
                    </tr>
                </thead>
                <tbody id="applies-table-body">
                    <tr>
                        <td colspan="5" class="loading">
                            <div class="spinner"></div>
                            加载中...
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>

    <!-- 脚本 -->
    <script src="js/api.js"></script>
    <script src="js/charts.js"></script>
    <script src="js/app.js"></script>
</body>
</html>
```

- [ ] **Step 6: 测试仪表板**

```bash
# 确保后端已启动
python -m server.main

# 访问仪表板
# 浏览器打开 http://localhost:8765/dashboard/
```

- [ ] **Step 7: Commit**

```bash
git add dashboard/
git commit -m "feat: add web dashboard with charts"
```

---

## Chunk 7: 缓存模块

### Task 7: 创建缓存管理模块

**Files:**
- Create: `server/cache.py`
- Create: `server/analyzer.py`

- [ ] **Step 1: 创建 cache.py**

```python
"""JSON 缓存管理模块"""
import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional, Dict
from functools import wraps

from .config import CACHE_DIR


class Cache:
    """文件缓存管理器"""

    def __init__(self, cache_dir: Path = CACHE_DIR):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._memory_cache: Dict[str, Any] = {}
        self._lock = asyncio.Lock()

    def _get_cache_path(self, key: str) -> Path:
        """获取缓存文件路径"""
        return self.cache_dir / f"{key}.json"

    async def get(self, key: str, max_age: Optional[int] = None) -> Optional[Any]:
        """
        获取缓存
        :param key: 缓存键
        :param max_age: 最大缓存时间（秒），None 表示永不过期
        """
        # 先检查内存缓存
        if key in self._memory_cache:
            return self._memory_cache[key]

        cache_path = self._get_cache_path(key)

        if not cache_path.exists():
            return None

        # 检查过期时间
        if max_age is not None:
            mtime = cache_path.stat().st_mtime
            if datetime.now().timestamp() - mtime > max_age:
                return None

        # 读取缓存
        try:
            async with self._lock:
                with open(cache_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

            # 存入内存缓存
            self._memory_cache[key] = data
            return data
        except (json.JSONDecodeError, IOError):
            return None

    async def set(self, key: str, data: Any) -> None:
        """设置缓存"""
        cache_path = self._get_cache_path(key)

        async with self._lock:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)

        # 更新内存缓存
        self._memory_cache[key] = data

    async def delete(self, key: str) -> None:
        """删除缓存"""
        cache_path = self._get_cache_path(key)

        if cache_path.exists():
            cache_path.unlink()

        # 清除内存缓存
        self._memory_cache.pop(key, None)

    async def clear(self) -> None:
        """清除所有缓存"""
        async with self._lock:
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()

        self._memory_cache.clear()

    def cached(self, key: str, max_age: Optional[int] = 3600):
        """
        缓存装饰器
        :param key: 缓存键
        :param max_age: 缓存时间（秒），默认1小时
        """
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # 尝试获取缓存
                cached_data = await self.get(key, max_age)
                if cached_data is not None:
                    return cached_data

                # 执行函数
                result = await func(*args, **kwargs)

                # 保存缓存
                await self.set(key, result)

                return result
            return wrapper
        return decorator


# 全局缓存实例
cache = Cache()
```

- [ ] **Step 2: 创建 analyzer.py**

```python
"""数据分析引擎"""
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any
from collections import defaultdict

from .database import db
from .cache import cache


class Analyzer:
    """数据分析器"""

    def __init__(self):
        self.db = db

    @cache.cached(key="overview_stats", max_age=300)  # 缓存5分钟
    async def get_overview_stats(self) -> Dict[str, Any]:
        """获取总览统计（带缓存）"""
        return await self.db.get_stats_overview()

    async def get_timeline_analysis(self, days: int = 30) -> Dict[str, Any]:
        """
        时间线分析
        """
        applies = await self.db.get_applies(limit=1000)

        if not applies:
            return {
                'daily_applies': [],
                'daily_replies': [],
                'avg_response_time': None
            }

        # 转换为 DataFrame
        df = pd.DataFrame([
            {
                'date': a.apply_time.date(),
                'status': a.status,
                'apply_time': a.apply_time
            }
            for a in applies
        ])

        # 每日投递数
        daily_applies = df.groupby('date').size().to_dict()

        # 每日回复数
        replied_statuses = ['replied', 'interview_invited', 'interview_completed', 'offer']
        daily_replies = df[df['status'].isin(replied_statuses)].groupby('date').size().to_dict()

        # 填充日期
        date_range = pd.date_range(end=datetime.now().date(), periods=days)
        daily_applies_filled = [
            {'date': d.strftime('%Y-%m-%d'), 'count': daily_applies.get(d, 0)}
            for d in date_range
        ]
        daily_replies_filled = [
            {'date': d.strftime('%Y-%m-%d'), 'count': daily_replies.get(d, 0)}
            for d in date_range
        ]

        return {
            'daily_applies': daily_applies_filled,
            'daily_replies': daily_replies_filled,
            'avg_response_time': None  # TODO: 需要聊天记录数据计算
        }

    async def get_company_analysis(self) -> Dict[str, Any]:
        """
        公司维度分析
        """
        applies = await self.db.get_applies(limit=1000)

        if not applies:
            return {
                'by_scale': {},
                'by_industry': {},
                'by_finance_stage': {}
            }

        # 按公司规模分析
        scale_stats = defaultdict(lambda: {'total': 0, 'replied': 0})
        industry_stats = defaultdict(lambda: {'total': 0, 'replied': 0})
        stage_stats = defaultdict(lambda: {'total': 0, 'replied': 0})

        replied_statuses = {'replied', 'interview_invited', 'interview_completed', 'offer'}

        for apply in applies:
            if apply.company:
                # 规模
                if apply.company.scale:
                    scale_stats[apply.company.scale]['total'] += 1
                    if apply.status in replied_statuses:
                        scale_stats[apply.company.scale]['replied'] += 1

                # 行业
                if apply.company.industry:
                    industry_stats[apply.company.industry]['total'] += 1
                    if apply.status in replied_statuses:
                        industry_stats[apply.company.industry]['replied'] += 1

                # 融资阶段
                if apply.company.finance_stage:
                    stage_stats[apply.company.finance_stage]['total'] += 1
                    if apply.status in replied_statuses:
                        stage_stats[apply.company.finance_stage]['replied'] += 1

        # 计算回复率
        def calc_rate(stats):
            return {
                k: {
                    'total': v['total'],
                    'replied': v['replied'],
                    'rate': v['replied'] / v['total'] if v['total'] > 0 else 0
                }
                for k, v in stats.items()
            }

        return {
            'by_scale': calc_rate(scale_stats),
            'by_industry': calc_rate(industry_stats),
            'by_finance_stage': calc_rate(stage_stats)
        }

    async def get_salary_analysis(self) -> Dict[str, Any]:
        """
        薪资维度分析
        """
        applies = await self.db.get_applies(limit=1000)

        # 过滤有薪资数据的记录
        salary_applies = [a for a in applies if a.salary_min is not None]

        if not salary_applies:
            return {'ranges': []}

        # 定义薪资区间
        ranges = [
            (0, 10000, '10K以下'),
            (10000, 20000, '10-20K'),
            (20000, 30000, '20-30K'),
            (30000, 50000, '30-50K'),
            (50000, float('inf'), '50K以上')
        ]

        range_stats = []
        replied_statuses = {'replied', 'interview_invited', 'interview_completed', 'offer'}

        for min_sal, max_sal, label in ranges:
            range_applies = [
                a for a in salary_applies
                if min_sal <= a.salary_min < max_sal
            ]

            total = len(range_applies)
            replied = sum(1 for a in range_applies if a.status in replied_statuses)

            range_stats.append({
                'range': label,
                'total': total,
                'replied': replied,
                'rate': replied / total if total > 0 else 0
            })

        return {'ranges': range_stats}


# 全局分析器实例
analyzer = Analyzer()
```

- [ ] **Step 3: 更新 main.py 添加分析接口**

在 `server/main.py` 中添加以下路由：

```python
from .analyzer import analyzer

# 添加在现有路由之后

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
```

- [ ] **Step 4: Commit**

```bash
git add server/cache.py server/analyzer.py
git commit -m "feat: add cache module and analyzer engine"
```

---

## Chunk 8: 最终整合与测试

### Task 8: 完整功能测试

- [ ] **Step 1: 安装依赖**

```bash
cd F:/SK/AI_test/bosszhipin
pip install -r requirements.txt
```

- [ ] **Step 2: 运行所有测试**

```bash
python -m pytest tests/ -v
```

Expected: All tests PASS

- [ ] **Step 3: 启动完整服务测试**

```bash
# 终端1：启动后端
python -m server.main

# 终端2：测试 CLI
python -m server.cli stats

# 浏览器访问
# http://localhost:8765/dashboard/
# http://localhost:8765/health
# http://localhost:8765/api/v1/stats/overview
```

- [ ] **Step 4: 创建完整使用说明**

更新 `README.md`：

```markdown
# Boss 直聘求职反馈分析系统

自动捕获和分析 boss 直聘投递反馈数据，帮助优化求职策略。

## 功能特性

- 浏览器插件自动捕获投递数据
- 多维度统计分析（时间、公司、职位、HR）
- CLI 快速查看关键指标
- Web 仪表板可视化分析
- 纯本地存储，保护隐私

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动后端服务

```bash
python -m server.main
```

服务将在 http://localhost:8765 启动

### 3. 安装浏览器插件

1. 打开 Chrome/Firefox 扩展管理页面
2. 开启"开发者模式"
3. 加载已解压的扩展程序，选择 `plugin/` 目录
4. 打开 https://www.zhipin.com/web/geek/chat 页面

### 4. 使用 CLI 查看统计

```bash
# 查看总览统计
python -m server.cli stats

# 查看投递列表
python -m server.cli list

# 查看帮助
python -m server.cli --help
```

### 5. 打开 Web 仪表板

访问 http://localhost:8765/dashboard/

## API 接口

| 接口 | 说明 |
|------|------|
| `GET /health` | 健康检查 |
| `POST /api/v1/applies` | 创建投递记录 |
| `GET /api/v1/applies` | 获取投递列表 |
| `GET /api/v1/stats/overview` | 总览统计 |
| `GET /api/v1/stats/timeline` | 时间线分析 |
| `GET /api/v1/stats/companies` | 公司维度分析 |

## 项目结构

```
bosszhipin/
├── plugin/          # 浏览器插件
├── server/          # Python 后端
├── dashboard/       # Web 仪表板
├── tests/           # 测试文件
└── data/            # 本地数据存储
```

## 数据隐私

- 所有数据仅存储在本地 SQLite 数据库
- 后端服务仅监听 localhost，不对外暴露
- 浏览器插件仅在有权限的 boss 直聘页面运行

## 开发

```bash
# 运行测试
pytest tests/ -v

# 格式化代码
black server/ tests/

# 类型检查
mypy server/
```
```

- [ ] **Step 5: 最终 Commit**

```bash
git add -A
git commit -m "feat: complete bosszhipin analyzer system"
```

---

## 后续优化建议

1. **智能识别** - 自动识别面试邀约时间并提醒
2. **预测模型** - 基于历史数据预测高回复率职位
3. **简历建议** - 根据反馈率分析给出优化建议
4. **数据导出** - 支持 Excel/CSV 导出
5. **多账号支持** - 支持切换不同账号的数据
