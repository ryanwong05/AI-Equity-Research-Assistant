"""
fundamental.py

功能：
1. 读取 Alpha Vantage Company Overview 数据
2. 分析估值、增长、盈利能力和财务健康
3. 给出各模块评分与解释
4. 生成总评分和自然语言总结

注意：
这个文件本身不会调用 Alpha Vantage API。
它只分析已经获取并保存的数据，因此不会消耗新的 Alpha Vantage token。
"""

from typing import Any, Optional


# ============================================================
# 数据转换工具
# ============================================================

# 整个fundamentals的第一个工具函数
# 为什么需要他，因为alpha vantage返回的数据非常乱
# 所以我们需要一个函数，无论输入是什么，都返回float or None
def safe_float(value: Any) -> Optional[float]: # Optional Float = Float/None
    """
    尝试把输入转换为 float。

    Alpha Vantage 有时会返回：
    - "38.03"
    - "None"
    - "-"
    - ""
    - None

    无法转换时返回 None。
    """
    # 先处理常规情况，再讨论特殊情况
    if value is None:
        return None

    if isinstance(value, (int, float)):
        return float(value)

    # 去除前后空格，保证数据稳定性
    # 注意！！！这里和前面一行不可以互换，如果互换就会让原本是int/float变成str，就会无法识别
    value = str(value).strip()

    # 继续normalize，把所有大写的变成小写
    if value.lower() in {"", "none", "null", "n/a", "-", "--"}:
        return None

    # 处理百分号，例如 "35.1%"
    value = value.replace("%", "").replace(",", "")

    try:
        return float(value)
    except ValueError:
        return None


def to_percent(value: Any) -> Optional[float]:
    """
    将 Alpha Vantage 返回的小数增长率转换为百分数。

    例如：
    0.351 -> 35.1
    """
    number = safe_float(value)

    if number is None:
        return None

    return number * 100


def round_or_none(value: Optional[float], digits: int = 2) -> Optional[float]:
    """如果数值存在则四舍五入，否则返回 None。"""
    if value is None:
        return None

    return round(value, digits)


def clamp_score(score: float) -> float:
    """确保评分始终在 0 到 100 之间。"""
    return round(max(0.0, min(100.0, score)), 1)


def score_to_rating(score: float) -> str:
    """
    根据评分转换为等级。
    """
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 55:
        return "Fair"
    if score >= 40:
        return "Weak"

    return "Poor"


def format_metric(value: Optional[float], suffix: str = "") -> str:
    """
    将指标转换成适合展示的文字。
    """
    if value is None:
        return "暂无数据"

    return f"{value:.2f}{suffix}"


# ============================================================
# 估值分析
# ============================================================

