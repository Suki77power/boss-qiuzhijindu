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
