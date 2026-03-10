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
