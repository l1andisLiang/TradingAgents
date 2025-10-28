# A股新闻数据获取工具 - 基于AKShare

import akshare as ak
from typing import Annotated, Optional, List
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

from .utils import save_output, SavePathType


class AKShareNewsUtils:
    """A股新闻数据获取工具类"""

    @staticmethod
    def get_stock_news(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        limit: Annotated[int, "新闻数量限制"] = 20,
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股个股新闻"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取个股新闻
            news_data = ak.stock_news_em(symbol=symbol_clean)
            
            if not news_data.empty:
                # 限制新闻数量
                news_data = news_data.head(limit)
                
                # 标准化列名
                if '新闻标题' in news_data.columns:
                    news_data.rename(columns={
                        '新闻标题': 'title',
                        '新闻内容': 'content', 
                        '发布时间': 'publish_time',
                        '文章来源': 'source',
                        '新闻链接': 'url'
                    }, inplace=True)
                
                if save_path:
                    news_data.to_csv(save_path, encoding='utf-8-sig')
                    print(f"股票 {symbol} 新闻数据已保存到 {save_path}")
                    
            return news_data
            
        except Exception as e:
            print(f"获取股票 {symbol} 新闻失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_market_news(
        limit: Annotated[int, "新闻数量限制"] = 50,
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股市场新闻"""
        try:
            # 获取财经新闻
            market_news = ak.news_cctv()
            
            if not market_news.empty:
                # 限制新闻数量
                market_news = market_news.head(limit)
                
                # 标准化列名
                if '标题' in market_news.columns:
                    market_news.rename(columns={
                        '标题': 'title',
                        '链接': 'url',
                        '发布时间': 'publish_time',
                        '描述': 'description'
                    }, inplace=True)
                
                if save_path:
                    market_news.to_csv(save_path, encoding='utf-8-sig')
                    print(f"市场新闻已保存到 {save_path}")
                    
            return market_news
            
        except Exception as e:
            print(f"获取市场新闻失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_stock_announcements(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        limit: Annotated[int, "公告数量限制"] = 20,
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股公司公告"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取公司公告
            announcements = ak.stock_notice_report(symbol=symbol_clean)
            
            if not announcements.empty:
                # 限制公告数量
                announcements = announcements.head(limit)
                
                # 标准化列名
                if '公告标题' in announcements.columns:
                    announcements.rename(columns={
                        '公告标题': 'title',
                        '公告类型': 'type',
                        '公告日期': 'announce_date',
                        '公告链接': 'url'
                    }, inplace=True)
                
                if save_path:
                    announcements.to_csv(save_path, encoding='utf-8-sig')
                    print(f"股票 {symbol} 公告数据已保存到 {save_path}")
                    
            return announcements
            
        except Exception as e:
            print(f"获取股票 {symbol} 公告失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_research_reports(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        limit: Annotated[int, "研报数量限制"] = 10,
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股研究报告"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取研究报告
            research_reports = ak.stock_research_report_em(symbol=symbol_clean)
            
            if not research_reports.empty:
                # 限制研报数量
                research_reports = research_reports.head(limit)
                
                # 标准化列名
                if '标题' in research_reports.columns:
                    research_reports.rename(columns={
                        '标题': 'title',
                        '机构': 'institution',
                        '作者': 'author',
                        '评级': 'rating',
                        '目标价': 'target_price',
                        '发布日期': 'publish_date',
                        '链接': 'url'
                    }, inplace=True)
                
                if save_path:
                    research_reports.to_csv(save_path, encoding='utf-8-sig')
                    print(f"股票 {symbol} 研报数据已保存到 {save_path}")
                    
            return research_reports
            
        except Exception as e:
            print(f"获取股票 {symbol} 研报失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_hot_stocks_news() -> dict:
        """获取热门股票新闻"""
        try:
            # 获取热门股票
            hot_stocks = ak.stock_hot_rank_em()
            
            # 获取涨停股票
            limit_up = ak.stock_zh_a_stop_profit_em(date="20231201")  # 需要具体日期
            
            # 获取跌停股票  
            limit_down = ak.stock_zh_a_stop_loss_em(date="20231201")  # 需要具体日期
            
            result = {
                "热门股票": hot_stocks.head(10).to_dict('records') if not hot_stocks.empty else [],
                "涨停股票": limit_up.head(10).to_dict('records') if not limit_up.empty else [],
                "跌停股票": limit_down.head(10).to_dict('records') if not limit_down.empty else [],
            }
            
            return result
            
        except Exception as e:
            print(f"获取热门股票新闻失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_macro_news(
        limit: Annotated[int, "宏观新闻数量限制"] = 30,
    ) -> dict:
        """获取宏观经济新闻"""
        try:
            result = {}
            
            # 获取财经新闻
            try:
                financial_news = ak.news_cctv()
                result["财经新闻"] = financial_news.head(limit).to_dict('records') if not financial_news.empty else []
            except:
                result["财经新闻"] = []
            
            # 获取外汇新闻
            try:
                forex_news = ak.news_economic_baidu()  
                result["经济新闻"] = forex_news.head(limit).to_dict('records') if not forex_news.empty else []
            except:
                result["经济新闻"] = []
                
            return result
            
        except Exception as e:
            print(f"获取宏观新闻失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_industry_news(
        industry: Annotated[str, "行业名称，如 '银行'"] = None,
        limit: Annotated[int, "新闻数量限制"] = 20,
    ) -> dict:
        """获取行业新闻和热度"""
        try:
            result = {
                "行业概念": {},
                "行业资金流": {},
            }
            
            # 获取行业概念数据
            try:
                industry_concept = ak.stock_board_concept_name_em()
                if industry and not industry_concept.empty:
                    industry_data = industry_concept[industry_concept['板块名称'].str.contains(industry, na=False)]
                    result["行业概念"] = industry_data.head(limit).to_dict('records')
                else:
                    result["行业概念"] = industry_concept.head(limit).to_dict('records') if not industry_concept.empty else []
            except:
                result["行业概念"] = []
            
            # 获取行业资金流数据
            try:
                industry_fund_flow = ak.stock_board_industry_fund_flow_rank()
                if industry and not industry_fund_flow.empty:
                    industry_flow = industry_fund_flow[industry_fund_flow['板块名称'].str.contains(industry, na=False)]
                    result["行业资金流"] = industry_flow.head(limit).to_dict('records')
                else:
                    result["行业资金流"] = industry_fund_flow.head(limit).to_dict('records') if not industry_fund_flow.empty else []
            except:
                result["行业资金流"] = []
                
            return result
            
        except Exception as e:
            print(f"获取行业新闻失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_sentiment_analysis(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取股票情绪分析数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            result = {
                "关注度": {},
                "情绪指标": {},
            }
            
            # 获取股票关注度（通过新闻数量等间接反映）
            try:
                news_data = ak.stock_news_em(symbol=symbol_clean)
                result["关注度"] = {
                    "今日新闻数量": len(news_data),
                    "最新新闻": news_data.head(3).to_dict('records') if not news_data.empty else [],
                }
            except:
                result["关注度"] = {"error": "无法获取关注度数据"}
            
            # 获取资金流向作为情绪指标
            try:
                money_flow = ak.stock_individual_fund_flow(stock=f"sz{symbol_clean}")
                if not money_flow.empty:
                    latest_flow = money_flow.iloc[-1]
                    result["情绪指标"] = {
                        "主力净流入": latest_flow.get('主力净流入-净额', 0),
                        "主力净流入占比": latest_flow.get('主力净流入-净占比', 0),
                        "超大单净流入": latest_flow.get('超大单净流入-净额', 0),
                        "大单净流入": latest_flow.get('大单净流入-净额', 0),
                    }
            except:
                result["情绪指标"] = {"error": "无法获取情绪指标"}
                
            return result
            
        except Exception as e:
            print(f"获取股票 {symbol} 情绪分析失败: {e}")
            return {"error": str(e)} 