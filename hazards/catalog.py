"""Single source of truth for the 10 priority hazards, sub-hazards and governorates.

`demo` = (benign value, worst value) used ONLY to generate synthetic demo data.
Thresholds are illustrative placeholders: calibrate them with the technical agencies.
"""

# Thresholds order: watch, warning, emergency
HAZARDS = [
    {
        "code": "drought", "name_en": "Drought", "name_ar": "الجفاف",
        "description": "Prolonged rainfall deficit affecting the atmosphere, crops and water resources.",
        "subs": [
            {"code": "meteorological-drought", "name_en": "Meteorological drought", "name_ar": "الجفاف الأرصادي",
             "indicator": "SPI-3 (Standardized Precipitation Index)", "unit": "index", "direction": "low",
             "thresholds": (-1.0, -1.5, -2.0), "demo": (0.8, -2.6)},
            {"code": "agricultural-drought", "name_en": "Agricultural drought", "name_ar": "الجفاف الزراعي",
             "indicator": "NDVI anomaly", "unit": "%", "direction": "low",
             "thresholds": (-10, -20, -30), "demo": (5, -42)},
            {"code": "hydrological-drought", "name_en": "Hydrological drought", "name_ar": "الجفاف الهيدرولوجي",
             "indicator": "Reservoir / river storage", "unit": "% of capacity", "direction": "low",
             "thresholds": (40, 25, 15), "demo": (85, 8)},
        ],
    },
    {
        "code": "flood", "name_en": "Flood", "name_ar": "الفيضانات",
        "description": "Rapid or slow inundation from extreme rainfall, overflowing rivers or failed drainage.",
        "subs": [
            {"code": "flash-flood", "name_en": "Flash flood", "name_ar": "الفيضانات المفاجئة",
             "indicator": "Rainfall intensity", "unit": "mm/h", "direction": "high",
             "thresholds": (20, 40, 70), "demo": (0, 85)},
            {"code": "fluvial-flood", "name_en": "Fluvial flood (riverine)", "name_ar": "فيضانات الأنهار",
             "indicator": "River water level", "unit": "m", "direction": "high",
             "thresholds": (2.5, 3.5, 4.5), "demo": (0.6, 5.5)},
            {"code": "drainage-flood", "name_en": "Sewage / drainage flood", "name_ar": "فيضانات الصرف الصحي",
             "indicator": "Drainage network capacity used", "unit": "%", "direction": "high",
             "thresholds": (70, 85, 95), "demo": (30, 110)},
        ],
    },
    {
        "code": "extreme-temperature", "name_en": "Extreme Temperature Events", "name_ar": "الظواهر الحرارية المتطرفة",
        "description": "Dangerous heat or cold. Named after the WMO category 'extreme temperature'; "
                       "it can later also cover cold waves.",
        "subs": [
            {"code": "heatwave", "name_en": "Heatwave", "name_ar": "موجات الحر",
             "indicator": "Maximum air temperature", "unit": "°C", "direction": "high",
             "thresholds": (40, 44, 47), "demo": (30, 51)},
            {"code": "frost", "name_en": "Frost", "name_ar": "الصقيع",
             "indicator": "Minimum air temperature", "unit": "°C", "direction": "low",
             "thresholds": (0, -4, -8), "demo": (9, -12)},
        ],
    },
    {
        "code": "fire", "name_en": "Fire", "name_ar": "الحرائق",
        "description": "Wildland and agricultural fires.",
        "subs": [
            {"code": "forest-fire", "name_en": "Forest fire", "name_ar": "حرائق الغابات",
             "indicator": "Fire Weather Index (FWI)", "unit": "index", "direction": "high",
             "thresholds": (15, 25, 38), "demo": (2, 48)},
            {"code": "cropland-fire", "name_en": "Cropland (agricultural) fire", "name_ar": "حرائق المحاصيل الزراعية",
             "indicator": "Active fire detections", "unit": "count/day", "direction": "high",
             "thresholds": (3, 10, 25), "demo": (0, 32)},
        ],
    },
    {
        "code": "explosive-ordnance", "name_en": "Explosive Ordnance", "name_ar": "الذخائر المتفجرة",
        "description": "Explosive remnants of war and mines affecting civilians and land use.",
        "subs": [
            {"code": "landmines", "name_en": "Landmines", "name_ar": "الألغام الأرضية",
             "indicator": "Reported incidents", "unit": "per week", "direction": "high",
             "thresholds": (1, 3, 6), "demo": (0, 9)},
        ],
    },
    {
        "code": "displacement", "name_en": "Displacement and Return", "name_ar": "النزوح والعودة",
        "description": "Population movements caused by conflict or disasters: people displaced inside Syria (IDPs) "
                       "or across the border (refugees), and people returning to their place of origin from within "
                       "Syria or from abroad. Terms follow the IOM Displacement Tracking Matrix (DTM). For returns, "
                       "an alert means arrivals are large enough to strain services, shelter and absorption capacity.",
        "subs": [
            {"code": "internal-displacement", "name_en": "Internal displacement (new IDPs)", "name_ar": "النزوح الداخلي (نازحون جدد)",
             "indicator": "Newly displaced persons (IDPs)", "unit": "persons/week", "direction": "high",
             "thresholds": (500, 2000, 5000), "demo": (0, 7000)},
            {"code": "external-displacement", "name_en": "Cross-border displacement (refugee outflow)", "name_ar": "النزوح الخارجي (اللجوء عبر الحدود)",
             "indicator": "Persons leaving Syria (new refugees)", "unit": "persons/week", "direction": "high",
             "thresholds": (500, 2000, 5000), "demo": (0, 6000)},
            {"code": "idp-returns", "name_en": "IDP returns (within Syria)", "name_ar": "عودة النازحين داخلياً",
             "indicator": "IDP returnees arriving at place of origin", "unit": "persons/week", "direction": "high",
             "thresholds": (1000, 3000, 8000), "demo": (0, 10000)},
            {"code": "returns-from-abroad", "name_en": "Returns from abroad (refugee returnees)", "name_ar": "عودة اللاجئين من الخارج",
             "indicator": "Returnees arriving from abroad", "unit": "persons/week", "direction": "high",
             "thresholds": (1000, 3000, 8000), "demo": (0, 10000)},
        ],
    },
    {
        "code": "earthquake", "name_en": "Earthquake", "name_ar": "الزلازل",
        "description": "Seismic events along the Dead Sea Transform and the Syrian–Turkish border faults.",
        "subs": [
            {"code": "seismic-activity", "name_en": "Seismic activity", "name_ar": "النشاط الزلزالي",
             "indicator": "Maximum magnitude (last 24 h)", "unit": "Mw", "direction": "high",
             "thresholds": (3.5, 4.5, 5.5), "demo": (0.5, 6.4)},
        ],
    },
    {
        "code": "land-degradation", "name_en": "Land Degradation", "name_ar": "تدهور الأراضي",
        "description": "Long-term loss of land productivity, vegetation and forest cover, and of the grazing land "
                       "and soils that people depend on.",
        "subs": [
            {"code": "desertification", "name_en": "Desertification", "name_ar": "التصحر",
             "indicator": "Vegetation cover loss vs. baseline", "unit": "%", "direction": "high",
             "thresholds": (10, 20, 35), "demo": (0, 45)},
            {"code": "soil-salinization", "name_en": "Soil salinization", "name_ar": "ملوحة التربة",
             "indicator": "Soil electrical conductivity", "unit": "dS/m", "direction": "high",
             "thresholds": (2, 4, 8), "demo": (0.5, 11)},
            {"code": "land-productivity-decline", "name_en": "Land productivity decline", "name_ar": "تراجع إنتاجية الأراضي",
             "indicator": "Plant productivity decline vs. baseline (NDVI/NPP)", "unit": "%", "direction": "high",
             "thresholds": (5, 15, 30), "demo": (0, 40)},
            {"code": "rangeland-degradation", "name_en": "Rangeland degradation", "name_ar": "تدهور المراعي",
             "indicator": "Rangeland biomass (share of baseline)", "unit": "% of baseline", "direction": "low",
             "thresholds": (80, 60, 40), "demo": (100, 25)},
            {"code": "forest-cover-loss", "name_en": "Forest cover loss", "name_ar": "فقدان الغطاء الحرجي",
             "indicator": "Tree cover loss", "unit": "ha/week", "direction": "high",
             "thresholds": (20, 100, 500), "demo": (0, 700)},
        ],
    },
    {
        "code": "sand-dust-storm", "name_en": "Sand and Dust Storms", "name_ar": "العواصف الرملية والغبارية",
        "description": "Airborne dust reducing visibility and harming health.",
        "subs": [
            {"code": "dust-storm", "name_en": "Sand / dust storm", "name_ar": "عاصفة رملية / غبارية",
             "indicator": "PM10 concentration", "unit": "µg/m³", "direction": "high",
             "thresholds": (150, 300, 600), "demo": (30, 900)},
        ],
    },
    {
        "code": "road-traffic", "name_en": "Road Traffic Accident", "name_ar": "حوادث الطرق",
        "description": "Road crashes, plus weather-driven road transport disruption (snow, ice, fog).",
        "subs": [
            {"code": "traffic-accident", "name_en": "Road traffic accident", "name_ar": "حوادث السير",
             "indicator": "Reported serious accidents", "unit": "per day", "direction": "high",
             "thresholds": (5, 10, 20), "demo": (0, 26)},
            {"code": "road-snow", "name_en": "Snow (road disruption)", "name_ar": "الثلوج (تعطل النقل)",
             "indicator": "Snow depth on roads", "unit": "cm", "direction": "high",
             "thresholds": (2, 10, 25), "demo": (0, 40)},
            {"code": "road-ice", "name_en": "Ice (road disruption)", "name_ar": "الجليد (تعطل النقل)",
             "indicator": "Road surface temperature", "unit": "°C", "direction": "low",
             "thresholds": (2, 0, -4), "demo": (10, -9)},
            {"code": "road-fog", "name_en": "Fog (road disruption)", "name_ar": "الضباب (تعطل النقل)",
             "indicator": "Visibility", "unit": "m", "direction": "low",
             "thresholds": (1000, 400, 100), "demo": (9000, 40)},
        ],
    },
]