def analyze_valuation(data: dict[str, Any]) -> dict[str, Any]:
    """
    分析估值。

    主要使用：
    - P/E
    - PEG
    - P/B
    - P/S
    """

    pe = safe_float(data.get("PERatio"))
    peg = safe_float(data.get("PEGRatio"))
    pb = safe_float(data.get("PriceToBookRatio"))
    ps = safe_float(data.get("PriceToSalesRatioTTM"))

    score_parts: list[float] = []
    reasons: list[str] = []

    # -------------------------
    # P/E 评分
    # -------------------------
    if pe is not None:
        if pe <= 0:
            pe_score = 30
            reasons.append(
                f"P/E 为 {pe:.2f}，可能意味着公司当前盈利为负，估值参考意义有限。"
            )
        elif pe < 15:
            pe_score = 90
            reasons.append(
                f"P/E 为 {pe:.2f}，估值相对较低。"
            )
        elif pe < 25:
            pe_score = 78
            reasons.append(
                f"P/E 为 {pe:.2f}，估值处于相对合理区间。"
            )
        elif pe < 35:
            pe_score = 62
            reasons.append(
                f"P/E 为 {pe:.2f}，市场已经给予公司一定增长溢价。"
            )
        elif pe < 50:
            pe_score = 45
            reasons.append(
                f"P/E 为 {pe:.2f}，估值较高，需要较强的盈利增长来支撑。"
            )
        else:
            pe_score = 25
            reasons.append(
                f"P/E 为 {pe:.2f}，估值非常高，未来业绩不及预期时可能面临较大回调压力。"
            )

        score_parts.append(pe_score)
    else:
        reasons.append("暂无有效 P/E 数据。")

    # -------------------------
    # PEG 评分
    # -------------------------
    if peg is not None:
        if peg <= 0:
            peg_score = 35
            reasons.append(
                f"PEG 为 {peg:.2f}，可能受到负增长或异常数据影响。"
            )
        elif peg < 1:
            peg_score = 95
            reasons.append(
                f"PEG 为 {peg:.2f}，当前估值相对于增长速度较有吸引力。"
            )
        elif peg < 1.5:
            peg_score = 78
            reasons.append(
                f"PEG 为 {peg:.2f}，估值与增长速度基本匹配。"
            )
        elif peg < 2:
            peg_score = 62
            reasons.append(
                f"PEG 为 {peg:.2f}，估值略高，但仍可能被增长支撑。"
            )
        elif peg < 3:
            peg_score = 42
            reasons.append(
                f"PEG 为 {peg:.2f}，估值相对增长水平偏高。"
            )
        else:
            peg_score = 25
            reasons.append(
                f"PEG 为 {peg:.2f}，估值明显高于当前增长水平。"
            )

        score_parts.append(peg_score)
    else:
        reasons.append("暂无有效 PEG 数据。")

    # -------------------------
    # P/B 评分
    # -------------------------
    if pb is not None:
        if pb < 1:
            pb_score = 92
            reasons.append(
                f"P/B 为 {pb:.2f}，股价低于账面价值，但需要关注资产质量。"
            )
        elif pb < 3:
            pb_score = 78
            reasons.append(
                f"P/B 为 {pb:.2f}，市净率处于较合理区间。"
            )
        elif pb < 6:
            pb_score = 58
            reasons.append(
                f"P/B 为 {pb:.2f}，市场对公司的盈利能力给予了较高溢价。"
            )
        elif pb < 10:
            pb_score = 42
            reasons.append(
                f"P/B 为 {pb:.2f}，账面估值偏高。"
            )
        else:
            pb_score = 25
            reasons.append(
                f"P/B 为 {pb:.2f}，相对于净资产的估值非常高。"
            )

        score_parts.append(pb_score)
    else:
        reasons.append("暂无有效 P/B 数据。")

    # -------------------------
    # P/S 评分
    # -------------------------
    if ps is not None:
        if ps < 2:
            ps_score = 88
            reasons.append(
                f"P/S 为 {ps:.2f}，收入估值相对较低。"
            )
        elif ps < 5:
            ps_score = 72
            reasons.append(
                f"P/S 为 {ps:.2f}，收入估值处于合理至略高水平。"
            )
        elif ps < 10:
            ps_score = 50
            reasons.append(
                f"P/S 为 {ps:.2f}，市场对未来收入增长预期较高。"
            )
        else:
            ps_score = 28
            reasons.append(
                f"P/S 为 {ps:.2f}，收入估值非常高。"
            )

        score_parts.append(ps_score)

    if score_parts:
        score = sum(score_parts) / len(score_parts)
    else:
        score = 50

    score = clamp_score(score)

    return {
        "score": score,
        "rating": score_to_rating(score),
        "metrics": {
            "pe_ratio": round_or_none(pe),
            "peg_ratio": round_or_none(peg),
            "price_to_book": round_or_none(pb),
            "price_to_sales": round_or_none(ps),
        },
        "reasons": reasons,
    }


# ============================================================
# 增长分析
# ============================================================

