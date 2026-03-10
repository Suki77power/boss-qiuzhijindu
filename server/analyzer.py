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
