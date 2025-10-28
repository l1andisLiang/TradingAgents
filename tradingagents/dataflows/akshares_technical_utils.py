# A股技术指标工具 - 基于AKShare + StockStats

import akshare as ak
from typing import Annotated, Optional
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
import os
from stockstats import wrap

from .utils import save_output, SavePathType
from .config import get_config


class AKShareTechnicalUtils:
    """A股技术指标工具类 - 兼容StockStats"""

    @staticmethod
    def get_stock_stats(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        indicator: Annotated[str, "技术指标名称，如 'rsi', 'macd', 'boll'等"],
        curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
        online: Annotated[bool, "是否在线获取数据"] = True,
    ) -> str:
        """获取A股技术指标数据"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取股票数据
            if online:
                # 在线获取最新数据
                end_date = datetime.strptime(curr_date, "%Y-%m-%d")
                start_date = end_date - timedelta(days=365)  # 获取一年的数据用于计算指标
                
                stock_data = ak.stock_zh_a_hist(
                    symbol=symbol_clean,
                    period="daily",
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=end_date.strftime("%Y%m%d"),
                    adjust="qfq"
                )
                
                if stock_data.empty:
                    return f"无法获取股票 {symbol} 的数据"
                
                # 标准化列名
                stock_data.rename(columns={
                    '日期': 'Date',
                    '开盘': 'Open',
                    '收盘': 'Close', 
                    '最高': 'High',
                    '最低': 'Low',
                    '成交量': 'Volume'
                }, inplace=True)
                
                # 确保日期格式正确
                stock_data['Date'] = pd.to_datetime(stock_data['日期'] if '日期' in stock_data.columns else stock_data['Date'])
                stock_data = stock_data.set_index('Date').sort_index()
                
            else:
                # 从缓存读取数据
                config = get_config()
                cache_file = os.path.join(
                    config["data_cache_dir"],
                    f"{symbol_clean}-AKShare-data.csv"
                )
                
                if os.path.exists(cache_file):
                    stock_data = pd.read_csv(cache_file, index_col=0, parse_dates=True)
                else:
                    return f"缓存文件不存在: {cache_file}"
            
            # 使用StockStats计算技术指标
            df = wrap(stock_data)
            
            # 计算指标
            try:
                indicator_value = df[indicator]
                
                # 获取指定日期的指标值
                curr_date_dt = pd.to_datetime(curr_date)
                
                # 查找最接近指定日期的数据
                if curr_date_dt in indicator_value.index:
                    result_value = indicator_value.loc[curr_date_dt]
                else:
                    # 查找最近的交易日
                    available_dates = indicator_value.index[indicator_value.index <= curr_date_dt]
                    if len(available_dates) > 0:
                        latest_date = available_dates.max()
                        result_value = indicator_value.loc[latest_date]
                    else:
                        return f"指定日期 {curr_date} 之前无可用数据"
                
                if pd.isna(result_value):
                    return f"指标 {indicator} 在日期 {curr_date} 的值为空"
                    
                return f"股票 {symbol} 在 {curr_date} 的 {indicator} 值为: {result_value}"
                
            except KeyError:
                return f"不支持的技术指标: {indicator}"
            except Exception as e:
                return f"计算指标 {indicator} 时发生错误: {e}"
                
        except Exception as e:
            return f"获取股票 {symbol} 技术指标失败: {e}"

    @staticmethod
    def get_multiple_indicators(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        indicators: Annotated[list, "技术指标列表，如 ['rsi', 'macd', 'boll']"],
        curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
        online: Annotated[bool, "是否在线获取数据"] = True,
    ) -> dict:
        """批量获取多个技术指标"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 获取股票数据（逻辑与上面相同）
            if online:
                end_date = datetime.strptime(curr_date, "%Y-%m-%d")
                start_date = end_date - timedelta(days=365)
                
                stock_data = ak.stock_zh_a_hist(
                    symbol=symbol_clean,
                    period="daily",
                    start_date=start_date.strftime("%Y%m%d"),
                    end_date=end_date.strftime("%Y%m%d"),
                    adjust="qfq"
                )
                
                if stock_data.empty:
                    return {"error": f"无法获取股票 {symbol} 的数据"}
                
                stock_data.rename(columns={
                    '日期': 'Date',
                    '开盘': 'Open',
                    '收盘': 'Close',
                    '最高': 'High', 
                    '最低': 'Low',
                    '成交量': 'Volume'
                }, inplace=True)
                
                stock_data['Date'] = pd.to_datetime(stock_data['日期'] if '日期' in stock_data.columns else stock_data['Date'])
                stock_data = stock_data.set_index('Date').sort_index()
                
            else:
                config = get_config()
                cache_file = os.path.join(
                    config["data_cache_dir"],
                    f"{symbol_clean}-AKShare-data.csv"
                )
                
                if os.path.exists(cache_file):
                    stock_data = pd.read_csv(cache_file, index_col=0, parse_dates=True)
                else:
                    return {"error": f"缓存文件不存在: {cache_file}"}
            
            # 使用StockStats计算指标
            df = wrap(stock_data)
            curr_date_dt = pd.to_datetime(curr_date)
            
            results = {}
            
            for indicator in indicators:
                try:
                    indicator_values = df[indicator]
                    
                    # 获取指定日期的值
                    if curr_date_dt in indicator_values.index:
                        value = indicator_values.loc[curr_date_dt]
                    else:
                        available_dates = indicator_values.index[indicator_values.index <= curr_date_dt]
                        if len(available_dates) > 0:
                            latest_date = available_dates.max()
                            value = indicator_values.loc[latest_date]
                        else:
                            value = None
                    
                    results[indicator] = value if not pd.isna(value) else None
                    
                except Exception as e:
                    results[indicator] = f"错误: {e}"
            
            return results
            
        except Exception as e:
            return {"error": f"批量获取指标失败: {e}"}

    @staticmethod
    def get_comprehensive_analysis(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        curr_date: Annotated[str, "当前日期，格式 YYYY-MM-DD"],
        online: Annotated[bool, "是否在线获取数据"] = True,
    ) -> dict:
        """获取综合技术分析报告"""
        try:
            # 定义常用技术指标
            key_indicators = [
                'close', 'close_10_ema', 'close_50_sma', 'close_200_sma',
                'rsi', 'macd', 'macds', 'macdh',
                'boll', 'boll_ub', 'boll_lb', 'atr',
                'volume', 'vwma'
            ]
            
            # 获取所有指标
            indicators_data = AKShareTechnicalUtils.get_multiple_indicators(
                symbol, key_indicators, curr_date, online
            )
            
            if "error" in indicators_data:
                return indicators_data
            
            # 分析结果
            analysis = {
                "基本信息": {
                    "股票代码": symbol,
                    "分析日期": curr_date,
                    "收盘价": indicators_data.get('close', 'N/A'),
                },
                "趋势分析": {},
                "动量分析": {},
                "波动分析": {},
                "成交量分析": {},
                "综合评价": {},
            }
            
            # 趋势分析
            close = indicators_data.get('close')
            ema10 = indicators_data.get('close_10_ema') 
            sma50 = indicators_data.get('close_50_sma')
            sma200 = indicators_data.get('close_200_sma')
            
            if all(v is not None for v in [close, ema10, sma50, sma200]):
                analysis["趋势分析"] = {
                    "短期趋势": "看涨" if close > ema10 else "看跌",
                    "中期趋势": "看涨" if close > sma50 else "看跌", 
                    "长期趋势": "看涨" if close > sma200 else "看跌",
                    "均线排列": "多头排列" if ema10 > sma50 > sma200 else "空头排列" if ema10 < sma50 < sma200 else "混乱",
                }
            
            # 动量分析
            rsi = indicators_data.get('rsi')
            macd = indicators_data.get('macd')
            macd_signal = indicators_data.get('macds')
            
            if rsi is not None:
                if rsi > 70:
                    rsi_signal = "超买"
                elif rsi < 30:
                    rsi_signal = "超卖"
                else:
                    rsi_signal = "正常"
                    
                analysis["动量分析"]["RSI信号"] = rsi_signal
                analysis["动量分析"]["RSI值"] = rsi
            
            if macd is not None and macd_signal is not None:
                analysis["动量分析"]["MACD信号"] = "金叉" if macd > macd_signal else "死叉"
                analysis["动量分析"]["MACD值"] = macd
            
            # 波动分析
            boll_upper = indicators_data.get('boll_ub')
            boll_lower = indicators_data.get('boll_lb')
            atr = indicators_data.get('atr')
            
            if all(v is not None for v in [close, boll_upper, boll_lower]):
                if close > boll_upper:
                    boll_position = "上轨突破"
                elif close < boll_lower:
                    boll_position = "下轨突破"
                else:
                    boll_position = "带内震荡"
                    
                analysis["波动分析"]["布林带位置"] = boll_position
                
            if atr is not None:
                analysis["波动分析"]["ATR波动率"] = atr
            
            # 成交量分析
            volume = indicators_data.get('volume')
            vwma = indicators_data.get('vwma')
            
            if volume is not None:
                analysis["成交量分析"]["成交量"] = volume
                
            if vwma is not None:
                analysis["成交量分析"]["量价关系"] = "量价配合" if close > vwma else "量价背离"
            
            return analysis
            
        except Exception as e:
            return {"error": f"获取综合分析失败: {e}"}

    @staticmethod
    def cache_stock_data(
        symbol: Annotated[str, "股票代码，如 '000001'"],
        days_back: Annotated[int, "回看天数"] = 500,
    ) -> str:
        """缓存股票数据到本地"""
        try:
            symbol_clean = symbol.split('.')[0] if '.' in symbol else symbol
            
            # 计算日期范围
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # 获取数据
            stock_data = ak.stock_zh_a_hist(
                symbol=symbol_clean,
                period="daily",
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d"),
                adjust="qfq"
            )
            
            if stock_data.empty:
                return f"无法获取股票 {symbol} 的数据"
            
            # 标准化列名
            stock_data.rename(columns={
                '日期': 'Date',
                '开盘': 'Open',
                '收盘': 'Close',
                '最高': 'High',
                '最低': 'Low', 
                '成交量': 'Volume'
            }, inplace=True)
            
            # 保存到缓存
            config = get_config()
            os.makedirs(config["data_cache_dir"], exist_ok=True)
            
            cache_file = os.path.join(
                config["data_cache_dir"],
                f"{symbol_clean}-AKShare-data.csv"
            )
            
            stock_data.to_csv(cache_file, index=False)
            
            return f"股票 {symbol} 的数据已缓存到 {cache_file}"
            
        except Exception as e:
            return f"缓存股票 {symbol} 数据失败: {e}" 