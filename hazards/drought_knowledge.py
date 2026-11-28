"""Drought reference content, taken from the workshop template Drought_indicators.xlsx.

Four pillars of Early Warnings for All:
  1 Risk knowledge           -> CONTEXT, EXPOSURE
  2 Detection & monitoring   -> INDICATORS, PRODUCTS
  3 Dissemination            -> MESSAGES, INCLUSION
  4 Triggers & actions       -> LADDER, ALL_TYPES_ACTION, READINESS

This is reference text, not data: it is shown on the drought pages and does not
change alert calculation. The numeric thresholds that drive alerts stay in
catalog.py (SubHazard), and are still placeholders: the workbook says numbers
are agreed with the technical agencies in the national workshop.

LEVELS says at which dashboard alert levels a step is "active" (1 Normal,
2 Watch, 3 Warning, 4 Emergency). That mapping is a PROPOSAL, not taken from
the workbook. Change the `levels` values below once the workshop agrees it.
"""
from copy import deepcopy

DROUGHT_TYPES = ("meteorological-drought", "agricultural-drought", "hydrological-drought")

TYPE_TITLES = {
    "meteorological-drought": ("Meteorological drought", "الجفاف الأرصادي"),
    "agricultural-drought": ("Agricultural drought", "الجفاف الزراعي"),
    "hydrological-drought": ("Hydrological drought", "الجفاف الهيدرولوجي"),
}

LEVEL_LABELS = {1: "Normal", 2: "Watch", 3: "Warning", 4: "Emergency"}

CONTINUUM = ("Preparedness", "Anticipatory action", "Response")

INTRO = (
    "Meteorological drought is the primary driver and usually gives the earliest signal. Agricultural and "
    "hydrological drought follow with a lag of weeks to months and have their own indicators. Anticipatory action "
    "is time-bound, protective, and based on pre-agreed, risk-informed triggers (ASEAN Framework on Anticipatory "
    "Action, 2022). Shock response starts once impact is occurring or about to occur."
)

# ---- Pillar 1: risk knowledge (hazard and context) --------------------------------------------
CONTEXT = {
    "meteorological-drought": {
        "causes": "Prolonged deficit in precipitation relative to normal (SPI, SPEI); high temperatures and evaporation.",
        "where": "Widespread; can affect large areas simultaneously across basins.",
        "when": "Can develop over weeks to months; often linked to delayed winter rains or failed spring rains.",
        "sources": "Rainfall stations, satellite rainfall estimates, temperature, evaporation, climate outlooks.",
        "impacts": "Triggers other drought types; heat stress; increased wildfire risk.",
    },
    "agricultural-drought": {
        "causes": "Soil moisture deficit affecting crop growth and pasture; delayed or failed rains during critical growth stages.",
        "where": "Rainfed agricultural zones, pastoral areas, and marginal lands.",
        "when": "Critical during crop establishment, flowering and grain-filling stages; pasture dry season.",
        "sources": "Soil moisture products, crop calendars, NDVI/VHI, agricultural monitoring systems.",
        "impacts": "Crop failure, reduced yields, livestock losses, food insecurity, distress migration.",
    },
    "hydrological-drought": {
        "causes": "Reduced river flow, reservoir levels and groundwater recharge due to prolonged dry conditions and upstream use.",
        "where": "Downstream reaches, irrigated schemes dependent on rivers/reservoirs, areas reliant on shallow groundwater.",
        "when": "Follows meteorological drought with a lag of weeks to months; critical during peak irrigation demand.",
        "sources": "River gauges, reservoir levels, groundwater monitoring, water allocation data, upstream notifications.",
        "impacts": "Water shortages for irrigation and domestic use; reduced hydropower; conflict over scarce water.",
    },
}
CONTEXT_LABELS = (("causes", "What causes it"), ("where", "Where it happens most often"),
                  ("when", "When it usually happens"), ("sources", "Key influencing factors and information sources"),
                  ("impacts", "Known past impacts"))

# ---- Pillar 2: indicators (drives_alert marks the indicator the dashboard currently scores) ------
def _i(horizon, indicator, tells, freq, drives=False):
    return {"horizon": horizon, "indicator": indicator, "tells": tells, "frequency": freq, "drives_alert": drives}


