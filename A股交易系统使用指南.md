# A股交易系统使用指南

## 🎯 项目概述

本项目已成功集成了AKShare A股数据接口，现在可以同时支持美股和A股的智能交易分析。系统通过多智能体协作的方式，为投资者提供全面的股票分析和交易建议。

## 🚀 新增功能

### AKShare A股数据接口
- ✅ **股票行情数据**: 获取A股历史和实时行情
- ✅ **基本面分析**: 财务报表、估值指标、业绩分析
- ✅ **新闻分析**: 个股新闻和市场新闻
- ✅ **技术分析**: 技术指标计算和分析
- ✅ **行业分析**: 行业对比和板块轮动

## 📦 环境配置

### 1. 安装依赖
```bash
# 安装项目依赖
pip install -r requirements.txt

# 或者使用 pyproject.toml
pip install -e .
```

### 2. 设置API密钥
```bash
# OpenAI API (必需)
export OPENAI_API_KEY='your-openai-api-key'

# FinnHub API (可选，用于美股数据)
export FINNHUB_API_KEY='your-finnhub-api-key'
```

## 🔧 快速开始

### 方法1: 使用测试脚本
```bash
python test_akshare_example.py
```

### 方法2: 使用主程序
```bash
python main.py
```

### 方法3: 使用CLI界面
```bash
python -m cli.main
```

## 💡 A股代码使用示例

### 基础数据获取
```python
from tradingagents.dataflows.akshares_interface import (
    get_akshare_stock_data,
    get_akshare_realtime_data,
    get_akshare_financial_data
)

# 获取平安银行历史数据
stock_data = get_akshare_stock_data(
    symbol="000001",
    start_date="2024-01-01",
    end_date="2024-12-01",
    period="daily",
    adjust="qfq"
)

# 获取实时行情
realtime_data = get_akshare_realtime_data("000001")

# 获取财务数据
financial_data = get_akshare_financial_data(
    symbol="000001",
    curr_date="2024-12-01",
    statement_type="profit"
)
```

### 完整交易分析
```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# 配置交易系统
config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o-mini"
config["quick_think_llm"] = "gpt-4o-mini"
config["max_debate_rounds"] = 1
config["online_tools"] = True

# 初始化交易智能体
ta = TradingAgentsGraph(debug=True, config=config)

# 分析A股股票
_, decision = ta.propagate("000001.SZ", "2024-05-10")
print(decision)
```

## 📊 支持的A股代码格式

| 市场 | 代码格式 | 示例 | 说明 |
|------|----------|------|------|
| 深交所主板 | 000XXX | 000001 | 平安银行 |
| 深交所中小板 | 002XXX | 002415 | 海康威视 |
| 深交所创业板 | 300XXX | 300059 | 东方财富 |
| 上交所主板 | 600XXX | 600036 | 招商银行 |
| 上交所科创板 | 688XXX | 688111 | 金山办公 |

## 🎛️ 配置选项

### 模型配置
```python
config = {
    "llm_provider": "openai",           # 模型提供商
    "deep_think_llm": "gpt-4o-mini",    # 深度思考模型
    "quick_think_llm": "gpt-4o-mini",   # 快速响应模型
    "max_debate_rounds": 1,             # 智能体辩论轮数
    "online_tools": True,               # 是否使用在线数据
}
```

### 数据源配置
- **在线模式**: 直接从AKShare获取最新数据
- **离线模式**: 使用缓存数据进行回测

## 🔍 智能体角色分工

### 分析师团队
- **基本面分析师**: 分析财务报表、估值指标
- **技术分析师**: 计算技术指标、识别趋势
- **新闻分析师**: 解读市场新闻、政策影响
- **情绪分析师**: 分析市场情绪、资金流向

### 研究员团队
- **看多研究员**: 寻找买入机会和上涨逻辑
- **看空研究员**: 识别风险点和下跌因素
- **中性研究员**: 提供平衡观点

### 交易与风控
- **交易员**: 根据分析制定交易策略
- **风险管理**: 评估风险、控制仓位
- **投资组合经理**: 最终交易决策

## 📈 输出报告

系统会生成以下报告：
- 📊 **市场分析报告**: 大盘走势、板块轮动
- 📰 **新闻分析报告**: 相关新闻影响评估
- 💰 **基本面报告**: 财务健康度分析
- 📉 **技术分析报告**: 技术指标综合研判
- 🎯 **最终交易决策**: 买入/卖出/持有建议

## ⚠️ 注意事项

1. **数据延迟**: AKShare数据可能有15-20分钟延迟
2. **API限制**: 请勿过于频繁调用接口，避免被限流
3. **风险提示**: 本系统仅供研究使用，不构成投资建议
4. **模型费用**: OpenAI API调用会产生费用，建议使用mini模型

## 🛠️ 故障排除

### 常见问题
1. **ImportError**: 确保安装了所有依赖包
2. **API Key错误**: 检查环境变量设置
3. **数据获取失败**: 检查网络连接和股票代码格式
4. **内存不足**: 减少分析天数或降低模型复杂度

### 日志查看
```bash
# 查看详细日志
tail -f results/*/message_tool.log
```

## 📞 技术支持

- 项目地址: https://github.com/TauricResearch/TradingAgents
- 问题反馈: 请提交GitHub Issue
- 社区讨论: 加入Discord频道

---

*愿你的投资之路顺风顺水！💰* 