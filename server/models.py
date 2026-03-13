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


class JobApplyUpdate(BaseModel):
    """投递记录更新模型"""
    status: Optional[ApplyStatus] = Field(None, description="投递状态")
    apply_time: Optional[str] = Field(None, description="投递时间")