def analyze_growth(data: dict[str, Any]) -> dict[str, Any]:
    """
    分析公司增长。

    主要使用：
    - QuarterlyRevenueGrowthYOY
    - QuarterlyEarningsGrowthYOY
    """

    revenue_growth = to_percent(
        data.get("QuarterlyRevenueGrowthYOY")
    )

    earnings_growth = to_percent(
        data.get("QuarterlyEarningsGrowthYOY")
    )

    score_parts: list[float] = []
    reasons: list[str] = []

    # -------------------------
    # 营收增长
    # -------------------------
    if revenue_growth is not None:
        if revenue_growth >= 30:
            revenue_score = 95
            reasons.append(
                f"季度营收同比增长 {revenue_growth:.1f}%，增长非常强劲。"
            )
        elif revenue_growth >= 15:
            revenue_score = 85
            reasons.append(
                f"季度营收同比增长 {revenue_growth:.1f}%，增长表现优秀。"
            )
        elif revenue_growth >= 5:
            revenue_score = 70
            reasons.append(
                f"季度营收同比增长 {revenue_growth:.1f}%，保持稳定增长。"
            )
        elif revenue_growth >= 0:
            revenue_score = 55
            reasons.append(
                f"季度营收同比增长 {revenue_growth:.1f}%，增长速度较缓慢。"
            )
        elif revenue_growth >= -10:
            revenue_score = 38
            reasons.append(
                f"季度营收同比下降 {abs(revenue_growth):.1f}%，公司收入面临一定压力。"
            )
        else:
            revenue_score = 20
            reasons.append(
                f"季度营收同比下降 {abs(revenue_growth):.1f}%，收入出现明显收缩。"
            )

        score_parts.append(revenue_score)
    else:
        reasons.append("暂无有效季度营收增长数据。")

    # -------------------------
    # 盈利增长
    # -------------------------
    if earnings_growth is not None:
        if earnings_growth >= 30:
            earnings_score = 95
            reasons.append(
                f"季度盈利同比增长 {earnings_growth:.1f}%，盈利增长非常强劲。"
            )
        elif earnings_growth >= 15:
            earnings_score = 85
            reasons.append(
                f"季度盈利同比增长 {earnings_growth:.1f}%，盈利表现优秀。"
            )
        elif earnings_growth >= 5:
            earnings_score = 70
            reasons.append(
                f"季度盈利同比增长 {earnings_growth:.1f}%，盈利保持稳定增长。"
            )
        elif earnings_growth >= 0:
            earnings_score = 55
            reasons.append(
                f"季度盈利同比增长 {earnings_growth:.1f}%，盈利增速较慢。"
            )
        elif earnings_growth >= -10:
            earnings_score = 38
            reasons.append(
                f"季度盈利同比下降 {abs(earnings_growth):.1f}%，盈利能力有所承压。"
            )
        else:
            earnings_score = 20
            reasons.append(
                f"季度盈利同比下降 {abs(earnings_growth):.1f}%，盈利出现明显恶化。"
            )

        score_parts.append(earnings_score)
    else:
        reasons.append("暂无有效季度盈利增长数据。")

    if score_parts:
        score = sum(score_parts) / len(score_parts)
    else:
        score = 50

    score = clamp_score(score)

    return {
        "score": score,
        "rating": score_to_rating(score),
        "metrics": {
            "quarterly_revenue_growth_yoy_percent":
                round_or_none(revenue_growth),
            "quarterly_earnings_growth_yoy_percent":
                round_or_none(earnings_growth),
        },
        "reasons": reasons,
    }


# ============================================================
# 盈利能力分析
# ============================================================

