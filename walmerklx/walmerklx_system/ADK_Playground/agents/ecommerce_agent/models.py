"""Pydantic data models for the 10-subagent E-Commerce & Supply Chain Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class SupplyChainOrderInput(BaseModel):
    """Product SKU or seasonal restocking order."""
    batch_id: str = Field(default="BATCH-Q4-771", description="Batch or reorder ID")
    sku_id: str = Field(default="SKU-NEO-CHIP-99", description="Product SKU identifier")
    projected_units_demand: int = Field(default=25000, description="Projected consumer demand units")
    current_inventory: int = Field(default=4200, description="Warehouse stock count")
    unit_cost_usd: float = Field(default=45.0, description="Manufacturing cost per unit")
    supplier_region: str = Field(default="East Asia / Taiwan Strait", description="Geographic manufacturing origin")


class DemandForecastReport(BaseModel):
    """Demand trajectory and seasonal spike prediction."""
    forecasted_sales_units: int
    confidence_interval_90_pct: str
    spike_drivers: List[str]
    surge_multiplier: float


class InventoryOptimizationReport(BaseModel):
    """Stock depletion, reorder point, and safety buffer calculation."""
    recommended_reorder_qty: int
    stockout_risk_days: int
    safety_stock_units: int
    carrying_cost_usd: float


class SupplierRiskAnalysis(BaseModel):
    """Geopolitical, customs, and freight disruption risk."""
    supplier_reliability_score: float  # 0 to 100
    freight_delay_estimate_days: int
    risk_factors: List[str]
    alternative_suppliers_available: bool


class WarehouseCapacityReport(BaseModel):
    """3PL warehouse space, pallet bay availability, and throughput."""
    facility_utilization_pct: float
    available_pallet_bays: int
    peak_throughput_units_day: int
    storage_congestion_status: str  # NORMAL, CONGESTED, CRITICAL_CAPACITY


class FreightRateReport(BaseModel):
    """Multimodal logistics rate comparison and routing optimization."""
    recommended_mode: str  # OCEAN_FREIGHT, AIR_CARGO, INTERMODAL_RAIL
    estimated_freight_cost_usd: float
    transit_duration_days: int
    carrier_rate_saving_pct: float


class DynamicPricingStrategy(BaseModel):
    """Margin optimization and competitive price elasticity."""
    suggested_msrp_usd: float
    gross_margin_pct: float
    elasticity_score: float
    promotional_discount_allowed: float


class ChannelAllocationReport(BaseModel):
    """Omnichannel fulfillment balancing across DTC, marketplace, and wholesale."""
    dtc_ecommerce_units: int
    marketplace_fba_units: int
    wholesale_b2b_units: int
    cross_channel_fill_rate_pct: float


class EsgCarbonAuditReport(BaseModel):
    """Scope 3 logistics emissions and sustainable packaging compliance."""
    estimated_scope3_carbon_kg: float
    eco_packaging_compliant: bool
    carbon_offset_cost_usd: float
    sustainability_grade: str  # A_PRIME, B_MODERATE, C_HIGH_EMISSIONS


class ProcurementOrderAdvisory(BaseModel):
    """Final enterprise PO requisition requiring VP Operations sign-off."""
    batch_id: str
    sku_id: str
    total_reorder_units: int
    total_capital_outlay_usd: float
    projected_gross_profit_usd: float
    procurement_status: str
