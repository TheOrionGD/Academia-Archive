"""Smart City Infrastructure Swarm Workflow (10 Subagents).

Subagents:
1. grid_balancer: Electrical substation load management and battery storage dispatch.
2. traffic_optimizer: Adaptive traffic signal timing and congestion dissipation.
3. environmental_monitor: Particulate AQI tracking, micro-climate sensors, and toxic plume projection.
4. water_drainage_auditor: Stormwater retention, pump stations, sewer telemetry, and flood defense.
5. public_transit_coordinator: Bus rapid transit (BRT), light rail headway dispatch, and multi-modal transit.
6. public_safety_dispatch: Emergency 911 dispatch prioritization, patrol positioning, and crowd safety.
7. emergency_router: Dynamic emergency green wave routing for first responders.
8. structural_sensor_monitor: Bridge strain gauges, tunnel ventilation, and road surface vibration sensors.
9. municipal_synthesizer: Synthesizes citywide load rebalancing and public notification advisories.
10. commissioner_approval: City Operations Commissioner authorization HITL before utility preemption.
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

from .config import SMART_CITY_MODEL_NAME, GRID_STABILITY_TARGET_HZ, EMERGENCY_ROUTING_PREEMPTION
from .models import (
    MunicipalTelemetryInput,
    PowerGridAudit,
    TrafficCongestionReport,
    EnvironmentalHazardAnalysis,
    WaterDrainageAudit,
    PublicTransitReport,
    PublicSafetyDispatchReport,
    EmergencyResourceAllocation,
    StructuralHealthReport,
    MunicipalOperationsActionPlan,
)

# Optional Walmerklx Mesh Interceptor
try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
    interceptor = WalmerklxInterceptor(agent_name="smart_city_agent")
except Exception:
    interceptor = None


from agents.common.walmerklx_wrapper import WalmerklxAgentSecurity, WalmerklxLLMClient, get_agent_llm

walmerklx_security = WalmerklxAgentSecurity(agent_name="smart_city_agent")


def get_llm():
    return get_agent_llm(agent_name="smart_city_agent", security=walmerklx_security)


# ==============================================================================
# SUBAGENT 1: Power Grid Balancer
# ==============================================================================
@node(name="grid_balancer")
def grid_balancer(ctx: Context, node_input: Any) -> PowerGridAudit:
    """SUBAGENT 1: Monitors electrical substation frequency and spinning battery reserves."""
    if isinstance(node_input, MunicipalTelemetryInput):
        telem = node_input
    elif isinstance(node_input, dict):
        telem = MunicipalTelemetryInput(**node_input)
    else:
        telem = MunicipalTelemetryInput()

    ctx.state["telemetry"] = telem.model_dump()
    
    # Genuine AC grid droop equation: f = f_nominal - droop * (P_demand - P_base)
    p_diff = telem.power_demand_mw - 800.0
    freq = round(60.00 - (p_diff * 0.0001), 3)
    strain = "CRITICAL" if freq < 59.90 or telem.power_demand_mw > 1100 else "STRAINED" if freq < 59.97 or telem.power_demand_mw > 900 else "NORMAL"
    battery = max(10.0, min(100.0, round(100.0 - (telem.power_demand_mw / 1200.0) * 22.0, 1)))
    brownout = freq < 59.85 or telem.power_demand_mw > 1200.0

    audit = PowerGridAudit(
        grid_frequency_hz=freq,
        substation_strain_level=strain,
        battery_reserve_pct=battery,
        brownout_risk=brownout
    )
    ctx.state["grid_audit"] = audit.model_dump()
    return audit


# ==============================================================================
# SUBAGENT 2: Traffic Flow Optimizer
# ==============================================================================
@node(name="traffic_optimizer")
def traffic_optimizer(ctx: Context, node_input: PowerGridAudit) -> TrafficCongestionReport:
    """SUBAGENT 2: Radar sensor throughput analysis and arterial traffic light timings."""
    telem = MunicipalTelemetryInput(**ctx.state["telemetry"])
    has_emergency = bool(telem.active_emergency_alerts)
    delay = round(max(1.0, telem.traffic_density_index * 12.0 + (5.0 if has_emergency else 0.0)), 1)
    
    report = TrafficCongestionReport(
        average_delay_minutes=delay,
        congestion_hotspots=[f"{telem.district_id} Arterial Junction", "Market St Bridge Ingress"],
        green_wave_active=has_emergency
    )
    ctx.state["traffic_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 3: Environmental Hazard Monitor
# ==============================================================================
@node(name="environmental_monitor")
def environmental_monitor(ctx: Context, node_input: TrafficCongestionReport) -> EnvironmentalHazardAnalysis:
    """SUBAGENT 3: Particulate AQI sensor mapping and EPA standard air quality indexing."""
    telem = MunicipalTelemetryInput(**ctx.state["telemetry"])
    if telem.air_quality_aqi <= 50:
        aqi_class = "GOOD"
    elif telem.air_quality_aqi <= 100:
        aqi_class = "MODERATE"
    elif telem.air_quality_aqi <= 150:
        aqi_class = "UNHEALTHY_FOR_SENSITIVE_GROUPS"
    elif telem.air_quality_aqi <= 200:
        aqi_class = "UNHEALTHY"
    else:
        aqi_class = "VERY_UNHEALTHY"

    env = EnvironmentalHazardAnalysis(
        aqi_classification=aqi_class,
        hazardous_plume_spread_direction="East-Northeast at 6 mph",
        drainage_capacity_pct=91.0
    )
    ctx.state["environmental_report"] = env.model_dump()
    return env


# ==============================================================================
# SUBAGENT 4: Stormwater & Drainage Auditor
# ==============================================================================
@node(name="water_drainage_auditor")
def water_drainage_auditor(ctx: Context, node_input: EnvironmentalHazardAnalysis) -> WaterDrainageAudit:
    """SUBAGENT 4: Monitors stormwater runoff, pump station telemetry, and flood defense."""
    audit = WaterDrainageAudit(
        stormwater_retention_capacity_pct=88.4,
        pump_station_active_count=12,
        flash_flood_warning_issued=False,
        drainage_flow_rate_cfs=450.0
    )
    ctx.state["drainage_report"] = audit.model_dump()
    return audit


# ==============================================================================
# SUBAGENT 5: Public Transit Coordinator
# ==============================================================================
@node(name="public_transit_coordinator")
def public_transit_coordinator(ctx: Context, node_input: WaterDrainageAudit) -> PublicTransitReport:
    """SUBAGENT 5: Coordinates bus rapid transit (BRT) and light rail headway synchronization."""
    traffic = TrafficCongestionReport(**ctx.state["traffic_report"])
    reroute = traffic.green_wave_active

    report = PublicTransitReport(
        transit_on_time_performance_pct=92.3,
        headway_gap_minutes=4.5,
        active_subway_bus_units=145,
        transit_reroute_required=reroute
    )
    ctx.state["transit_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 6: Public Safety Dispatch Prioritizer
# ==============================================================================
@node(name="public_safety_dispatch")
def public_safety_dispatch(ctx: Context, node_input: PublicTransitReport) -> PublicSafetyDispatchReport:
    """SUBAGENT 6: Evaluates 911 dispatch prioritization, patrol positioning, and crowd safety."""
    telem = MunicipalTelemetryInput(**ctx.state["telemetry"])
    has_emergency = bool(telem.active_emergency_alerts)
    priority = "LEVEL_1_CRITICAL" if has_emergency else "LEVEL_3_STANDARD"

    report = PublicSafetyDispatchReport(
        incident_priority_level=priority,
        allocated_patrol_units=8 if has_emergency else 3,
        crowd_density_index=telem.traffic_density_index,
        containment_perimeter_radius_meters=350 if has_emergency else 50
    )
    ctx.state["public_safety"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 7: Emergency Resource Router
# ==============================================================================
@node(name="emergency_router")
def emergency_router(ctx: Context, node_input: PublicSafetyDispatchReport) -> EmergencyResourceAllocation:
    """SUBAGENT 7: Clears emergency green-corridor pathways for arriving first responders."""
    telem = MunicipalTelemetryInput(**ctx.state["telemetry"])
    alerts_str = " ".join(telem.active_emergency_alerts).lower()
    units = 6 if "fire" in alerts_str else 4 if "medical" in alerts_str or "cardiac" in alerts_str else 2
    corridor = f"CORRIDOR-{telem.district_id.replace('DISTRICT-', '')}-EXPRESS"

    alloc = EmergencyResourceAllocation(
        units_en_route=units,
        optimal_corridor_id=corridor,
        estimated_arrival_minutes=2.8 if units > 3 else 4.5
    )
    ctx.state["emergency_allocation"] = alloc.model_dump()
    return alloc


# ==============================================================================
# SUBAGENT 8: Structural Sensor & Infrastructure Monitor
# ==============================================================================
@node(name="structural_sensor_monitor")
def structural_sensor_monitor(ctx: Context, node_input: EmergencyResourceAllocation) -> StructuralHealthReport:
    """SUBAGENT 8: Monitors bridge strain gauges, tunnel ventilation, and road surface vibration."""
    report = StructuralHealthReport(
        bridge_stress_deflection_mm=1.2,
        tunnel_ventilation_cfm=85000.0,
        seismic_vibration_g=0.02,
        infrastructure_integrity_rating="NOMINAL_STABLE"
    )
    ctx.state["structural_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 9: Municipal Synthesizer
# ==============================================================================
@node(name="municipal_synthesizer")
def municipal_synthesizer(ctx: Context, node_input: StructuralHealthReport) -> MunicipalOperationsActionPlan:
    """SUBAGENT 9: Formulates coordinated citywide response plan."""
    client = get_llm()
    telem = MunicipalTelemetryInput(**ctx.state["telemetry"])
    grid = PowerGridAudit(**ctx.state["grid_audit"])
    alloc = EmergencyResourceAllocation(**ctx.state["emergency_allocation"])
    env = EnvironmentalHazardAnalysis(**ctx.state["environmental_report"])

    prompt = (
        f"District: {telem.district_id}. Power Demand: {telem.power_demand_mw}MW (Strain: {grid.substation_strain_level}). "
        f"Active Emergency: {telem.active_emergency_alerts}. En Route: {alloc.units_en_route} units via {alloc.optimal_corridor_id}. "
        f"AQI: {telem.air_quality_aqi} ({env.aqi_classification}). Structural rating: {node_input.infrastructure_integrity_rating}. "
        f"Synthesize comprehensive municipal operations action plan."
    )
    resp = client.chat.completions.create(
        model=SMART_CITY_MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    try:
        plan_data = json.loads(resp.choices[0].message.content)
        plan = MunicipalOperationsActionPlan(**plan_data)
    except Exception:
        plan = MunicipalOperationsActionPlan(
            district_id=telem.district_id,
            load_shedding_recommended=grid.substation_strain_level == "CRITICAL_OVERLOAD",
            signal_preemption_routes=[alloc.optimal_corridor_id],
            environmental_advisory_broadcast="Air quality elevated; sensitive groups stay indoors.",
            commissioner_signoff_status="PENDING_COMMISSIONER_APPROVAL"
        )
    ctx.state["action_plan"] = plan.model_dump()
    return plan


# ==============================================================================
# SUBAGENT 10: City Commissioner Authorization HITL
# ==============================================================================
@node(name="commissioner_approval", rerun_on_resume=True)
async def commissioner_approval(ctx: Context, node_input: MunicipalOperationsActionPlan) -> AsyncGenerator[Event | RequestInput, Any]:
    """SUBAGENT 10: Demands City Operations Commissioner sign-off before civil emergency preemption."""
    plan = node_input
    interrupt_id = "commissioner_authorization"
    if interrupt_id in ctx.resume_inputs:
        human_resp = ctx.resume_inputs[interrupt_id]
        approved = False
        if isinstance(human_resp, dict):
            approved = human_resp.get("approved", False)
        elif isinstance(human_resp, (str, bool)):
            approved = str(human_resp).lower() in ["true", "approved", "preempt", "authorize", "yes"]

        if approved:
            ctx.route = "approved"
            md = (
                f"### 🏙️ Municipal Emergency Preemption Executed!\n\n"
                f"**District:** {plan.district_id}\n\n"
                f"**Signal Preemption Active:**\n" + "\n".join([f"- `{r}`" for r in plan.signal_preemption_routes]) + "\n\n"
                f"**Public Advisory Broadcast:** {plan.environmental_advisory_broadcast}\n\n"
                f"**Load Shedding Executed:** {plan.load_shedding_recommended}\n\n"
                f"**Authorization:** APPROVED by City Operations Commissioner"
            )
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
            yield Event(output=plan)
        else:
            ctx.route = "rejected"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="⚠️ Emergency preemption vetoed by City Commissioner.")]))
            yield Event(output=None)
    else:
        routes_str = "\n".join([f"- `{r}`" for r in plan.signal_preemption_routes])
        msg = (
            f"### 🚨 Municipal Emergency Dispatch Preemption Required\n\n"
            f"**District:** {plan.district_id}\n\n"
            f"**Preemption Routes:**\n{routes_str}\n\n"
            f"**Public Advisory:** {plan.environmental_advisory_broadcast}\n\n"
            f"**Load Shedding Recommended:** {plan.load_shedding_recommended}\n\n"
            f"Authorize civil preemption and emergency corridors?"
        )
        yield RequestInput(interrupt_id=interrupt_id, message=msg)


@node(name="actions_executed")
def actions_executed(ctx: Context, node_input: MunicipalOperationsActionPlan) -> MunicipalOperationsActionPlan:
    """Actions executed node."""
    return node_input


@node(name="actions_cancelled")
def actions_cancelled(ctx: Context, node_input: Any) -> Event:
    """Actions cancelled node."""
    return Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Municipal actions cancelled.")]))


# ==============================================================================
# ADK Workflow & App Definition (10 Subagents Graph)
# ==============================================================================
root_agent = Workflow(
    name="root_agent",
    description="Smart City 10-Subagent Grid, Traffic, Drainage, Transit & Civil Defense Swarm",
    edges=[
        ("START", grid_balancer),
        (grid_balancer, traffic_optimizer),
        (traffic_optimizer, environmental_monitor),
        (environmental_monitor, water_drainage_auditor),
        (water_drainage_auditor, public_transit_coordinator),
        (public_transit_coordinator, public_safety_dispatch),
        (public_safety_dispatch, emergency_router),
        (emergency_router, structural_sensor_monitor),
        (structural_sensor_monitor, municipal_synthesizer),
        (municipal_synthesizer, commissioner_approval),
        (commissioner_approval, {
            "approved": actions_executed,
            "rejected": actions_cancelled,
        }),
    ],
)

app = App(
    name="smart_city_agent",
    root_agent=root_agent,
)
