# A股基本面数据获取工具 - 基于AKShare

import akshare as ak
from typing import Annotated, Optional
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

from .utils import save_output, SavePathType


class AKShareFundamentalUtils:
    """A股基本面数据获取工具类"""

    @staticmethod
    def get_financial_statements(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        statement_type: Annotated[str, "报表类型：利润表(profit), 资产负债表(balance), 现金流量表(cash)"] = "profit",
        period: Annotated[str, "报告期：年报(annual), 中报(semi_annual), 季报(quarterly)"] = "annual",
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股财务报表数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 根据报表类型选择对应接口
            if statement_type == "profit":
                # 利润表
                financial_data = ak.stock_financial_abstract_ths(symbol=symbol_clean, indicator="利润表")
            elif statement_type == "balance":
                # 资产负债表
                financial_data = ak.stock_financial_abstract_ths(symbol=symbol_clean, indicator="资产负债表")
            elif statement_type == "cash":
                # 现金流量表
                financial_data = ak.stock_financial_abstract_ths(symbol=symbol_clean, indicator="现金流量表")
            else:
                raise ValueError("statement_type 必须是 'profit', 'balance', 或 'cash'")
                
            if save_path:
                financial_data.to_csv(save_path)
                print(f"股票 {symbol} {statement_type} 财务数据已保存到 {save_path}")
                
            return financial_data
            
        except Exception as e:
            print(f"获取股票 {symbol} 财务报表失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_financial_indicators(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股财务指标数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取财务指标
            financial_indicators = ak.stock_financial_analysis_indicator(symbol=symbol_clean)
            
            if save_path:
                financial_indicators.to_csv(save_path)
                print(f"股票 {symbol} 财务指标已保存到 {save_path}")
                
            return financial_indicators
            
        except Exception as e:
            print(f"获取股票 {symbol} 财务指标失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_dividend_data(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股分红数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取分红配送数据
            dividend_data = ak.stock_dividend_detail(symbol=symbol_clean)
            
            if save_path:
                dividend_data.to_csv(save_path)
                print(f"股票 {symbol} 分红数据已保存到 {save_path}")
                
            return dividend_data
            
        except Exception as e:
            print(f"获取股票 {symbol} 分红数据失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_valuation_metrics(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取A股估值指标"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取股票基本信息（包含估值指标）
            stock_info = ak.stock_individual_info_em(symbol=symbol_clean)
            
            if not stock_info.empty:
                info_dict = {}
                for _, row in stock_info.iterrows():
                    info_dict[row['item']] = row['value']
                
                # 获取实时估值数据
                realtime_data = ak.stock_zh_a_spot_em()
                stock_realtime = realtime_data[realtime_data['代码'] == symbol_clean]
                
                valuation_data = {
                    "总股本": info_dict.get('总股本', 'N/A'),
                    "流通股": info_dict.get('流通股', 'N/A'),
                    "总市值": stock_realtime.iloc[0].get('总市值', 0) if not stock_realtime.empty else 'N/A',
                    "流通市值": stock_realtime.iloc[0].get('流通市值', 0) if not stock_realtime.empty else 'N/A',
                    "市盈率_动态": stock_realtime.iloc[0].get('市盈率-动态', 0) if not stock_realtime.empty else 'N/A',
                    "市盈率_静态": stock_realtime.iloc[0].get('市盈率-静态', 0) if not stock_realtime.empty else 'N/A',
                    "市盈率_TTM": stock_realtime.iloc[0].get('市盈率-TTM', 0) if not stock_realtime.empty else 'N/A',
                    "市净率": stock_realtime.iloc[0].get('市净率', 0) if not stock_realtime.empty else 'N/A',
                    "市销率": stock_realtime.iloc[0].get('市销率', 0) if not stock_realtime.empty else 'N/A',
                    "市现率": stock_realtime.iloc[0].get('市现率', 0) if not stock_realtime.empty else 'N/A',
                }
                
                return valuation_data
            else:
                return {"error": f"未找到股票代码 {symbol} 的估值数据"}
                
        except Exception as e:
            print(f"获取股票 {symbol} 估值指标失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_analyst_recommendations(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取A股分析师评级推荐"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取分析师评级数据
            analyst_data = ak.stock_analyst_rank_em(symbol=symbol_clean)
            
            if not analyst_data.empty:
                # 获取最新评级
                latest_rating = analyst_data.iloc[0] if not analyst_data.empty else None
                
                # 统计评级分布
                rating_count = {}
                if '评级' in analyst_data.columns:
                    rating_count = analyst_data['评级'].value_counts().to_dict()
                
                return {
                    "最新评级": {
                        "日期": latest_rating.get('日期', 'N/A') if latest_rating is not None else 'N/A',
                        "机构名称": latest_rating.get('机构名称', 'N/A') if latest_rating is not None else 'N/A',
                        "分析师": latest_rating.get('分析师', 'N/A') if latest_rating is not None else 'N/A',
                        "评级": latest_rating.get('评级', 'N/A') if latest_rating is not None else 'N/A',
                        "目标价": latest_rating.get('目标价', 'N/A') if latest_rating is not None else 'N/A',
                    },
                    "评级统计": rating_count,
                    "总评级数量": len(analyst_data),
                }
            else:
                return {"error": f"未找到股票代码 {symbol} 的分析师评级"}
                
        except Exception as e:
            print(f"获取股票 {symbol} 分析师评级失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_performance_metrics(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取A股业绩预告和业绩快报"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取业绩预告
            try:
                performance_forecast = ak.stock_profit_forecast(symbol=symbol_clean)
            except:
                performance_forecast = pd.DataFrame()
            
            # 获取业绩快报  
            try:
                performance_express = ak.stock_profit_express_em(symbol=symbol_clean)
            except:
                performance_express = pd.DataFrame()
                
            result = {
                "业绩预告": {},
                "业绩快报": {},
            }
            
            # 处理业绩预告数据
            if not performance_forecast.empty:
                latest_forecast = performance_forecast.iloc[0]
                result["业绩预告"] = {
                    "报告期": latest_forecast.get('报告期', 'N/A'),
                    "业绩变动": latest_forecast.get('业绩变动', 'N/A'),
                    "预告类型": latest_forecast.get('预告类型', 'N/A'),
                    "上年同期净利润": latest_forecast.get('上年同期净利润', 'N/A'),
                }
            
            # 处理业绩快报数据
            if not performance_express.empty:
                latest_express = performance_express.iloc[0]
                result["业绩快报"] = {
                    "报告期": latest_express.get('报告期', 'N/A'),
                    "每股收益": latest_express.get('每股收益', 'N/A'),
                    "营业收入": latest_express.get('营业收入-报告期', 'N/A'),
                    "营业收入同比": latest_express.get('营业收入-同比增长', 'N/A'),
                    "净利润": latest_express.get('净利润-报告期', 'N/A'),
                    "净利润同比": latest_express.get('净利润-同比增长', 'N/A'),
                    "ROE": latest_express.get('净资产收益率', 'N/A'),
                }
                
            return result
            
        except Exception as e:
            print(f"获取股票 {symbol} 业绩数据失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_shareholder_info(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取A股股东信息"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取股东信息
            try:
                shareholder_data = ak.stock_zh_a_gdhs(symbol=symbol_clean)
            except:
                shareholder_data = pd.DataFrame()
                
            # 获取机构持股
            try:
                institutional_holdings = ak.stock_institute_hold(symbol=symbol_clean)
            except:
                institutional_holdings = pd.DataFrame()
                
            result = {
                "股东户数": {},
                "机构持股": {},
            }
            
            # 处理股东户数数据
            if not shareholder_data.empty:
                latest_shareholder = shareholder_data.iloc[0]
                result["股东户数"] = {
                    "报告期": latest_shareholder.get('报告期', 'N/A'),
                    "股东户数": latest_shareholder.get('股东户数', 'N/A'),
                    "较上期变化": latest_shareholder.get('较上期变化', 'N/A'),
                    "人均持股": latest_shareholder.get('人均持股', 'N/A'),
                }
            
            # 处理机构持股数据
            if not institutional_holdings.empty:
                result["机构持股"] = {
                    "机构数量": len(institutional_holdings),
                    "前三大机构": institutional_holdings.head(3).to_dict('records') if len(institutional_holdings) >= 3 else institutional_holdings.to_dict('records'),
                }
                
            return result
            
        except Exception as e:
            print(f"获取股票 {symbol} 股东信息失败: {e}")
            return {"error": str(e)} 