# Approximate centroids (lat, lon) for map markers.
GOVERNORATES = [
    ("damascus", "Damascus", "دمشق", 33.513, 36.292),
    ("rif-dimashq", "Rural Damascus", "ريف دمشق", 33.80, 36.60),
    ("aleppo", "Aleppo", "حلب", 36.202, 37.159),
    ("idlib", "Idlib", "إدلب", 35.930, 36.633),
    ("latakia", "Latakia", "اللاذقية", 35.520, 35.790),
    ("tartus", "Tartus", "طرطوس", 34.890, 35.887),
    ("hama", "Hama", "حماة", 35.135, 36.757),
    ("homs", "Homs", "حمص", 34.730, 36.720),
    ("raqqa", "Raqqa", "الرقة", 35.950, 39.010),
    ("deir-ez-zor", "Deir ez-Zor", "دير الزور", 35.336, 40.141),
    ("hasakah", "Al-Hasakah", "الحسكة", 36.500, 40.750),
    ("daraa", "Daraa", "درعا", 32.625, 36.105),
    ("as-suwayda", "As-Suwayda", "السويداء", 32.710, 36.570),
    ("quneitra", "Quneitra", "القنيطرة", 33.126, 35.824),
]

# OCHA COD-AB (UNCS) admin-1 p-codes -> governorate codes used above.
# Admin-2 / admin-3 features carry their governorate's p-code (adm1_pcode), which is how
# districts and sub-districts are linked to their governorate's alert level.
ADM1_PCODES = {
    "SY01": "damascus", "SY02": "aleppo", "SY03": "rif-dimashq", "SY04": "homs",
    "SY05": "hama", "SY06": "latakia", "SY07": "idlib", "SY08": "hasakah",
    "SY09": "deir-ez-zor", "SY10": "tartus", "SY11": "raqqa", "SY12": "daraa",
    "SY13": "as-suwayda", "SY14": "quneitra",
}