INDICATORS = {
    "meteorological-drought": [
        _i("Immediate / short-term", "Rainfall anomaly, SPI (1–3 month), consecutive dry days",
           "Current precipitation deficit relative to normal", "Daily / dekadal", True),
        _i("Immediate / short-term", "Temperature anomaly, potential evapotranspiration",
           "Heat and evaporative demand intensifying dryness", "Daily"),
        _i("Seasonal / outlook", "Seasonal rainfall and temperature outlook (e.g. 1–3 months)",
           "Likelihood of below-normal rainfall or above-normal temperatures ahead", "Monthly / seasonal"),
        _i("Seasonal / outlook", "Climate indices and ENSO-related outlooks (where relevant)",
           "Broader climate context that may favour drought development", "Seasonal"),
    ],
    "agricultural-drought": [
        _i("Immediate / short-term", "Soil moisture anomaly / deficit",
           "Whether soil water available to crops and pasture is insufficient", "Dekadal / weekly"),
        _i("Immediate / short-term", "Vegetation indices (NDVI, VHI, VCI) and crop condition",
           "Current stress on crops and rangelands", "Dekadal", True),
        _i("Seasonal", "Crop calendar stage + rainfall / soil moisture relative to requirements",
           "Whether critical growth stages are at risk of water stress", "As per crop calendar"),
        _i("Seasonal", "Pasture condition and livestock water/feed availability indicators",
           "Risk to pastoral livelihoods and animal condition", "Monthly / seasonal"),
    ],
    "hydrological-drought": [
        _i("Immediate / short-term", "River water level / discharge anomaly",
           "Current streamflow relative to seasonal norms", "Daily / near real-time where available"),
        _i("Immediate / short-term", "Reservoir storage level / percentage of capacity",
           "Available surface water storage for irrigation and supply", "Daily / weekly", True),
        _i("Immediate / short-term", "Groundwater level or well yield (where monitored)",
           "Status of shallow or critical aquifers used for domestic/irrigation use", "Monthly / seasonal"),
        _i("Seasonal / outlook", "Forecast inflow, reservoir operation plans, water allocation outlook",
           "Expected water availability over coming weeks/months", "Monthly / seasonal"),
    ],
}

PRODUCTS = {
    "meteorological-drought": [
        {"product": "Meteorological drought susceptibility / risk mapping",
         "provides": "Where meteorological drought (precipitation deficit, high evaporative demand) is more likely, by severity or return period.",
         "inputs": "Climate normals, rainfall station network, satellite rainfall estimates, temperature/PET, historical drought events.",
         "horizon": "Static or updated periodically (e.g. every 5–10 years or after major climate assessment).",
         "lead": "National Center for Meteorology and Climate (ClimWeb); GORS",
         "supports": "Prioritises geographic focus for monitoring, seasonal outlooks and early anticipatory action windows."},
        {"product": "Meteorological outlook (short to seasonal)",
         "provides": "Outlook of rainfall and temperature anomalies and drought indices (SPI/SPEI) for the coming period.",
         "inputs": "Weather forecasts, seasonal climate prediction systems, station and satellite data.",
         "horizon": "Days to ~3–6 months.",
         "lead": "National Center for Meteorology and Climate (ClimWeb)",
         "supports": "Provides the earliest pre-agreed, risk-informed triggers that open a time-bound window for anticipatory action before agricultural or hydrological impacts fully develop."},
    ],
    "agricultural-drought": [
        {"product": "Agricultural drought susceptibility / risk mapping",
         "provides": "Where agricultural systems (rainfed crops, irrigated schemes, pastures) are most sensitive to soil-moisture and vegetation stress, by season and crop/pasture type.",
         "inputs": "Soil maps, crop calendars, land cover, historical yield/pasture losses, NDVI/VHI climatology, rainfed vs irrigated extent.",
         "horizon": "Static or updated periodically (linked to agricultural census or major land-use change).",
         "lead": "Ministry of Agriculture; GORS",
         "supports": "Prioritises areas and farming systems where protective anticipatory actions (inputs, soil/water conservation, feed) should be pre-positioned."},
        {"product": "Agricultural monitoring & outlook",
         "provides": "Near real-time and seasonal soil moisture, vegetation condition, crop stress and pasture status relative to requirements.",
         "inputs": "Satellite products (NDVI, VHI, soil moisture), ground observations, crop models, calendars.",
         "horizon": "Near real-time to seasonal.",
         "lead": "Ministry of Agriculture; GORS",
         "supports": "Translates meteorological signals into agricultural impact likelihood and supports timing of time-bound anticipatory actions with protective intent for crops and livestock."},
    ],
    "hydrological-drought": [
        {"product": "Hydrological drought susceptibility / risk mapping",
         "provides": "Where surface-water and groundwater systems (rivers, reservoirs, shallow aquifers, irrigated schemes) are most exposed to low-flow and storage deficits.",
         "inputs": "River network, dam locations and capacities, groundwater maps, historical low-flow events, water-use patterns, upstream dependency.",
         "horizon": "Static or updated periodically (after major infrastructure or basin studies).",
         "lead": "General Authority for Water Resources (GCWR); GORS",
         "supports": "Prioritises basins, reservoirs and irrigation schemes for monitoring and for pre-agreed water-allocation and rationing triggers."},
        {"product": "Hydrological outlook",
         "provides": "Expected river flows, reservoir levels and water availability for irrigation and supply over the coming period.",
         "inputs": "Weather forecasts, hydrological models, current reservoir status, allocation plans, upstream notifications.",
         "horizon": "Days to months.",
         "lead": "General Authority for Water Resources (GCWR)",
         "supports": "Supports water-sector anticipatory actions (prioritisation, rationing plans, protection of critical assets) that are time-bound and protective."},
    ],
}

