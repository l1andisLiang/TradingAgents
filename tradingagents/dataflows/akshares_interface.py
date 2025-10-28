# A股数据统一接口 - 整合所有AKShare工具

from typing import Annotated, Dict, Optional
import pandas as pd
from datetime import datetime, timedelta
import json
import os

from .akshares_market_utils import AKShareMarketUtils
from .akshares_fundamental_utils import AKShareFundamentalUtils  
from .akshares_news_utils import AKShareNewsUtils
from .akshares_industry_utils import AKShareIndustryUtils
from .akshares_technical_utils import AKShareTechnicalUtils
from .config import get_config


class AKShareInterface:
    """A股数据统一接口类"""
    
    def __init__(self):
        self.market_utils = AKShareMarketUtils()
        self.fundamental_utils = AKShareFundamentalUtils()
        self.news_utils = AKShareNewsUtils()
        self.industry_utils = AKShareIndustryUtils()
        self.technical_utils = AKShareTechnicalUtils()


# ============== 市场行情数据接口 ==============

def get_akshare_stock_data(
    symbol: Annotated[str, "A股代码，如 '000001'"],
    start_date: Annotated[str, "开始日期，格式 YYYY-MM-DD"],
    end_date: Annotated[str, "结束日期，格式 YYYY-MM-DD"],
    period: Annotated[str, "数据周期：daily, weekly, monthly"] = "daily",
    adjust: Annotated[str, "复权类型：qfq(前复权), hfq(后复权), ''(不复权)"] = "qfq",
) -> str:
    """获取A股历史行情数据"""
    try:
        stock_data = AKShareMarketUtils.get_stock_data(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            period=period,
            adjust=adjust
        )
        
        if stock_data.empty:
            return f"## 无法获取股票 {symbol} 的行情数据"
        
        # 生成报告
        latest_data = stock_data.iloc[-1]
        
        report = f"""## {symbol} 股票行情数据报告 ({start_date} 至 {end_date})

### 最新行情 ({stock_data.index[-1].strftime('%Y-%m-%d')})
- **收盘价**: {latest_data.get('Close', 'N/A')}
- **开盘价**: {latest_data.get('Open', 'N/A')}
- **最高价**: {latest_data.get('High', 'N/A')}
- **最低价**: {latest_data.get('Low', 'N/A')}
- **成交量**: {latest_data.get('Volume', 'N/A')}
- **涨跌幅**: {latest_data.get('Change_Pct', 'N/A')}%

### 数据统计
- **数据期间**: {len(stock_data)} 个交易日
- **期间最高**: {stock_data['High'].max():.2f}
- **期间最低**: {stock_data['Low'].min():.2f}
- **平均成交量**: {stock_data['Volume'].mean():.0f}

### 近期走势
{stock_data.tail(5).to_string()}
"""
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 行情数据失败: {e}"


def get_akshare_realtime_data(
    symbol: Annotated[str, "A股代码，如 '000001'"],
) -> str:
    """获取A股实时行情数据"""
    try:
        realtime_data = AKShareMarketUtils.get_realtime_data(symbol)
        
        if "error" in realtime_data:
            return f"## 获取股票 {symbol} 实时数据失败\n{realtime_data['error']}"
        
        report = f"""## {symbol} 实时行情数据

### 基本信息
- **股票名称**: {realtime_data.get('股票名称', 'N/A')}
- **最新价**: {realtime_data.get('最新价', 'N/A')}
- **涨跌额**: {realtime_data.get('涨跌额', 'N/A')}
- **涨跌幅**: {realtime_data.get('涨跌幅', 'N/A')}%

### 当日行情
- **今开**: {realtime_data.get('今开', 'N/A')}
- **昨收**: {realtime_data.get('昨收', 'N/A')}
- **最高**: {realtime_data.get('最高', 'N/A')}
- **最低**: {realtime_data.get('最低', 'N/A')}

### 成交情况
- **成交量**: {realtime_data.get('成交量', 'N/A')}
- **成交额**: {realtime_data.get('成交额', 'N/A')}
- **换手率**: {realtime_data.get('换手率', 'N/A')}%

### 估值指标
- **市盈率**: {realtime_data.get('市盈率', 'N/A')}
- **市净率**: {realtime_data.get('市净率', 'N/A')}
- **总市值**: {realtime_data.get('总市值', 'N/A')}
- **流通市值**: {realtime_data.get('流通市值', 'N/A')}
"""
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 实时数据失败: {e}"