PCODE_BY_GOV = {code: pcode for pcode, code in ADM1_PCODES.items()}

# Sub-hazards that were removed from the catalogue. `seed_demo` deletes them (and their
# observations/alerts) from an existing database so they disappear from the dashboard.
RETIRED_SUBHAZARDS = ["soil-erosion"]


# --------------------------------------------------------------------------------------
# Demo-data profile: how risky each sub-hazard looks in each governorate in the *synthetic*
# data loaded by `seed_demo`. Anything not listed is "low" (Normal). Edit freely.
#   "low"  -> Normal         "mod-" / "mod" / "mod+" -> Watch (lower / middle / upper part)
#   "high" -> Warning        (the demo never produces Emergency)
# --------------------------------------------------------------------------------------
_ALL = [g[0] for g in GOVERNORATES]
_SOUTH = ["damascus", "rif-dimashq", "daraa", "as-suwayda", "quneitra"]
_FLOOD_PRONE = ["aleppo", "raqqa", "deir-ez-zor", "hasakah"]
_QUAKE = ["damascus", "rif-dimashq", "homs", "hama", "idlib", "aleppo"]
_RETURN_HUBS = ["aleppo", "idlib", "rif-dimashq", "damascus", "homs", "hama", "deir-ez-zor"]

DEMO_PROFILE = {
    # Drought: high in the south, less in Homs
    "meteorological-drought": {**{g: "high" for g in _SOUTH}, "homs": "mod"},
    "agricultural-drought": {**{g: "high" for g in _SOUTH}, "homs": "mod"},
    "hydrological-drought": {**{g: "mod+" for g in _SOUTH}, "homs": "mod-"},
    # Flood: relatively high in Aleppo, Raqqa, Deir ez-Zor, Hasakah
    "flash-flood": {g: "mod" for g in _FLOOD_PRONE},
    "fluvial-flood": {g: "mod" for g in _FLOOD_PRONE},
    "drainage-flood": {g: "mod-" for g in _FLOOD_PRONE},
    # Heatwave: relatively high everywhere
    "heatwave": {g: "mod" for g in _ALL},
    # Explosive ordnance: Idlib, northern Hama, southern Aleppo, the Badia (central Syria), Deir ez-Zor
    "landmines": {"idlib": "mod+", "deir-ez-zor": "mod+", "hama": "mod", "aleppo": "mod",
                  "homs": "mod", "raqqa": "mod-"},
    # Returns: relatively high everywhere, a little higher in the main destination governorates
    "idp-returns": {**{g: "mod-" for g in _ALL}, **{g: "mod" for g in _RETURN_HUBS}},
    "returns-from-abroad": {**{g: "mod-" for g in _ALL}, **{g: "mod" for g in _RETURN_HUBS}},
    # Earthquake: moderate in the west / centre
    "seismic-activity": {g: "mod" for g in _QUAKE},
    # Land degradation: Deir ez-Zor, especially salinization
    "soil-salinization": {"deir-ez-zor": "mod+"},
    "desertification": {"deir-ez-zor": "mod"},
    "land-productivity-decline": {"deir-ez-zor": "mod"},
    "rangeland-degradation": {"deir-ez-zor": "mod-"},
    # No snow (e.g. none in Aleppo), low road-traffic risk, and everything else: low (default)
}
