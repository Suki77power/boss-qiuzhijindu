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
