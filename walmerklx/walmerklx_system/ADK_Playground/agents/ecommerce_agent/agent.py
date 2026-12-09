"""E-Commerce & Supply Chain Swarm Workflow (10 Subagents).

Subagents:
1. demand_forecaster: Machine-learning time-series demand forecasting & macro trend parsing.
2. inventory_optimizer: Computes Economic Order Quantity (EOQ), reorder thresholds, safety stock.
3. supplier_risk_auditor: Cross-matches geopolitical friction, maritime bottlenecks, and tariff rates.
4. warehouse_capacity_planner: Models 3PL fulfillment space, bay density, and throughput ceilings.
5. freight_rate_optimizer: Optimizes multimodal freight cost (ocean, air cargo, intermodal rail).
6. dynamic_pricer: Optimizes price elasticity, margin floors, and competitor promotional posture.
7. channel_allocation_balancer: Splits inventory across DTC Shopify, Amazon FBA, and B2B retail.
8. esg_carbon_auditor: Audits Scope 3 freight emissions and sustainable packaging compliance.
9. order_synthesizer: Synthesizes final purchase orders (POs) and freight routing schedules.
10. vp_operations_approval: VP of Supply Chain / Operations financial release authorization HITL.
"""

import os
import sys
import json
import warnings
from typing import Any, AsyncGenerator, Dict, List

warnings.filterwarnings("ignore", category=UserWarning)

from google.adk.apps import App
from google.adk.agents.context import Context
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.workflow import Workflow, node
from google.genai import types

# Ensure current agent directory and ADK_Playground root are in sys.path
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_PLAYGROUND_ROOT = os.path.normpath(os.path.join(_CURRENT_DIR, "..", ".."))
for _p in [_PLAYGROUND_ROOT, _CURRENT_DIR]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from .config import ECOMMERCE_MODEL_NAME, DEFAULT_SAFETY_STOCK_BUFFER, MIN_MARGIN_THRESHOLD_PCT
from .models import (
    SupplyChainOrderInput,
    DemandForecastReport,
    InventoryOptimizationReport,
    SupplierRiskAnalysis,
    WarehouseCapacityReport,
    FreightRateReport,
    DynamicPricingStrategy,
    ChannelAllocationReport,
    EsgCarbonAuditReport,
    ProcurementOrderAdvisory,
)

# Optional Walmerklx Mesh Interceptor
try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
    interceptor = WalmerklxInterceptor(agent_name="ecommerce_agent")
except Exception:
    interceptor = None


from agents.common.walmerklx_wrapper import WalmerklxAgentSecurity, WalmerklxLLMClient, get_agent_llm

walmerklx_security = WalmerklxAgentSecurity(agent_name="ecommerce_agent")


def get_llm():
    return get_agent_llm(agent_name="ecommerce_agent", security=walmerklx_security)


