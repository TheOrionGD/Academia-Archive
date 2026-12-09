"""Pydantic data models for the 10-Subagent Finance Quantitative Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class FinancialProfileInput(BaseModel):
    """Initial investor/corporate profile input."""
    client_name: str = Field(default="Client-001", description="Client identifier or name.")
    portfolio_value: float = Field(default=250000.0, description="Total capital under management in USD.")
    holdings: Dict[str, float] = Field(
        default_factory=lambda: {"AAPL": 40.0, "NVDA": 30.0, "BND": 20.0, "CASH": 10.0},
        description="Asset ticker symbols mapped to their percentage allocation."
    )
    risk_tolerance: str = Field(default="moderate", description="conservative, moderate, or aggressive")
    monthly_inflow: float = Field(default=5000.0, description="Monthly liquidity or cash inflow.")
    recent_transactions: List[Dict[str, Any]] = Field(
        default_factory=lambda: [
            {"id": "TX-101", "amount": 12500.0, "type": "WIRE_TRANSFER", "origin": "Offshore", "flagged": False},
            {"id": "TX-102", "amount": 3400.0, "type": "DIVIDEND", "origin": "Domestic", "flagged": False},
        ],
        description="Recent ledger records for fraud & AML evaluation."
    )
    is_test: bool = Field(default=False)


class TransactionAuditReport(BaseModel):
    """Output from transaction parsing and integrity verification."""
    total_audited: int
    net_liquidity: float
    high_value_transfers: List[str]
    clean_ledger: bool


class FraudSecurityReport(BaseModel):
    """Output from AML & fraud anomaly detector."""
    risk_score: float  # 0.0 - 100.0
    aml_flags: List[str]
    suspicious_patterns: List[str]
    clearance_status: str  # APPROVED, SUSPICIOUS, BLOCKED


class CreditSolvencyAssessment(BaseModel):
    """Creditworthiness, debt coverage, and leverage stress assessment."""
    debt_to_assets_ratio: float
    solvency_score: float  # 0 - 100
    leverage_posture: str  # CONSERVATIVE, BALANCED, HIGH_LEVERAGE
    margin_borrowing_approved: bool


class PortfolioOptimization(BaseModel):
    """Modern portfolio theory & Sharpe ratio optimization recommendations."""
    current_sharpe: float
    projected_sharpe: float
    target_allocation: Dict[str, float]
    rebalance_orders: List[str]


class MarketSentimentReport(BaseModel):
    """Macro sentiment and market volatility forecast."""
    macro_score: float  # -1.0 (Bearish) to +1.0 (Bullish)
    vix_regime: str     # LOW, MODERATE, ELEVATED, HIGH
    sector_outlooks: Dict[str, str]
    key_drivers: List[str]


class RiskStressReport(BaseModel):
    """Value-at-Risk (VaR) and stress test analysis."""
    var_95_daily_usd: float
    max_drawdown_scenario_pct: float
    liquidity_buffer_status: str
    stress_verdict: str


class TaxLossHarvestingReport(BaseModel):
    """Capital gains tax-loss harvesting and tax-alpha optimization."""
    harvestable_losses_usd: float
    projected_tax_alpha_bps: float
    recommended_replacements: Dict[str, str]
    tax_efficiency_rating: str


class LiquidityStressReport(BaseModel):
    """Simulated liquidity crunch, run-on-fund, and redemption buffer."""
    runway_days_under_freeze: int
    immediate_cash_reserve_usd: float
    collateral_haircut_resilience_pct: float
    liquidity_grade: str  # TIER_1_PRIME, ADEQUATE, VULNERABLE


class ComplianceAuditResult(BaseModel):
    """FINRA/SEC fiduciary, suitability, and KYC check output."""
    fiduciary_aligned: bool
    kyc_verified: bool
    regulatory_notes: List[str]
    approved_for_execution: bool


class WealthAdvisoryPlan(BaseModel):
    """Comprehensive executive financial advisory package."""
    client_name: str
    portfolio_value: float
    executive_summary: str
    strategic_actions: List[str]
    risk_summary: str
    compliance_signoff: str


class ExecutiveInvestmentMandate(BaseModel):
    """Final executed investment mandate with cryptographic authorization signature."""
    client_name: str
    authorized_aum_usd: float
    execution_verdict: str  # EXECUTED, REVISED, REJECTED
    custody_routing_token: str
    fiduciary_attestation: str
