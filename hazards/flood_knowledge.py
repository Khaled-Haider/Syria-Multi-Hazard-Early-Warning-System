"""Flood reference content, taken from the workshop template Flood_indicators.xlsx.

Covers Pillar 1 (risk knowledge) and Pillar 2 (detection and monitoring) for
riverine and flash floods. The workbook has no content for sewage / drainage
floods, so that sub-hazard shows no panel.

This is reference text, not data: it is shown on the flood pages and does not
change alert calculation. The numeric thresholds that drive alerts stay in
catalog.py (SubHazard) and are placeholders until calibrated with the technical
agencies.
"""
from copy import deepcopy

# dashboard sub-hazard code -> workbook flood type
FLOOD_TYPES = {"fluvial-flood": "Riverine", "flash-flood": "Flash"}

TYPE_TITLES = {
    "fluvial-flood": ("Riverine flood", "فيضانات الأنهار"),
    "flash-flood": ("Flash flood", "الفيضانات المفاجئة"),
}

# Hazard and context. Only the causes are filled in the workbook; the other rows
# (where, when, influencing factors, past impacts, existing maps) are still to be
# completed with the technical agencies, so they are not shown.
CONTEXT = {
    "fluvial-flood": "River level or flow exceeds capacity; dam releases; upstream inflow.",
    "flash-flood": "Intense rainfall and rapid runoff in wadis and small catchments.",
}
CONTEXT_NOTE = ("Where and when floods occur, influencing factors, past impacts and existing maps will be added "
                "after the national workshop with the technical agencies.")


def _i(flood_type, horizon, indicator, tells, drives=False):
    return {"type": flood_type, "horizon": horizon, "indicator": indicator, "tells": tells, "drives_alert": drives}


INDICATORS_ALL = [
    _i("Riverine", "Immediate", "River water level, rate of rise, discharge",
       "Current river condition and how fast it is changing", True),
    _i("Riverine", "Immediate", "Dam release or upstream notification",
       "Sudden or planned change in downstream flow"),
    _i("Riverine", "Days ahead", "Forecast inflow, upstream rainfall, reservoir plan",
       "Likely change in river flow over the coming days"),
    _i("Riverine", "Seasonal", "Seasonal rainfall, snowpack or reservoir outlook",
       "Broader seasonal risk context (not a site-specific warning)"),
    _i("Flash", "Immediate", "Observed intense rainfall",
       "Rain already falling hard enough to generate runoff", True),
    _i("Flash", "Immediate", "Short-range rainfall forecast", "Rain expected in the next few hours"),
    _i("Flash", "Immediate", "Wadi runoff", "Water already flowing or rising in wadis"),
    _i("Flash", "Days ahead", "Forecast rainfall over catchments and wadis",
       "Potential for flash flooding over the coming days"),
    _i("Both", "All", "Status of monitoring stations", "Whether the observation network is working"),
]

# Forecast products (workbook Pillar 2, section B). Stored for later; not shown yet.
PRODUCTS = [
    {"product": "Susceptibility / hazard mapping",
     "provides": "Where land is more likely to flood, for different return periods (e.g. 10, 20, 50, 100 years)",
     "inputs": "Elevation, river network, historical floods, soil, land cover, rainfall intensity",
     "horizon": "Static or updated periodically",
     "supports": "Helps prioritise where monitoring and anticipatory action matter most"},
    {"product": "Short- to medium-range forecast",
     "provides": "Outlook of flood likelihood and severity for the coming period",
     "inputs": "Weather forecasts, river observations, soil moisture, reservoir status, catchment response",
     "horizon": "Up to about 16 days (or outlook for coming weeks and months)",
     "supports": "Provides the indicator values that can be compared with agreed thresholds to trigger action"},
]

# Exposure and vulnerability indicators (name, unit, why it matters). Shared by both flood types.
EXPOSURE = [
    ("Population in flood-prone areas (including displaced people)", "Number of people / households",
     "Who may need warning, evacuation or support"),
    ("Cultivated area in flood-prone zones", "Hectares or donums",
     "Scale of potential crop loss; targeting of agricultural support"),
    ("Number of farmers / herders in priority risk areas", "Number of people / households",
     "Targeting of anticipatory cash or in-kind support"),
    ("Farming system type in risk areas", "Irrigated / rainfed / mixed / other",
     "Different sensitivity and different protective actions"),
    ("Critical irrigation and drainage assets in risk zones", "Pumps, canals, drains (location / number)",
     "What to protect or prepare before the flood"),
    ("Livestock in flood-prone areas", "Approximate numbers or locations", "Movement of animals; feed and veterinary needs"),
    ("Critical services that may be disrupted",
     "Water supply, electricity, communications, transport/access, health facilities",
     "Continuity of services that affect warnings and response"),
    ("Groups with higher sensitivity or lower capacity to act",
     "e.g. older persons, persons with disabilities, female-headed households, remote communities",
     "Inclusion in warning and targeting of support"),
]

NOTES = {
    "thresholds": ("Alert levels on this dashboard use placeholder thresholds until they are calibrated and agreed with the "
                   "technical agencies in the national workshop."),
}


def for_subhazard(code):
    """Everything the page needs for one flood type, or None for any other sub-hazard."""
    if code not in FLOOD_TYPES:
        return None
    wanted = {FLOOD_TYPES[code], "Both"}
    title_en, title_ar = TYPE_TITLES[code]
    return {
        "code": code, "hazard_en": "Flood", "show_frequency": False, "title_en": title_en, "title_ar": title_ar,
        "context": [("What causes the flood", CONTEXT[code])], "context_note": CONTEXT_NOTE,
        "indicators": [deepcopy(i) for i in INDICATORS_ALL if i["type"] in wanted],
        "exposure": EXPOSURE, "notes": NOTES,
    }
