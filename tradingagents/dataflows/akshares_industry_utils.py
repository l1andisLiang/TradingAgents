# A股行业数据获取工具 - 基于AKShare

import akshare as ak
from typing import Annotated, Optional, List
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

from .utils import save_output, SavePathType


class AKShareIndustryUtils:
    """A股行业数据获取工具类"""

    @staticmethod
    def get_industry_overview(
        save_path: SavePathType = None,
    ) -> dict:
        """获取A股行业概览"""
        try:
            result = {
                "申万行业": {},
                "概念板块": {},
                "地域板块": {},
            }
            
            # 获取申万行业分类
            try:
                sw_industry = ak.sw_index_spot()
                result["申万行业"] = {
                    "总数": len(sw_industry),
                    "涨跌分布": sw_industry['涨跌幅'].describe().to_dict() if '涨跌幅' in sw_industry.columns else {},
                    "前十行业": sw_industry.head(10).to_dict('records') if not sw_industry.empty else [],
                }
            except:
                result["申万行业"] = {"error": "无法获取申万行业数据"}
            
            # 获取概念板块
            try:
                concept_board = ak.stock_board_concept_name_em()
                result["概念板块"] = {
                    "总数": len(concept_board),
                    "热门概念": concept_board.head(10).to_dict('records') if not concept_board.empty else [],
                }
            except:
                result["概念板块"] = {"error": "无法获取概念板块数据"}
            
            # 获取地域板块
            try:
                area_board = ak.stock_board_name_em()
                area_data = area_board[area_board['板块类型'] == '地域板块'] if '板块类型' in area_board.columns else area_board
                result["地域板块"] = {
                    "总数": len(area_data),
                    "热门地区": area_data.head(10).to_dict('records') if not area_data.empty else [],
                }
            except:
                result["地域板块"] = {"error": "无法获取地域板块数据"}
                
            if save_path:
                pd.DataFrame([result]).to_json(save_path, orient='records', force_ascii=False, indent=2)
                print(f"行业概览已保存到 {save_path}")
                
            return result
            
        except Exception as e:
            print(f"获取行业概览失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_industry_performance(
        industry_name: Annotated[str, "行业名称，如 '银行'"] = None,
        limit: Annotated[int, "返回数量限制"] = 20,
        save_path: SavePathType = None,
    ) -> dict:
        """获取行业表现数据"""
        try:
            result = {
                "行业排行": {},
                "资金流向": {},
                "涨跌分布": {},
            }
            
            # 获取行业排行
            try:
                industry_rank = ak.stock_board_industry_name_em()
                if industry_name and not industry_rank.empty:
                    industry_data = industry_rank[industry_rank['板块名称'].str.contains(industry_name, na=False)]
                    result["行业排行"] = industry_data.head(limit).to_dict('records')
                else:
                    result["行业排行"] = industry_rank.head(limit).to_dict('records') if not industry_rank.empty else []
            except:
                result["行业排行"] = []
            
            # 获取行业资金流向
            try:
                industry_fund_flow = ak.stock_board_industry_fund_flow_rank()
                if industry_name and not industry_fund_flow.empty:
                    fund_flow_data = industry_fund_flow[industry_fund_flow['板块名称'].str.contains(industry_name, na=False)]
                    result["资金流向"] = fund_flow_data.head(limit).to_dict('records')
                else:
                    result["资金流向"] = industry_fund_flow.head(limit).to_dict('records') if not industry_fund_flow.empty else []
            except:
                result["资金流向"] = []
            
            # 计算涨跌分布
            try:
                if result["行业排行"]:
                    industry_df = pd.DataFrame(result["行业排行"])
                    if '涨跌幅' in industry_df.columns:
                        result["涨跌分布"] = {
                            "上涨行业数": len(industry_df[industry_df['涨跌幅'] > 0]),
                            "下跌行业数": len(industry_df[industry_df['涨跌幅'] < 0]),
                            "平盘行业数": len(industry_df[industry_df['涨跌幅'] == 0]),
                            "平均涨跌幅": float(industry_df['涨跌幅'].mean()),
                            "最大涨幅": float(industry_df['涨跌幅'].max()),
                            "最大跌幅": float(industry_df['涨跌幅'].min()),
                        }
            except:
                result["涨跌分布"] = {}
                
            if save_path:
                pd.DataFrame([result]).to_json(save_path, orient='records', force_ascii=False, indent=2)
                print(f"行业表现数据已保存到 {save_path}")
                
            return result
            
        except Exception as e:
            print(f"获取行业表现失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_concept_analysis(
        concept_name: Annotated[str, "概念名称，如 '人工智能'"] = None,
        limit: Annotated[int, "返回数量限制"] = 20,
        save_path: SavePathType = None,
    ) -> dict:
        """获取概念板块分析"""
        try:
            result = {
                "概念排行": {},
                "概念成份股": {},
                "热门概念": {},
            }
            
            # 获取概念板块排行
            try:
                concept_rank = ak.stock_board_concept_name_em()
                if concept_name and not concept_rank.empty:
                    concept_data = concept_rank[concept_rank['板块名称'].str.contains(concept_name, na=False)]
                    result["概念排行"] = concept_data.head(limit).to_dict('records')
                else:
                    result["概念排行"] = concept_rank.head(limit).to_dict('records') if not concept_rank.empty else []
            except:
                result["概念排行"] = []
            
            # 获取概念成份股
            try:
                if concept_name:
                    concept_cons = ak.stock_board_concept_cons_em(symbol=concept_name)
                    result["概念成份股"] = concept_cons.head(limit).to_dict('records') if not concept_cons.empty else []
                else:
                    result["概念成份股"] = []
            except:
                result["概念成份股"] = []
            
            # 获取热门概念（按涨跌幅排序）
            try:
                if result["概念排行"]:
                    concept_df = pd.DataFrame(result["概念排行"])
                    if '涨跌幅' in concept_df.columns:
                        hot_concepts = concept_df.nlargest(10, '涨跌幅')
                        result["热门概念"] = hot_concepts.to_dict('records')
            except:
                result["热门概念"] = []
                
            if save_path:
                pd.DataFrame([result]).to_json(save_path, orient='records', force_ascii=False, indent=2)
                print(f"概念分析数据已保存到 {save_path}")
                
            return result
            
        except Exception as e:
            print(f"获取概念分析失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_industry_rotation(
        days_back: Annotated[int, "回看天数"] = 5,
        save_path: SavePathType = None,
    ) -> dict:
        """获取行业轮动分析"""
        try:
            result = {
                "强势行业": {},
                "弱势行业": {},
                "轮动特征": {},
            }
            
            # 获取行业数据
            try:
                industry_data = ak.stock_board_industry_name_em()
                
                if not industry_data.empty and '涨跌幅' in industry_data.columns:
                    # 按涨跌幅排序
                    sorted_industries = industry_data.sort_values('涨跌幅', ascending=False)
                    
                    # 强势行业（涨幅前10）
                    result["强势行业"] = sorted_industries.head(10).to_dict('records')
                    
                    # 弱势行业（跌幅前10）
                    result["弱势行业"] = sorted_industries.tail(10).to_dict('records')
                    
                    # 轮动特征分析
                    total_industries = len(industry_data)
                    up_count = len(industry_data[industry_data['涨跌幅'] > 0])
                    down_count = len(industry_data[industry_data['涨跌幅'] < 0])
                    
                    result["轮动特征"] = {
                        "总行业数": total_industries,
                        "上涨行业数": up_count,
                        "下跌行业数": down_count,
                        "上涨占比": round(up_count / total_industries * 100, 2) if total_industries > 0 else 0,
                        "下跌占比": round(down_count / total_industries * 100, 2) if total_industries > 0 else 0,
                        "市场情绪": "偏多" if up_count > down_count else "偏空" if down_count > up_count else "震荡",
                    }
                    
            except:
                result = {"error": "无法获取行业轮动数据"}
                
            if save_path:
                pd.DataFrame([result]).to_json(save_path, orient='records', force_ascii=False, indent=2)
                print(f"行业轮动分析已保存到 {save_path}")
                
            return result
            
        except Exception as e:
            print(f"获取行业轮动分析失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_hot_tracks(
        limit: Annotated[int, "热点数量限制"] = 15,
        save_path: SavePathType = None,
    ) -> dict:
        """获取市场热点追踪"""
        try:
            result = {
                "热门概念": {},
                "热门个股": {},
                "资金热点": {},
                "题材热点": {},
            }
            
            # 获取热门概念
            try:
                hot_concept = ak.stock_board_concept_name_em()
                if not hot_concept.empty and '涨跌幅' in hot_concept.columns:
                    hot_concept_sorted = hot_concept.sort_values('涨跌幅', ascending=False)
                    result["热门概念"] = hot_concept_sorted.head(limit).to_dict('records')
            except:
                result["热门概念"] = []
            
            # 获取热门个股
            try:
                hot_stocks = ak.stock_hot_rank_em()
                result["热门个股"] = hot_stocks.head(limit).to_dict('records') if not hot_stocks.empty else []
            except:
                result["热门个股"] = []
            
            # 获取资金热点（主力资金净流入排行）
            try:
                fund_flow_rank = ak.stock_individual_fund_flow_rank(indicator="今日")
                result["资金热点"] = fund_flow_rank.head(limit).to_dict('records') if not fund_flow_rank.empty else []
            except:
                result["资金热点"] = []
            
            # 获取涨停股票作为题材热点
            try:
                limit_up_stocks = ak.stock_zh_a_stop_profit_em(date=datetime.now().strftime("%Y%m%d"))
                result["题材热点"] = limit_up_stocks.head(limit).to_dict('records') if not limit_up_stocks.empty else []
            except:
                result["题材热点"] = []
                
            if save_path:
                pd.DataFrame([result]).to_json(save_path, orient='records', force_ascii=False, indent=2)
                print(f"热点追踪数据已保存到 {save_path}")
                
            return result
            
        except Exception as e:
            print(f"获取热点追踪失败: {e}")
            return {"error": str(e)}

    @staticmethod
    def get_sector_comparison(
        sector1: Annotated[str, "板块1名称"],
        sector2: Annotated[str, "板块2名称"],
        save_path: SavePathType = None,
    ) -> dict:
        """获取板块对比分析"""
        try:
            result = {
                "板块1数据": {},
                "板块2数据": {},
                "对比分析": {},
            }
            
            # 获取板块数据
            try:
                all_sectors = ak.stock_board_industry_name_em()
                
                # 查找板块1
                sector1_data = all_sectors[all_sectors['板块名称'].str.contains(sector1, na=False)]
                if not sector1_data.empty:
                    result["板块1数据"] = sector1_data.iloc[0].to_dict()
                
                # 查找板块2
                sector2_data = all_sectors[all_sectors['板块名称'].str.contains(sector2, na=False)]
                if not sector2_data.empty:
                    result["板块2数据"] = sector2_data.iloc[0].to_dict()
                
                # 对比分析
                if result["板块1数据"] and result["板块2数据"]:
                    s1_change = result["板块1数据"].get('涨跌幅', 0)
                    s2_change = result["板块2数据"].get('涨跌幅', 0)
                    
                    result["对比分析"] = {
                        "涨跌幅差异": round(s1_change - s2_change, 2),
                        "强弱对比": sector1 if s1_change > s2_change else sector2,
                        "相对表现": "强于" if s1_change > s2_change else "弱于" if s1_change < s2_change else "持平",
                    }
                    
            except:
                result = {"error": "无法获取板块对比数据"}
                
            if save_path:
                pd.DataFrame([result]).to_json(save_path, orient='records', force_ascii=False, indent=2)
                print(f"板块对比分析已保存到 {save_path}")
                
            return result
            
        except Exception as e:
            print(f"获取板块对比分析失败: {e}")
            return {"error": str(e)} 