def analyze_profitability(data: dict[str, Any]) -> dict[str, Any]:
    """
    分析盈利能力。

    主要使用：
    - ProfitMargin
    - OperatingMarginTTM
    - ReturnOnEquityTTM
    - ReturnOnAssetsTTM
    """

    profit_margin = to_percent(data.get("ProfitMargin"))
    operating_margin = to_percent(data.get("OperatingMarginTTM"))
    roe = to_percent(data.get("ReturnOnEquityTTM"))
    roa = to_percent(data.get("ReturnOnAssetsTTM"))

    score_parts: list[float] = []
    reasons: list[str] = []

    # -------------------------
    # 净利润率
    # -------------------------
    if profit_margin is not None:
        if profit_margin >= 30:
            margin_score = 95
            reasons.append(
                f"净利润率为 {profit_margin:.1f}%，盈利效率非常优秀。"
            )
        elif profit_margin >= 20:
            margin_score = 86
            reasons.append(
                f"净利润率为 {profit_margin:.1f}%，盈利能力优秀。"
            )
        elif profit_margin >= 10:
            margin_score = 72
            reasons.append(
                f"净利润率为 {profit_margin:.1f}%，盈利能力良好。"
            )
        elif profit_margin >= 5:
            margin_score = 58
            reasons.append(
                f"净利润率为 {profit_margin:.1f}%，盈利能力一般。"
            )
        elif profit_margin >= 0:
            margin_score = 42
            reasons.append(
                f"净利润率为 {profit_margin:.1f}%，利润空间较薄。"
            )
        else:
            margin_score = 18
            reasons.append(
                f"净利润率为 {profit_margin:.1f}%，公司当前处于亏损状态。"
            )

        score_parts.append(margin_score)
    else:
        reasons.append("暂无有效净利润率数据。")

    # -------------------------
    # 营业利润率
    # -------------------------
    if operating_margin is not None:
        if operating_margin >= 30:
            operating_score = 95
            reasons.append(
                f"营业利润率为 {operating_margin:.1f}%，主营业务盈利能力非常强。"
            )
        elif operating_margin >= 20:
            operating_score = 85
            reasons.append(
                f"营业利润率为 {operating_margin:.1f}%，主营业务盈利能力优秀。"
            )
        elif operating_margin >= 10:
            operating_score = 70
            reasons.append(
                f"营业利润率为 {operating_margin:.1f}%，主营业务盈利能力良好。"
            )
        elif operating_margin >= 5:
            operating_score = 55
            reasons.append(
                f"营业利润率为 {operating_margin:.1f}%，主营业务利润空间一般。"
            )
        elif operating_margin >= 0:
            operating_score = 40
            reasons.append(
                f"营业利润率为 {operating_margin:.1f}%，主营业务利润空间较低。"
            )
        else:
            operating_score = 18
            reasons.append(
                f"营业利润率为 {operating_margin:.1f}%，主营业务处于亏损状态。"
            )

        score_parts.append(operating_score)

    # -------------------------
    # ROE
    # -------------------------
    if roe is not None:
        if roe >= 25:
            roe_score = 95
            reasons.append(
                f"ROE 为 {roe:.1f}%，股东资本回报率非常优秀。"
            )
        elif roe >= 15:
            roe_score = 82
            reasons.append(
                f"ROE 为 {roe:.1f}%，股东资本使用效率较高。"
            )
        elif roe >= 10:
            roe_score = 68
            reasons.append(
                f"ROE 为 {roe:.1f}%，股东资本回报表现良好。"
            )
        elif roe >= 5:
            roe_score = 52
            reasons.append(
                f"ROE 为 {roe:.1f}%，股东资本回报表现一般。"
            )
        elif roe >= 0:
            roe_score = 38
            reasons.append(
                f"ROE 为 {roe:.1f}%，股东资本回报偏低。"
            )
        else:
            roe_score = 18
            reasons.append(
                f"ROE 为 {roe:.1f}%，公司未能为股东资本创造正回报。"
            )

        score_parts.append(roe_score)

    # -------------------------
    # ROA
    # -------------------------
    if roa is not None:
        if roa >= 15:
            roa_score = 92
            reasons.append(
                f"ROA 为 {roa:.1f}%，公司资产使用效率非常高。"
            )
        elif roa >= 8:
            roa_score = 78
            reasons.append(
                f"ROA 为 {roa:.1f}%，公司资产使用效率良好。"
            )
        elif roa >= 4:
            roa_score = 62
            reasons.append(
                f"ROA 为 {roa:.1f}%，公司资产回报表现一般。"
            )
        elif roa >= 0:
            roa_score = 42
            reasons.append(
                f"ROA 为 {roa:.1f}%，公司资产回报偏低。"
            )
        else:
            roa_score = 18
            reasons.append(
                f"ROA 为 {roa:.1f}%，公司资产未能产生正回报。"
            )

        score_parts.append(roa_score)

    if score_parts:
        score = sum(score_parts) / len(score_parts)
    else:
        score = 50

    score = clamp_score(score)

    return {
        "score": score,
        "rating": score_to_rating(score),
        "metrics": {
            "profit_margin_percent":
                round_or_none(profit_margin),
            "operating_margin_percent":
                round_or_none(operating_margin),
            "return_on_equity_percent":
                round_or_none(roe),
            "return_on_assets_percent":
                round_or_none(roa),
        },
        "reasons": reasons,
    }


# ============================================================
# 财务健康分析
# ============================================================

