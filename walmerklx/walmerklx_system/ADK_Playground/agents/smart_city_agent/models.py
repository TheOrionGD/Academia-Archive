"""Pydantic data models for the 10-subagent Smart City Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class MunicipalTelemetryInput(BaseModel):
    """Grid sensor, traffic radar, and utility IoT telemetry."""
    district_id: str = Field(default="DISTRICT-DOWNTOWN-04", description="Metropolitan zone identifier")
    power_demand_mw: float = Field(default=840.5, description="Instantaneous electrical load in Megawatts")
    traffic_density_index: float = Field(default=86.2, description="Traffic congestion index 0 to 100")
    air_quality_aqi: int = Field(default=142, description="Air Quality Index")
    active_emergency_alerts: List[str] = Field(
        default_factory=lambda: ["Structure Fire at 4th & Elm Ave - Multiple Responders Dispatched"],
        description="Active municipal dispatch notices"
    )


class PowerGridAudit(BaseModel):
    """Substation load balance, renewable battery storage, and frequency stability."""
    grid_frequency_hz: float
    substation_strain_level: str  # NORMAL, STRAINED, CRITICAL_OVERLOAD
    battery_reserve_pct: float
    brownout_risk: bool


class TrafficCongestionReport(BaseModel):
    """Computer vision traffic throughput and green corridor routing."""
    average_delay_minutes: float
    congestion_hotspots: List[str]
    green_wave_active: bool


class EnvironmentalHazardAnalysis(BaseModel):
    """Micro-climate sensors, particulate matter, and flood gauge monitoring."""
    aqi_classification: str
    hazardous_plume_spread_direction: str
    drainage_capacity_pct: float


class WaterDrainageAudit(BaseModel):
    """Stormwater runoff, pump stations, sewer telemetry, and flash flood risks."""
    stormwater_retention_capacity_pct: float
    pump_station_active_count: int
    flash_flood_warning_issued: bool
    drainage_flow_rate_cfs: float


class PublicTransitReport(BaseModel):
    """Bus rapid transit (BRT), light rail headway dispatch, and multi-modal synchronization."""
    transit_on_time_performance_pct: float
    headway_gap_minutes: float
    active_subway_bus_units: int
    transit_reroute_required: bool


class PublicSafetyDispatchReport(BaseModel):
    """Emergency 911 dispatch prioritization, patrol positioning, and crowd density."""
    incident_priority_level: str  # LEVEL_1_CRITICAL, LEVEL_2_URGENT, LEVEL_3_STANDARD
    allocated_patrol_units: int
    crowd_density_index: float
    containment_perimeter_radius_meters: int


class EmergencyResourceAllocation(BaseModel):
    """Dispatch logistics for EMS, Fire, and Police."""
    units_en_route: int
    optimal_corridor_id: str
    estimated_arrival_minutes: float


class StructuralHealthReport(BaseModel):
    """Bridge strain gauges, tunnel ventilation, and road surface vibration sensors."""
    bridge_stress_deflection_mm: float
    tunnel_ventilation_cfm: float
    seismic_vibration_g: float
    infrastructure_integrity_rating: str  # NOMINAL_STABLE, ELEVATED_FATIGUE, COMPROMISED


class MunicipalOperationsActionPlan(BaseModel):
    """Citywide coordinated action requiring City Operations Commissioner approval."""
    district_id: str
    load_shedding_recommended: bool
    signal_preemption_routes: List[str]
    environmental_advisory_broadcast: str
    commissioner_signoff_status: str