# ============== 基本面数据接口 ==============

def get_akshare_financial_data(
    symbol: Annotated[str, "A股代码，如 '000001'"],
    curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
    statement_type: Annotated[str, "报表类型：profit(利润表), balance(资产负债表), cash(现金流量表)"] = "profit",
) -> str:
    """获取A股财务报表数据"""
    try:
        financial_data = AKShareFundamentalUtils.get_financial_statements(
            symbol=symbol,
            statement_type=statement_type
        )
        
        if financial_data.empty:
            return f"## 无法获取股票 {symbol} 的{statement_type}财务数据"
        
        # 获取最新一期数据
        latest_data = financial_data.iloc[0] if not financial_data.empty else None
        
        statement_names = {
            "profit": "利润表",
            "balance": "资产负债表", 
            "cash": "现金流量表"
        }
        
        report = f"""## {symbol} {statement_names.get(statement_type, statement_type)}数据

### 最新财务数据
{latest_data.to_string() if latest_data is not None else "暂无数据"}

### 历史趋势
- **数据期数**: {len(financial_data)}
- **最新报告期**: {financial_data.columns[0] if len(financial_data.columns) > 0 else 'N/A'}
"""
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 财务数据失败: {e}"


def get_akshare_valuation_analysis(
    symbol: Annotated[str, "A股代码，如 '000001'"],
    curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
) -> str:
    """获取A股估值分析"""
    try:
        # 获取估值指标
        valuation_data = AKShareFundamentalUtils.get_valuation_metrics(symbol)
        
        # 获取分析师推荐
        analyst_data = AKShareFundamentalUtils.get_analyst_recommendations(symbol)
        
        # 获取业绩数据
        performance_data = AKShareFundamentalUtils.get_performance_metrics(symbol)
        
        report = f"""## {symbol} 估值分析报告

### 估值指标
"""
        
        if "error" not in valuation_data:
            report += f"""
- **总股本**: {valuation_data.get('总股本', 'N/A')}
- **流通股**: {valuation_data.get('流通股', 'N/A')}
- **总市值**: {valuation_data.get('总市值', 'N/A')}
- **流通市值**: {valuation_data.get('流通市值', 'N/A')}
- **市盈率(动态)**: {valuation_data.get('市盈率_动态', 'N/A')}
- **市盈率(静态)**: {valuation_data.get('市盈率_静态', 'N/A')}
- **市盈率(TTM)**: {valuation_data.get('市盈率_TTM', 'N/A')}
- **市净率**: {valuation_data.get('市净率', 'N/A')}
- **市销率**: {valuation_data.get('市销率', 'N/A')}
"""
        
        report += "\n### 分析师评级\n"
        if "error" not in analyst_data:
            latest_rating = analyst_data.get('最新评级', {})
            report += f"""
- **最新评级日期**: {latest_rating.get('日期', 'N/A')}
- **评级机构**: {latest_rating.get('机构名称', 'N/A')}
- **分析师**: {latest_rating.get('分析师', 'N/A')}
- **评级**: {latest_rating.get('评级', 'N/A')}
- **目标价**: {latest_rating.get('目标价', 'N/A')}
- **总评级数量**: {analyst_data.get('总评级数量', 'N/A')}
"""
        
        report += "\n### 业绩预期\n"
        if "error" not in performance_data:
            forecast = performance_data.get('业绩预告', {})
            express = performance_data.get('业绩快报', {})
            
            if forecast:
                report += f"""
**业绩预告**:
- 报告期: {forecast.get('报告期', 'N/A')}
- 业绩变动: {forecast.get('业绩变动', 'N/A')}
- 预告类型: {forecast.get('预告类型', 'N/A')}
"""
            
            if express:
                report += f"""
**业绩快报**:
- 报告期: {express.get('报告期', 'N/A')}
- 每股收益: {express.get('每股收益', 'N/A')}
- 营业收入同比: {express.get('营业收入同比', 'N/A')}
- 净利润同比: {express.get('净利润同比', 'N/A')}
- ROE: {express.get('ROE', 'N/A')}
"""
        
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 估值分析失败: {e}"


