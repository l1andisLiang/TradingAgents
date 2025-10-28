#!/usr/bin/env python3
"""
A股交易数据测试示例
使用AKShare接口获取股票数据进行简单分析
"""

import sys
import os
from datetime import datetime, timedelta

# 添加项目路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'tradingagents'))

def test_akshare_basic_functions():
    """测试AKShare基础功能"""
    try:
        from tradingagents.dataflows.akshares_interface import (
            get_akshare_stock_data,
            get_akshare_realtime_data,
            get_akshare_technical_analysis,
            get_akshare_stock_news
        )
        
        print("=== A股数据接口测试 ===\n")
        
        # 测试股票：平安银行
        symbol = "000001"
        curr_date = "2024-12-20"
        start_date = "2024-11-01"
        
        print(f"正在测试股票代码: {symbol}")
        print(f"分析日期: {curr_date}")
        print("-" * 50)
        
        # 1. 获取历史行情数据
        print("1. 获取历史行情数据...")
        try:
            stock_data = get_akshare_stock_data(
                symbol=symbol,
                start_date=start_date,
                end_date=curr_date,
                period="daily",
                adjust="qfq"
            )
            print("✅ 历史行情数据获取成功")
            print(stock_data[:500] + "...\n" if len(stock_data) > 500 else stock_data + "\n")
        except Exception as e:
            print(f"❌ 历史行情数据获取失败: {e}\n")
        
        # 2. 获取实时数据
        print("2. 获取实时行情数据...")
        try:
            realtime_data = get_akshare_realtime_data(symbol=symbol)
            print("✅ 实时行情数据获取成功")
            print(realtime_data[:500] + "...\n" if len(realtime_data) > 500 else realtime_data + "\n")
        except Exception as e:
            print(f"❌ 实时行情数据获取失败: {e}\n")
        
        # 3. 获取技术分析
        print("3. 获取技术分析...")
        try:
            technical_analysis = get_akshare_technical_analysis(
                symbol=symbol,
                curr_date=curr_date,
                online=True
            )
            print("✅ 技术分析获取成功")
            print(technical_analysis[:500] + "...\n" if len(technical_analysis) > 500 else technical_analysis + "\n")
        except Exception as e:
            print(f"❌ 技术分析获取失败: {e}\n")
        
        # 4. 获取股票新闻
        print("4. 获取股票新闻...")
        try:
            stock_news = get_akshare_stock_news(
                symbol=symbol,
                curr_date=curr_date,
                look_back_days=7
            )
            print("✅ 股票新闻获取成功")
            print(stock_news[:500] + "...\n" if len(stock_news) > 500 else stock_news + "\n")
        except Exception as e:
            print(f"❌ 股票新闻获取失败: {e}\n")
        
        print("=== 测试完成 ===")
        
    except ImportError as e:
        print(f"导入模块失败: {e}")
        print("请确保已安装所需依赖: pip install akshare pandas")
    except Exception as e:
        print(f"测试过程中出现错误: {e}")


def test_simple_trading_system():
    """测试简单的交易系统"""
    try:
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        from tradingagents.default_config import DEFAULT_CONFIG
        
        print("\n=== 交易智能体系统测试 ===\n")
        
        # 创建自定义配置 (使用中国A股)
        config = DEFAULT_CONFIG.copy()
        config["deep_think_llm"] = "gpt-4o-mini"  # 使用更便宜的模型
        config["quick_think_llm"] = "gpt-4o-mini"
        config["max_debate_rounds"] = 1  # 减少辩论轮数以节省时间
        config["online_tools"] = True  # 使用在线工具
        
        print("配置信息:")
        print(f"- 深度思考模型: {config['deep_think_llm']}")
        print(f"- 快速思考模型: {config['quick_think_llm']}")
        print(f"- 最大辩论轮数: {config['max_debate_rounds']}")
        print(f"- 在线工具: {config['online_tools']}")
        print("-" * 50)
        
        # 初始化交易智能体图
        ta = TradingAgentsGraph(debug=True, config=config)
        
        # 进行前向传播分析 - 分析平安银行
        symbol = "000001.SZ"  # A股格式
        trade_date = "2024-05-10"
        
        print(f"正在分析股票: {symbol}")
        print(f"交易日期: {trade_date}")
        print("开始智能体分析...")
        
        _, decision = ta.propagate(symbol, trade_date)
        
        print("\n=== 交易决策结果 ===")
        print(decision)
        
    except ImportError as e:
        print(f"交易系统模块导入失败: {e}")
        print("这可能是因为缺少必要的依赖包，请先安装完整的环境")
    except Exception as e:
        print(f"交易系统测试失败: {e}")


if __name__ == "__main__":
    print("🚀 开始A股交易系统测试...")
    print("=" * 60)
    
    # 测试基础AKShare功能
    test_akshare_basic_functions()
    
    # 如果设置了API密钥，则测试完整的交易系统
    if os.getenv('OPENAI_API_KEY'):
        test_simple_trading_system()
    else:
        print("\n⚠️  未检测到OPENAI_API_KEY环境变量")
        print("如需测试完整交易系统，请设置API密钥:")
        print("export OPENAI_API_KEY='your-api-key-here'")
    
    print("\n✨ 测试脚本执行完成!") 