def analyze_financial_health(
    data: dict[str, Any]
) -> dict[str, Any]:
    """
    分析财务健康情况。

    Alpha Vantage Company Overview 能提供的债务数据较有限，
    因此这里主要使用：
    - MarketCapitalization
    - DividendYield
    - Beta

    这个模块暂时属于 MVP 简化版本。
    """

    market_cap = safe_float(data.get("MarketCapitalization"))
    dividend_yield = to_percent(data.get("DividendYield"))
    beta = safe_float(data.get("Beta"))

    score_parts: list[float] = []
    reasons: list[str] = []

    # -------------------------
    # 市值稳定性
    # -------------------------
    if market_cap is not None:
        if market_cap >= 200_000_000_000:
            market_cap_score = 88
            reasons.append(
                "公司属于超大型企业，通常具有更强的市场地位和融资能力。"
            )
        elif market_cap >= 50_000_000_000:
            market_cap_score = 80
            reasons.append(
                "公司属于大型企业，整体经营稳定性通常较强。"
            )
        elif market_cap >= 10_000_000_000:
            market_cap_score = 70
            reasons.append(
                "公司具有一定规模，但仍需要关注行业周期和竞争风险。"
            )
        elif market_cap >= 2_000_000_000:
            market_cap_score = 58
            reasons.append(
                "公司属于中型企业，发展潜力和经营波动可能同时较高。"
            )
        else:
            market_cap_score = 45
            reasons.append(
                "公司规模相对较小，股价和经营表现可能具有更高波动性。"
            )

        score_parts.append(market_cap_score)

    # -------------------------
    # Beta 波动性
    # -------------------------
    if beta is not None:
        if beta < 0:
            beta_score = 55
            reasons.append(
                f"Beta 为 {beta:.2f}，股价与整体市场的关系较为特殊。"
            )
        elif beta < 0.8:
            beta_score = 85
            reasons.append(
                f"Beta 为 {beta:.2f}，历史波动通常低于整体市场。"
            )
        elif beta <= 1.2:
            beta_score = 75
            reasons.append(
                f"Beta 为 {beta:.2f}，历史波动与整体市场较为接近。"
            )
        elif beta <= 1.6:
            beta_score = 58
            reasons.append(
                f"Beta 为 {beta:.2f}，股价波动高于整体市场。"
            )
        else:
            beta_score = 40
            reasons.append(
                f"Beta 为 {beta:.2f}，股价历史波动明显高于整体市场。"
            )

        score_parts.append(beta_score)

    # -------------------------
    # 股息率
    # -------------------------
    if dividend_yield is not None:
        if dividend_yield >= 4:
            dividend_score = 82
            reasons.append(
                f"股息率为 {dividend_yield:.2f}%，能够提供较高现金回报。"
            )
        elif dividend_yield >= 2:
            dividend_score = 75
            reasons.append(
                f"股息率为 {dividend_yield:.2f}%，具有一定股息回报。"
            )
        elif dividend_yield > 0:
            dividend_score = 65
            reasons.append(
                f"股息率为 {dividend_yield:.2f}%，股息回报相对有限。"
            )
        else:
            dividend_score = 55
            reasons.append(
                "公司目前没有明显股息回报，投资回报主要依赖股价增长。"
            )

        score_parts.append(dividend_score)

    if score_parts:
        score = sum(score_parts) / len(score_parts)
    else:
        score = 50
        reasons.append(
            "当前可用的财务健康数据有限，暂时给予中性评分。"
        )

    score = clamp_score(score)

    return {
        "score": score,
        "rating": score_to_rating(score),
        "metrics": {
            "market_capitalization":
                round_or_none(market_cap),
            "dividend_yield_percent":
                round_or_none(dividend_yield),
            "beta":
                round_or_none(beta),
        },
        "reasons": reasons,
    }


# ============================================================
# 总结生成
# ============================================================