# ============== 新闻数据接口 ==============

def get_akshare_stock_news(
    symbol: Annotated[str, "A股代码，如 '000001'"],
    curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
    look_back_days: Annotated[int, "回看天数"] = 7,
) -> str:
    """获取A股个股新闻"""
    try:
        news_data = AKShareNewsUtils.get_stock_news(symbol, limit=20)
        
        if news_data.empty:
            return f"## 暂无股票 {symbol} 的相关新闻"
        
        report = f"""## {symbol} 最新新闻动态

### 新闻概览
- **新闻数量**: {len(news_data)}
- **时间范围**: 最近{look_back_days}天

### 重要新闻
"""
        
        # 显示前10条新闻
        for i, (idx, news) in enumerate(news_data.head(10).iterrows()):
            report += f"""
**{i+1}. {news.get('title', '标题缺失')}**
- 来源: {news.get('source', 'N/A')}
- 时间: {news.get('publish_time', 'N/A')}
- 链接: {news.get('url', 'N/A')}
"""
        
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 新闻失败: {e}"


def get_akshare_market_news(
    curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
    look_back_days: Annotated[int, "回看天数"] = 7,
) -> str:
    """获取A股市场新闻"""
    try:
        market_news = AKShareNewsUtils.get_market_news(limit=30)
        macro_news = AKShareNewsUtils.get_macro_news(limit=20)
        
        report = f"""## A股市场新闻动态

### 市场新闻
"""
        
        if not market_news.empty:
            report += f"- **新闻数量**: {len(market_news)}\n\n"
            for i, (idx, news) in enumerate(market_news.head(10).iterrows()):
                report += f"""**{i+1}. {news.get('title', '标题缺失')}**
- 时间: {news.get('publish_time', 'N/A')}
- 描述: {news.get('description', 'N/A')}

"""
        
        report += "\n### 宏观经济新闻\n"
        if "error" not in macro_news:
            financial_news = macro_news.get("财经新闻", [])
            if financial_news:
                for i, news in enumerate(financial_news[:5]):
                    report += f"""**{i+1}. {news.get('标题', '标题缺失')}**
- 时间: {news.get('发布时间', 'N/A')}

"""
        
        return report
        
    except Exception as e:
        return f"获取市场新闻失败: {e}"


# ============== 技术指标接口 ==============