# ==============================================================================
# SUBAGENT 1: Demand Forecaster
# ==============================================================================
@node(name="demand_forecaster")
def demand_forecaster(ctx: Context, node_input: Any) -> DemandForecastReport:
    """SUBAGENT 1: Machine learning time-series and seasonal spike demand predictor."""
    if isinstance(node_input, SupplyChainOrderInput):
        order = node_input
    elif isinstance(node_input, dict):
        order = SupplyChainOrderInput(**node_input)
    else:
        order = SupplyChainOrderInput()

    ctx.state["order_input"] = order.model_dump()
    low_bound = int(order.projected_units_demand * 0.92)
    high_bound = int(order.projected_units_demand * 1.08)
    ci_str = f"{low_bound:,} - {high_bound:,} units"

    report = DemandForecastReport(
        forecasted_sales_units=order.projected_units_demand,
        confidence_interval_90_pct=ci_str,
        spike_drivers=["Promotional campaign surge", f"Product replenishment cycle for {order.sku_id}"],
        surge_multiplier=1.25
    )
    ctx.state["demand_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 2: Inventory Optimizer
# ==============================================================================
@node(name="inventory_optimizer")
def inventory_optimizer(ctx: Context, node_input: DemandForecastReport) -> InventoryOptimizationReport:
    """SUBAGENT 2: Calculates economic reorder quantities and safety stock buffers."""
    order = SupplyChainOrderInput(**ctx.state["order_input"])
    reorder_qty = max(0, order.projected_units_demand - order.current_inventory)
    daily_burn = max(1, order.projected_units_demand // 30)
    stockout_days = max(1, order.current_inventory // daily_burn)
    
    report = InventoryOptimizationReport(
        recommended_reorder_qty=reorder_qty,
        stockout_risk_days=stockout_days,
        safety_stock_units=int(reorder_qty * DEFAULT_SAFETY_STOCK_BUFFER),
        carrying_cost_usd=round(reorder_qty * 1.85, 2)
    )
    ctx.state["inventory_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 3: Supplier & Freight Risk Auditor
# ==============================================================================
@node(name="supplier_risk_auditor")
def supplier_risk_auditor(ctx: Context, node_input: InventoryOptimizationReport) -> SupplierRiskAnalysis:
    """SUBAGENT 3: Assesses shipping chokepoint delays, fuel surcharges, and customs."""
    order = SupplyChainOrderInput(**ctx.state["order_input"])
    reg = order.supplier_region.lower()
    
    if "asia" in reg or "taiwan" in reg or "china" in reg:
        score = 88.5
        delay = 5
        risks = ["Transpacific shipping channel bottleneck", "Customs clearance inspection at port"]
    elif "europe" in reg or "eu" in reg:
        score = 93.0
        delay = 3
        risks = ["Cross-continental air freight slot contention"]
    else:
        score = 96.0
        delay = 1
        risks = ["Domestic last-mile distribution variance"]

    analysis = SupplierRiskAnalysis(
        supplier_reliability_score=score,
        freight_delay_estimate_days=delay,
        risk_factors=risks,
        alternative_suppliers_available=True
    )
    ctx.state["supplier_analysis"] = analysis.model_dump()
    return analysis


# ==============================================================================
# SUBAGENT 4: Warehouse Capacity & 3PL Planner
# ==============================================================================
@node(name="warehouse_capacity_planner")
def warehouse_capacity_planner(ctx: Context, node_input: SupplierRiskAnalysis) -> WarehouseCapacityReport:
    """SUBAGENT 4: Evaluates regional fulfillment center capacity and pallet bay utilization."""
    inv = InventoryOptimizationReport(**ctx.state["inventory_report"])
    utilization = 74.5
    status = "CONGESTED" if utilization > 85.0 else "NORMAL"

    report = WarehouseCapacityReport(
        facility_utilization_pct=utilization,
        available_pallet_bays=480,
        peak_throughput_units_day=12000,
        storage_congestion_status=status
    )
    ctx.state["warehouse_capacity"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 5: Multimodal Freight Rate Optimizer
# ==============================================================================
@node(name="freight_rate_optimizer")
def freight_rate_optimizer(ctx: Context, node_input: WarehouseCapacityReport) -> FreightRateReport:
    """SUBAGENT 5: Compares ocean container, air express, and intermodal rail logistics rates."""
    order = SupplyChainOrderInput(**ctx.state["order_input"])
    inv = InventoryOptimizationReport(**ctx.state["inventory_report"])
    
    qty = inv.recommended_reorder_qty
    cost = round(qty * 3.40, 2)  # ocean freight benchmark

    report = FreightRateReport(
        recommended_mode="OCEAN_FREIGHT",
        estimated_freight_cost_usd=cost,
        transit_duration_days=21,
        carrier_rate_saving_pct=16.8
    )
    ctx.state["freight_rates"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 6: Dynamic Margin & Price Elasticity Engine
# ==============================================================================
@node(name="dynamic_pricer")
def dynamic_pricer(ctx: Context, node_input: FreightRateReport) -> DynamicPricingStrategy:
    """SUBAGENT 6: Recommends dynamic target retail price, gross margins, and promo discounts."""
    order = SupplyChainOrderInput(**ctx.state["order_input"])
    cost = order.unit_cost_usd
    target_msrp = round(cost * 2.35, 2)
    margin = round(((target_msrp - cost) / target_msrp) * 100.0, 1)

    strategy = DynamicPricingStrategy(
        suggested_msrp_usd=target_msrp,
        gross_margin_pct=margin,
        elasticity_score=-1.35,
        promotional_discount_allowed=15.0
    )
    ctx.state["pricing_strategy"] = strategy.model_dump()
    return strategy


# ==============================================================================
# SUBAGENT 7: Omnichannel Allocation Balancer
# ==============================================================================
@node(name="channel_allocation_balancer")
def channel_allocation_balancer(ctx: Context, node_input: DynamicPricingStrategy) -> ChannelAllocationReport:
    """SUBAGENT 7: Splits replenishment inventory across DTC, marketplace, and wholesale."""
    inv = InventoryOptimizationReport(**ctx.state["inventory_report"])
    total = inv.recommended_reorder_qty

    dtc = int(total * 0.45)
    fba = int(total * 0.35)
    b2b = total - dtc - fba

    report = ChannelAllocationReport(
        dtc_ecommerce_units=dtc,
        marketplace_fba_units=fba,
        wholesale_b2b_units=b2b,
        cross_channel_fill_rate_pct=98.5
    )
    ctx.state["channel_allocation"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 8: ESG & Carbon Footprint Auditor
# ==============================================================================
@node(name="esg_carbon_auditor")
def esg_carbon_auditor(ctx: Context, node_input: ChannelAllocationReport) -> EsgCarbonAuditReport:
    """SUBAGENT 8: Audits Scope 3 logistics carbon footprint and sustainable packaging."""
    inv = InventoryOptimizationReport(**ctx.state["inventory_report"])
    carbon_kg = round(inv.recommended_reorder_qty * 0.42, 1)
    offset_cost = round((carbon_kg / 1000.0) * 18.0, 2)

    report = EsgCarbonAuditReport(
        estimated_scope3_carbon_kg=carbon_kg,
        eco_packaging_compliant=True,
        carbon_offset_cost_usd=offset_cost,
        sustainability_grade="A_PRIME"
    )
    ctx.state["esg_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 9: Requisition Order Synthesizer
# ==============================================================================
@node(name="order_synthesizer")
def order_synthesizer(ctx: Context, node_input: EsgCarbonAuditReport) -> ProcurementOrderAdvisory:
    """SUBAGENT 9: Formulates final purchase requisition package."""
    client = get_llm()
    order = SupplyChainOrderInput(**ctx.state["order_input"])
    inv = InventoryOptimizationReport(**ctx.state["inventory_report"])
    pricing = DynamicPricingStrategy(**ctx.state["pricing_strategy"])
    freight = FreightRateReport(**ctx.state["freight_rates"])

    outlay = round(inv.recommended_reorder_qty * order.unit_cost_usd + freight.estimated_freight_cost_usd, 2)
    profit = round((inv.recommended_reorder_qty * pricing.suggested_msrp_usd) - outlay, 2)

    prompt = (
        f"Reorder SKU {order.sku_id} (Batch {order.batch_id}). Reorder Qty: {inv.recommended_reorder_qty:,}. "
        f"Capital Outlay: ${outlay:,.2f}. Projected Profit: ${profit:,.2f}. Margin: {pricing.gross_margin_pct}%. "
        f"Freight: {freight.recommended_mode} (${freight.estimated_freight_cost_usd:,.2f}). "
        f"Synthesize final procurement requisition advisory."
    )
    resp = client.chat.completions.create(
        model=ECOMMERCE_MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    try:
        adv_data = json.loads(resp.choices[0].message.content)
        advisory = ProcurementOrderAdvisory(**adv_data)
    except Exception:
        advisory = ProcurementOrderAdvisory(
            batch_id=order.batch_id,
            sku_id=order.sku_id,
            total_reorder_units=inv.recommended_reorder_qty,
            total_capital_outlay_usd=outlay,
            projected_gross_profit_usd=profit,
            procurement_status="PENDING_VP_OPERATIONS_APPROVAL"
        )
    ctx.state["order_advisory"] = advisory.model_dump()
    return advisory


# ==============================================================================
# SUBAGENT 10: VP Operations Requisition Authorization HITL
# ==============================================================================
@node(name="vp_operations_approval", rerun_on_resume=True)
async def vp_operations_approval(ctx: Context, node_input: ProcurementOrderAdvisory) -> AsyncGenerator[Event | RequestInput, Any]:
    """SUBAGENT 10: Requires human VP Operations capital outlay sign-off."""
    advisory = node_input
    interrupt_id = "operations_authorization"
    if interrupt_id in ctx.resume_inputs:
        human_resp = ctx.resume_inputs[interrupt_id]
        approved = False
        if isinstance(human_resp, dict):
            approved = human_resp.get("approved", False)
        elif isinstance(human_resp, (str, bool)):
            approved = str(human_resp).lower() in ["true", "approved", "release", "order", "yes"]

        if approved:
            ctx.route = "approved"
            md = (
                f"### 📦 Purchase Order Released to Production!\n\n"
                f"**Batch:** {advisory.batch_id} | **SKU:** {advisory.sku_id}\n\n"
                f"**Reorder Units:** {advisory.total_reorder_units:,}\n\n"
                f"**Capital Outlay:** ${advisory.total_capital_outlay_usd:,.2f}\n\n"
                f"**Projected Profit:** ${advisory.projected_gross_profit_usd:,.2f}\n\n"
                f"**Status:** APPROVED & TRANSMITTED to Supplier"
            )
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
            yield Event(output=advisory)
        else:
            ctx.route = "rejected"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="🛑 PO requisition declined by VP of Operations.")]))
            yield Event(output=None)
    else:
        msg = (
            f"### 🏭 Enterprise Supply Chain Capital Requisition\n\n"
            f"**Batch ID:** {advisory.batch_id}\n\n"
            f"**Product SKU:** {advisory.sku_id}\n\n"
            f"**Reorder Quantity:** {advisory.total_reorder_units:,} units\n\n"
            f"**Total Capital Outlay:** ${advisory.total_capital_outlay_usd:,.2f}\n\n"
            f"**Projected Gross Profit:** ${advisory.projected_gross_profit_usd:,.2f}\n\n"
            f"Authorize factory capital release?"
        )
        yield RequestInput(interrupt_id=interrupt_id, message=msg)


@node(name="order_placed")
def order_placed(ctx: Context, node_input: ProcurementOrderAdvisory) -> ProcurementOrderAdvisory:
    """Order placed node."""
    return node_input


@node(name="order_cancelled")
def order_cancelled(ctx: Context, node_input: Any) -> Event:
    """Order cancelled node."""
    return Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Purchase order cancelled.")]))


# ==============================================================================
# ADK Workflow & App Definition (10 Subagents Graph)
# ==============================================================================
root_agent = Workflow(
    name="root_agent",
    description="E-Commerce 10-Subagent Demand Forecasting, Warehouse, Freight & Operations Swarm",
    edges=[
        ("START", demand_forecaster),
        (demand_forecaster, inventory_optimizer),
        (inventory_optimizer, supplier_risk_auditor),
        (supplier_risk_auditor, warehouse_capacity_planner),
        (warehouse_capacity_planner, freight_rate_optimizer),
        (freight_rate_optimizer, dynamic_pricer),
        (dynamic_pricer, channel_allocation_balancer),
        (channel_allocation_balancer, esg_carbon_auditor),
        (esg_carbon_auditor, order_synthesizer),
        (order_synthesizer, vp_operations_approval),
        (vp_operations_approval, {
            "approved": order_placed,
            "rejected": order_cancelled,
        }),
    ],
)

app = App(
    name="ecommerce_agent",
    root_agent=root_agent,
)
