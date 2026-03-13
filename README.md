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

服务将在 http://localhost:8000 启动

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

访问 http://localhost:8000/dashboard/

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