def get_akshare_technical_analysis(
    symbol: Annotated[str, "A股代码，如 '000001'"],
    curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
    online: Annotated[bool, "是否在线获取数据"] = True,
) -> str:
    """获取A股技术分析"""
    try:
        analysis_data = AKShareTechnicalUtils.get_comprehensive_analysis(
            symbol=symbol,
            curr_date=curr_date,
            online=online
        )
        
        if "error" in analysis_data:
            return f"## 技术分析失败\n{analysis_data['error']}"
        
        basic_info = analysis_data.get("基本信息", {})
        trend_analysis = analysis_data.get("趋势分析", {})
        momentum_analysis = analysis_data.get("动量分析", {})
        volatility_analysis = analysis_data.get("波动分析", {})
        volume_analysis = analysis_data.get("成交量分析", {})
        
        report = f"""## {symbol} 技术分析报告

### 基本信息
- **股票代码**: {basic_info.get('股票代码', 'N/A')}
- **分析日期**: {basic_info.get('分析日期', 'N/A')}
- **收盘价**: {basic_info.get('收盘价', 'N/A')}

### 趋势分析
- **短期趋势**: {trend_analysis.get('短期趋势', 'N/A')}
- **中期趋势**: {trend_analysis.get('中期趋势', 'N/A')}
- **长期趋势**: {trend_analysis.get('长期趋势', 'N/A')}
- **均线排列**: {trend_analysis.get('均线排列', 'N/A')}

### 动量分析
- **RSI信号**: {momentum_analysis.get('RSI信号', 'N/A')}
- **RSI值**: {momentum_analysis.get('RSI值', 'N/A')}
- **MACD信号**: {momentum_analysis.get('MACD信号', 'N/A')}
- **MACD值**: {momentum_analysis.get('MACD值', 'N/A')}

### 波动分析
- **布林带位置**: {volatility_analysis.get('布林带位置', 'N/A')}
- **ATR波动率**: {volatility_analysis.get('ATR波动率', 'N/A')}

### 成交量分析
- **成交量**: {volume_analysis.get('成交量', 'N/A')}
- **量价关系**: {volume_analysis.get('量价关系', 'N/A')}
"""
        
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 技术分析失败: {e}"


# ============== 行业分析接口 ==============

def get_akshare_industry_analysis(
    symbol: Annotated[str, "A股代码，如 '000001'"],
    curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
) -> str:
    """获取A股行业分析"""
    try:
        # 先获取股票基本信息，确定所属行业
        stock_info = AKShareMarketUtils.get_stock_info(symbol)
        industry_name = stock_info.get('所属行业', '').split('-')[0] if '所属行业' in stock_info else None
        
        # 获取行业表现
        industry_performance = AKShareIndustryUtils.get_industry_performance(
            industry_name=industry_name,
            limit=20
        )
        
        # 获取热点追踪
        hot_tracks = AKShareIndustryUtils.get_hot_tracks(limit=15)
        
        report = f"""## {symbol} 行业分析报告

### 股票行业信息
- **所属行业**: {stock_info.get('所属行业', 'N/A')}
- **所属市场**: {stock_info.get('所属市场', 'N/A')}

### 行业表现分析
"""
        
        if "error" not in industry_performance:
            rotation_data = industry_performance.get("涨跌分布", {})
            if rotation_data:
                report += f"""
- **上涨行业数**: {rotation_data.get('上涨行业数', 'N/A')}
- **下跌行业数**: {rotation_data.get('下跌行业数', 'N/A')}
- **平均涨跌幅**: {rotation_data.get('平均涨跌幅', 'N/A')}%
- **最大涨幅**: {rotation_data.get('最大涨幅', 'N/A')}%
- **最大跌幅**: {rotation_data.get('最大跌幅', 'N/A')}%
"""
        
        report += "\n### 市场热点\n"
        if "error" not in hot_tracks:
            hot_concepts = hot_tracks.get("热门概念", [])
            if hot_concepts:
                report += "**热门概念板块**:\n"
                for i, concept in enumerate(hot_concepts[:5]):
                    report += f"- {concept.get('板块名称', 'N/A')}: {concept.get('涨跌幅', 'N/A')}%\n"
            
            hot_stocks = hot_tracks.get("热门个股", [])
            if hot_stocks:
                report += "\n**热门个股**:\n"
                for i, stock in enumerate(hot_stocks[:5]):
                    report += f"- {stock.get('股票名称', 'N/A')} ({stock.get('股票代码', 'N/A')})\n"
        
        return report
        
    except Exception as e:
        return f"获取股票 {symbol} 行业分析失败: {e}" 