def build_summary(
    company_name: str,
    valuation: dict[str, Any],
    growth: dict[str, Any],
    profitability: dict[str, Any],
    financial_health: dict[str, Any],
    overall_score: float,
) -> str:
    """
    根据各模块评分生成自然语言总结。

    这里是规则驱动的 Summary Engine，
    不需要调用大语言模型，也不会消耗 AI token。
    """

    paragraphs: list[str] = []

    # -------------------------
    # 公司整体表现
    # -------------------------
    if overall_score >= 85:
        paragraphs.append(
            f"{company_name} 的整体基本面表现非常优秀。"
        )
    elif overall_score >= 70:
        paragraphs.append(
            f"{company_name} 的整体基本面表现良好。"
        )
    elif overall_score >= 55:
        paragraphs.append(
            f"{company_name} 的整体基本面表现中等，优势和风险并存。"
        )
    elif overall_score >= 40:
        paragraphs.append(
            f"{company_name} 的整体基本面偏弱，需要重点关注经营风险。"
        )
    else:
        paragraphs.append(
            f"{company_name} 的整体基本面表现较差，当前风险较高。"
        )

    # -------------------------
    # 增长评价
    # -------------------------
    growth_score = growth["score"]

    if growth_score >= 85:
        paragraphs.append(
            "公司的营收与盈利保持高速增长，当前成长性是最明显的优势之一。"
        )
    elif growth_score >= 70:
        paragraphs.append(
            "公司的收入和盈利保持良好增长，成长趋势较为健康。"
        )
    elif growth_score >= 55:
        paragraphs.append(
            "公司的增长表现相对稳定，但暂时缺乏非常强劲的增长动力。"
        )
    else:
        paragraphs.append(
            "公司的收入或盈利增长较弱，未来需要观察经营表现是否能够改善。"
        )

    # -------------------------
    # 盈利能力评价
    # -------------------------
    profitability_score = profitability["score"]

    if profitability_score >= 85:
        paragraphs.append(
            "公司拥有优秀的利润率和资本回报能力，说明其商业模式具有较强竞争力。"
        )
    elif profitability_score >= 70:
        paragraphs.append(
            "公司的盈利效率和资本回报表现良好。"
        )
    elif profitability_score >= 55:
        paragraphs.append(
            "公司的盈利能力处于一般水平，仍有进一步改善空间。"
        )
    else:
        paragraphs.append(
            "公司的利润率或资本回报偏低，盈利质量是当前主要弱点。"
        )

    # -------------------------
    # 估值评价
    # -------------------------
    valuation_score = valuation["score"]

    if valuation_score >= 80:
        paragraphs.append(
            "目前估值具有较高吸引力，市场价格相对于基本面较为合理。"
        )
    elif valuation_score >= 65:
        paragraphs.append(
            "目前估值整体合理，但并不属于明显低估。"
        )
    elif valuation_score >= 50:
        paragraphs.append(
            "目前估值处于合理至偏高区间，需要未来增长继续支撑当前价格。"
        )
    elif valuation_score >= 35:
        paragraphs.append(
            "目前估值较高，市场已经计入较强的未来增长预期。"
        )
    else:
        paragraphs.append(
            "目前估值非常高，若未来业绩不及预期，股价可能面临较大压力。"
        )

    # -------------------------
    # 财务健康评价
    # -------------------------
    health_score = financial_health["score"]

    if health_score >= 75:
        paragraphs.append(
            "公司的规模、稳定性与风险指标整体表现良好。"
        )
    elif health_score >= 55:
        paragraphs.append(
            "公司的财务稳定性处于中等水平。"
        )
    else:
        paragraphs.append(
            "公司的财务稳定性或市场波动风险需要进一步关注。"
        )

    # -------------------------
    # 最终结论
    # -------------------------
    if (
        growth_score >= 80
        and profitability_score >= 80
        and valuation_score < 60
    ):
        paragraphs.append(
            "总体来看，这是一家增长和盈利能力优秀、但估值偏贵的公司。"
            "其长期基本面具有吸引力，但在较高价格买入时，需要承担估值回落风险。"
        )

    elif (
        growth_score >= 70
        and profitability_score >= 70
        and valuation_score >= 65
    ):
        paragraphs.append(
            "总体来看，公司同时具备良好的经营质量和相对合理的估值，"
            "基本面与价格之间的匹配度较高。"
        )

    elif growth_score < 50 and valuation_score < 50:
        paragraphs.append(
            "总体来看，公司增长表现较弱，但估值仍然不低，当前风险收益比并不理想。"
        )

    else:
        paragraphs.append(
            "投资者应结合公司未来业绩、行业周期和当前股价，"
            "进一步判断其风险收益比。"
        )

    return "\n\n".join(paragraphs)


# ============================================================
# 主分析函数
# ============================================================

def analyze_fundamentals(
    data: dict[str, Any]
) -> dict[str, Any]:
    """
    基本面分析主函数。

    参数：
        data:
            Alpha Vantage Company Overview 返回的字典。

    返回：
        完整的基本面分析结果。
    """

    symbol = data.get("Symbol", "Unknown")
    company_name = data.get("Name", symbol)

    valuation = analyze_valuation(data)
    growth = analyze_growth(data)
    profitability = analyze_profitability(data)
    financial_health = analyze_financial_health(data)

    # 权重设置
    weights = {
        "valuation": 0.25,
        "growth": 0.30,
        "profitability": 0.30,
        "financial_health": 0.15,
    }

    overall_score = (
        valuation["score"] * weights["valuation"]
        + growth["score"] * weights["growth"]
        + profitability["score"] * weights["profitability"]
        + financial_health["score"] * weights["financial_health"]
    )

    overall_score = clamp_score(overall_score)

    summary = build_summary(
        company_name=company_name,
        valuation=valuation,
        growth=growth,
        profitability=profitability,
        financial_health=financial_health,
        overall_score=overall_score,
    )

    return {
        "symbol": symbol,
        "company_name": company_name,
        "overall_score": overall_score,
        "overall_rating": score_to_rating(overall_score),
        "valuation": valuation,
        "growth": growth,
        "profitability": profitability,
        "financial_health": financial_health,
        "summary": summary,
        "weights": weights,
    }