# ---- Pillar 4: indicator -> threshold -> action ladder ---------------------------------------------
def _s(step, levels, indicator, trigger, kind, action, ready):
    return {"step": step, "levels": levels, "indicator": indicator, "trigger": trigger,
            "kind": kind, "action": action, "ready": ready}


ANTICIPATORY, EARLY_OR_SHOCK, SHOCK = "Anticipatory action", "Anticipatory action or early shock response", "Shock response (urgent)"

LADDER = {
    "meteorological-drought": [
        _s("1. Outlook", (2,), "Seasonal rainfall / SPI outlook",
           "Outlook indicates below-normal rainfall or elevated drought probability with sufficient lead time",
           ANTICIPATORY,
           "Issue early outlook; activate soil moisture conservation advice; review water allocation plans; pre-position agricultural inputs where relevant.",
           "Contact lists; advisory messages; contingency plans; input stocks."),
        _s("2. Observed deficit", (3, 4), "Observed rainfall deficit / SPI (1–3 month)",
           "SPI or rainfall anomaly reaches agreed warning threshold",
           EARLY_OR_SHOCK,
           "Issue drought alert; intensify monitoring of soil moisture, crops and water sources; prepare agricultural and water contingency measures.",
           "Alert procedures; monitoring protocols; standby teams."),
    ],
    "agricultural-drought": [
        _s("1. Emerging stress", (2, 3), "Soil moisture anomaly / crop stress indicators",
           "Soil moisture or vegetation indices reach agreed stress threshold before irreversible crop/pasture loss",
           ANTICIPATORY,
           "Advise protective measures (mulching, reduced tillage, adjusted irrigation); pre-position seeds, tools, feed; prepare cash or in-kind support targeting.",
           "Targeting criteria; input stocks; delivery arrangements."),
        _s("2. Critical condition", (4,), "Crop / pasture condition reaches critical levels",
           "Observed severe crop failure risk or pasture depletion",
           SHOCK,
           "Activate livelihood support (cash, feed, veterinary); support alternative income or migration planning where needed; protect remaining productive assets.",
           "Beneficiary lists; delivery channels; protection safeguards."),
    ],
    "hydrological-drought": [
        _s("1. Declining availability", (2, 3), "River flow / reservoir level forecast or observed decline",
           "Flow or storage approaches agreed critical threshold with lead time",
           ANTICIPATORY,
           "Prioritise water allocation; prepare rationing plans; protect critical irrigation assets; alert downstream users.",
           "Water allocation protocols; contact lists; technical teams."),
        _s("2. Critical level", (4,), "Critical water levels reached or allocation cuts confirmed",
           "Reservoir or river level falls below operational/minimum threshold",
           SHOCK,
           "Implement water rationing; support emergency water supply; prioritise domestic and critical irrigation uses; coordinate with humanitarian partners.",
           "Rationing procedures; emergency water options; coordination protocols."),
    ],
}

ALL_TYPES_ACTION = {
    "levels": (2, 3, 4),
    "indicator": "High exposure + vulnerable groups in forecast impact area (from the exposure table)",
    "trigger": "Risk overlay shows priority groups or assets likely to be affected",
    "kind": ANTICIPATORY,
    "action": "Target early support (cash, in-kind, water, feed, service continuity) to priority groups; protect critical irrigation and service assets where feasible.",
    "ready": "Targeting criteria; delivery arrangements; protection safeguards.",
}

