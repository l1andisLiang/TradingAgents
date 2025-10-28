# A股股票行情数据获取工具 - 基于AKShare

import akshare as ak
from typing import Annotated, Optional
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

from .utils import save_output, SavePathType


class AKShareMarketUtils:
    """A股股票行情数据获取工具类"""

    @staticmethod
    def get_stock_data(
        symbol: Annotated[str, "股票代码，如 '000001' 或 '000001.SZ'"],
        start_date: Annotated[str, "开始日期，格式 YYYY-MM-DD"],
        end_date: Annotated[str, "结束日期，格式 YYYY-MM-DD"],
        period: Annotated[str, "数据周期：daily, weekly, monthly"] = "daily",
        adjust: Annotated[str, "复权类型：qfq(前复权), hfq(后复权), ''(不复权)"] = "qfq",
        save_path: SavePathType = None,
    ) -> pd.DataFrame:
        """获取A股股票历史行情数据"""
        try:
            # 处理股票代码格式
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 根据周期选择对应的AKShare接口
            if period == "daily":
                stock_data = ak.stock_zh_a_hist(
                    symbol=symbol_clean,
                    period="daily",
                    start_date=start_date.replace("-", ""),
                    end_date=end_date.replace("-", ""),
                    adjust=adjust
                )
            elif period == "weekly":
                stock_data = ak.stock_zh_a_hist(
                    symbol=symbol_clean,
                    period="weekly",
                    start_date=start_date.replace("-", ""),
                    end_date=end_date.replace("-", ""),
                    adjust=adjust
                )
            elif period == "monthly":
                stock_data = ak.stock_zh_a_hist(
                    symbol=symbol_clean,
                    period="monthly",
                    start_date=start_date.replace("-", ""),
                    end_date=end_date.replace("-", ""),
                    adjust=adjust
                )
            else:
                raise ValueError("period 参数必须是 'daily', 'weekly', 或 'monthly'")
            
            # 标准化列名，与yfinance保持一致
            if not stock_data.empty:
                stock_data.rename(columns={
                    '日期': 'Date',
                    '开盘': 'Open', 
                    '收盘': 'Close',
                    '最高': 'High',
                    '最低': 'Low',
                    '成交量': 'Volume',
                    '成交额': 'Amount',
                    '振幅': 'Amplitude',
                    '涨跌幅': 'Change_Pct',
                    '涨跌额': 'Change',
                    '换手率': 'Turnover'
                }, inplace=True)
                
                stock_data['Date'] = pd.to_datetime(stock_data['Date'])
                stock_data = stock_data.set_index('Date')
                
            if save_path:
                stock_data.to_csv(save_path)
                print(f"股票 {symbol} 行情数据已保存到 {save_path}")
                
            return stock_data
            
        except Exception as e:
            print(f"获取股票 {symbol} 行情数据失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def get_realtime_data(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取A股实时行情数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取实时行情
            realtime_data = ak.stock_zh_a_spot_em()
            
            # 筛选指定股票
            stock_info = realtime_data[realtime_data['代码'] == symbol_clean]
            
            if not stock_info.empty:
                stock_info = stock_info.iloc[0]
                
                return {
                    "股票名称": stock_info.get('名称', 'N/A'),
                    "最新价": stock_info.get('最新价', 0),
                    "涨跌额": stock_info.get('涨跌额', 0),
                    "涨跌幅": stock_info.get('涨跌幅', 0),
                    "今开": stock_info.get('今开', 0),
                    "昨收": stock_info.get('昨收', 0),
                    "最高": stock_info.get('最高', 0),
                    "最低": stock_info.get('最低', 0),
                    "成交量": stock_info.get('成交量', 0),
                    "成交额": stock_info.get('成交额', 0),
                    "换手率": stock_info.get('换手率', 0),
                    "市盈率": stock_info.get('市盈率-动态', 0),
                    "市净率": stock_info.get('市净率', 0),
                    "总市值": stock_info.get('总市值', 0),
                    "流通市值": stock_info.get('流通市值', 0),
                }
            else:
                return {"error": f"未找到股票代码 {symbol} 的实时数据"}
                
        except Exception as e:
            print(f"获取股票 {symbol} 实时数据失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_stock_info(
        symbol: Annotated[str, "股票代码，如 '000001'"],
    ) -> dict:
        """获取A股股票基本信息"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取股票基本信息
            stock_individual_info = ak.stock_individual_info_em(symbol=symbol_clean)
            
            if not stock_individual_info.empty:
                info_dict = {}
                for _, row in stock_individual_info.iterrows():
                    info_dict[row['item']] = row['value']
                
                return {
                    "股票名称": info_dict.get('股票名称', 'N/A'),
                    "股票代码": info_dict.get('股票代码', 'N/A'),
                    "所属市场": info_dict.get('所属市场', 'N/A'),
                    "所属行业": info_dict.get('所属行业', 'N/A'),
                    "上市日期": info_dict.get('上市日期', 'N/A'),
                    "发行价格": info_dict.get('发行价格', 'N/A'),
                    "主营业务": info_dict.get('主营业务', 'N/A'),
                    "经营范围": info_dict.get('经营范围', 'N/A'),
                    "公司网址": info_dict.get('公司网址', 'N/A'),
                    "总股本": info_dict.get('总股本', 'N/A'),
                    "流通股": info_dict.get('流通股', 'N/A'),
                }
            else:
                return {"error": f"未找到股票代码 {symbol} 的基本信息"}
                
        except Exception as e:
            print(f"获取股票 {symbol} 基本信息失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_money_flow(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        market: Annotated[str, "市场类型：sh(沪市), sz(深市)"] = "sz",
    ) -> dict:
        """获取A股资金流向数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取个股资金流向
            money_flow_data = ak.stock_individual_fund_flow(stock=f"{market}{symbol_clean}")
            
            if not money_flow_data.empty:
                latest_data = money_flow_data.iloc[-1]
                
                return {
                    "日期": latest_data.get('日期', 'N/A'),
                    "主力净流入-净额": latest_data.get('主力净流入-净额', 0),
                    "主力净流入-净占比": latest_data.get('主力净流入-净占比', 0),
                    "超大单净流入-净额": latest_data.get('超大单净流入-净额', 0),
                    "超大单净流入-净占比": latest_data.get('超大单净流入-净占比', 0),
                    "大单净流入-净额": latest_data.get('大单净流入-净额', 0),
                    "大单净流入-净占比": latest_data.get('大单净流入-净占比', 0),
                    "中单净流入-净额": latest_data.get('中单净流入-净额', 0),
                    "中单净流入-净占比": latest_data.get('中单净流入-净占比', 0),
                    "小单净流入-净额": latest_data.get('小单净流入-净额', 0),
                    "小单净流入-净占比": latest_data.get('小单净流入-净占比', 0),
                }
            else:
                return {"error": f"未找到股票代码 {symbol} 的资金流向数据"}
                
        except Exception as e:
            print(f"获取股票 {symbol} 资金流向失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_market_overview() -> dict:
        """获取A股市场概览"""
        try:
            # 获取市场概览数据
            market_data = {
                "上证指数": {},
                "深证成指": {},
                "创业板指": {},
            }
            
            # 获取主要指数实时数据
            index_spot = ak.index_zh_a_spot()
            
            for index_name in ["上证指数", "深证成指", "创业板指"]:
                index_info = index_spot[index_spot['名称'] == index_name]
                if not index_info.empty:
                    index_info = index_info.iloc[0]
                    market_data[index_name] = {
                        "最新价": index_info.get('最新价', 0),
                        "涨跌额": index_info.get('涨跌额', 0),
                        "涨跌幅": index_info.get('涨跌幅', 0),
                        "开盘价": index_info.get('开盘价', 0),
                        "最高价": index_info.get('最高价', 0),
                        "最低价": index_info.get('最低价', 0),
                        "昨收价": index_info.get('昨收价', 0),
                        "成交量": index_info.get('成交量', 0),
                        "成交额": index_info.get('成交额', 0),
                    }
            
            return market_data
            
        except Exception as e:
            print(f"获取市场概览失败: {e}")
            return {"error": str(e)} 