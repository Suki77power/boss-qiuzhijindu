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