# ---- Pillar 3: warning messages (examples, adapt locally) --------------------------------------------
def _m(stage, levels, when, text):
    return {"stage": stage, "levels": levels, "when": when, "text": text}


MESSAGES = {
    "meteorological-drought": [
        _m("Early outlook", (2,), "Seasonal or medium-range outlook indicates elevated drought risk (threshold approaching).",
           "Drought outlook: below-normal rainfall expected in coming months. Prepare soil moisture conservation and water-saving measures."),
        _m("Confirmed deficit", (3, 4), "Observed rainfall deficit or SPI reaches agreed warning level.",
           "Drought alert: significant rainfall deficit recorded. Monitor crops and water sources closely. Follow local advice."),
    ],
    "agricultural-drought": [
        _m("Prepare", (2, 3), "Soil moisture or vegetation indicators show emerging stress (threshold approaching).",
           "Agricultural drought warning: soil moisture declining. Protect crops, consider early planting adjustments or feed reserves."),
        _m("Urgent / impact", (4,), "Crop or pasture condition reaches critical stress levels.",
           "Agricultural drought alert: crops and pastures under severe stress. Activate support measures and protect livestock."),
    ],
    "hydrological-drought": [
        _m("Prepare", (2, 3), "River flow, reservoir or groundwater indicators show declining availability (threshold approaching).",
           "Water scarcity outlook: river and reservoir levels falling. Prioritise essential uses and prepare contingency plans."),
        _m("Urgent", (4,), "Critical water levels reached or water allocation cuts confirmed.",
           "Water shortage alert: severe reduction in available water. Restrict non-essential use. Follow official water rationing instructions."),
    ],
}

INCLUSION = [
    ("Children, women and older persons", "Less access to phones, different needs, limited mobility or decision-making power",
     "Multiple channels; assistance for accessing support; clear simple language; gender-sensitive messaging"),
    ("Persons with disabilities", "Cannot receive or act on standard messages",
     "Audio, visual and easy-read formats; support persons; accessible information points"),
    ("Displaced people and recent returnees", "Changing location; weak networks; limited assets",
     "Site-level and community warnings; link with humanitarian partners; protection-sensitive data"),
    ("Remote or conflict-affected areas", "Weak signals, damaged infrastructure, access limits, mistrust",
     "Radio, community networks, alternative power; partner support; trusted local messengers"),
    ("Pastoralists and mobile herders", "High mobility; seasonal movement away from fixed information points",
     "Mobile phone alerts where possible; livestock market and water-point messaging; herder association networks"),
]

# ---- Pillar 1: exposure and vulnerability (targeting) ----------------------------------------------------
EXPOSURE = [
    ("Population in drought-prone areas (including displaced people)", "Number of people / households",
     "Ministry of Local Administration & Environment; Humanitarian partners / OCHA coordination",
     "Who may need early warning, livelihood support or water assistance"),
    ("Cultivated area (rainfed vs irrigated) in risk zones", "Hectares or donums by system type",
     "Ministry of Agriculture (Directorates of Agriculture at governorate level)",
     "Scale of potential crop loss; targeting of agricultural support and seeds/tools"),
    ("Number of farmers / herders in priority risk areas", "Number of farmers / herders",
     "Ministry of Agriculture; Farmers' / Herders' Unions",
     "Targeting of anticipatory cash, feed, or in-kind support"),
    ("Farming / livelihood system type in risk areas", "Rainfed / irrigated / pastoral / mixed / other",
     "Ministry of Agriculture", "Different sensitivity and different protective or coping actions"),
    ("Critical irrigation and water infrastructure in risk zones", "Pumps, canals, wells, reservoirs (location / status)",
     "General Authority for Water Resources (GCWR) – Ministry of Energy; Governorate Water Resources Directorates",
     "What to protect, maintain or prioritise before and during drought"),
    ("Livestock in drought-prone areas", "Approximate numbers or locations by species",
     "Ministry of Agriculture (Livestock)", "Movement of animals; feed, water and veterinary needs"),
    ("Critical services that may be disrupted", "Water supply, electricity, communications, health facilities, markets",
     "Relevant line ministries (Energy, Local Admin, Health) + Ministry of Emergency",
     "Continuity of services that affect warnings, health and response"),
    ("Groups with higher sensitivity or lower capacity to act",
     "e.g. older persons, persons with disabilities, female-headed households, remote communities, recent returnees",
     "Ministry of Social Affairs; Humanitarian protection partners; Local Administration",
     "Inclusion in warning and prioritisation of support"),
    ("Dependency on rainfed agriculture or seasonal water sources", "Share of population / livelihoods",
     "Ministry of Agriculture; Food Security / IPC analysis partners",
     "Identifies areas where meteorological and agricultural drought translate quickly into food and income shocks"),
]

READINESS = [
    ("Anticipatory cash or in-kind support (agriculture / livestock)",
     "At-risk farmers, herders or other priority groups in areas with elevated drought risk",
     "Targeting criteria; beneficiary lists; payment or supply arrangements; timing linked to meteorological/agricultural triggers"),
    ("Agricultural inputs and soil/water conservation support", "Rainfed and irrigated farmers in priority zones",
     "Seeds, tools, training materials; work orders for conservation measures; technical teams on standby"),
    ("Livestock feed, water and veterinary support", "Herders and mixed farmers in drought-affected areas",
     "Feed stocks or procurement arrangements; mobile veterinary capacity; water-point prioritisation"),
    ("Water rationing and emergency water supply", "Communities and irrigated schemes facing hydrological drought",
     "Rationing protocols; alternative supply options; coordination with utilities and local authorities"),
    ("Critical services continuity", "Communities relying on water, power, communications, health, markets",
     "Backup arrangements; alternative access; coordination with service providers"),
    ("Shock response / emergency livelihood support", "People in areas where impact thresholds have been reached",
     "Staff roster; transport; basic supplies; referral pathways"),
]

NOTES = {
    "thresholds": ("Numeric thresholds are not fixed by the workshop template. The focus is on agreeing the indicators, who sets "
                   "and approves the triggers, and how often they are reviewed. Test thresholds against past drought events. "
                   "The alert levels on this dashboard use placeholder thresholds until the technical agencies calibrate them."),
    "fragility": ("Plan how triggers and actions still work when stations, power, communications or access are disrupted. "
                  "Drought develops slowly, so use continuous monitoring and phased activation rather than a single yes/no trigger. "
                  "Protective intent stays the guiding principle under constrained conditions."),
    "contacts": ("Institutions are pre-filled from current public mandates (2025–2026). Focal points and contact details must be "
                 "confirmed in the national workshop; do not publish personal contact details without consent."),
}


def level_label(level):
    return LEVEL_LABELS.get(level, "Normal")


def _mark(rows, top):
    for r in rows:
        r["active"] = top in r["levels"]
        r["levels_label"] = " / ".join(LEVEL_LABELS[x] for x in r["levels"])
    return rows


def stage_text(top):
    if top <= 1:
        return "Conditions are Normal. Continue routine monitoring of the indicators below."
    if top == 2:
        return "Watch: prepare. Check contact lists, contingency plans and stocks, and issue outlook or advisory messages."
    if top == 3:
        return "Warning: act before impact. Anticipatory actions apply, and early response may be needed."
    return "Emergency: impact is occurring or imminent. Shock response applies."


def for_subhazard(code, top_level=1, counts=None, hotspots=()):
    """Everything the page needs for one drought type, or None for any other sub-hazard.

    top_level  highest active alert level for this sub-hazard (1-4)
    counts     {level: number of governorates} for the active alerts
    hotspots   names of governorates at the top level
    """
    if code not in DROUGHT_TYPES:
        return None
    top = top_level if top_level in LEVEL_LABELS else 1
    title_en, title_ar = TYPE_TITLES[code]
    all_types = _mark([deepcopy(ALL_TYPES_ACTION)], top)[0]
    return {
        "code": code, "hazard_en": "Drought", "show_frequency": True,
        "title_en": title_en, "title_ar": title_ar, "intro": INTRO, "continuum": CONTINUUM,
        "top": top, "top_label": level_label(top), "top_slug": LEVEL_LABELS[top].lower(),
        "stage_text": stage_text(top), "counts": counts or {}, "hotspots": list(hotspots),
        "context": [(label, CONTEXT[code][key]) for key, label in CONTEXT_LABELS],
        "indicators": deepcopy(INDICATORS[code]),
        "products": deepcopy(PRODUCTS[code]),
        "ladder": _mark(deepcopy(LADDER[code]), top),
        "all_types_action": all_types,
        "messages": _mark(deepcopy(MESSAGES[code]), top),
        "inclusion": INCLUSION, "exposure": [(name, unit, why) for name, unit, _who, why in EXPOSURE], "readiness": READINESS, "notes": NOTES,
    }
