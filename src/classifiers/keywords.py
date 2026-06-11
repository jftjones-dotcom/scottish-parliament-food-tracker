"""Food-related keyword taxonomy"""

FOOD_TAXONOMY = {
    "food_policy": {
        "keywords": [
            "food policy",
            "food strategy",
            "national food strategy",
            "food governance",
            "food regulation",
        ],
        "weight": 1.0,
    },
    "food_security": {
        "keywords": [
            "food security",
            "food supply",
            "food shortage",
            "food access",
            "food availability",
            "food crisis",
        ],
        "weight": 1.0,
    },
    "agriculture": {
        "keywords": [
            "agriculture",
            "farming",
            "farmer",
            "crops",
            "crop production",
            "livestock",
            "cattle",
            "sheep",
            "poultry",
            "arable",
            "horticulture",
            "organic farming",
            "sustainable agriculture",
            "agri-business",
        ],
        "weight": 0.9,
    },
    "nutrition_health": {
        "keywords": [
            "nutrition",
            "diet",
            "dietary",
            "obesity",
            "overweight",
            "malnutrition",
            "undernutrition",
            "healthy eating",
            "school meals",
            "free school meals",
            "child nutrition",
            "public health",
            "food-related health",
        ],
        "weight": 0.9,
    },
    "food_safety_standards": {
        "keywords": [
            "food safety",
            "food standards",
            "food hygiene",
            "food labelling",
            "pesticide",
            "GMO",
            "genetically modified",
            "additives",
            "food contamination",
            "food quality",
            "traceability",
        ],
        "weight": 0.95,
    },
    "food_systems": {
        "keywords": [
            "food system",
            "food chain",
            "supply chain",
            "food production",
            "food processing",
            "food distribution",
            "food retail",
            "food manufacturing",
        ],
        "weight": 0.8,
    },
    "trade_export": {
        "keywords": [
            "food export",
            "food import",
            "agricultural export",
            "food trade",
            "tariff",
            "trade deal",
            "Scottish produce",
            "Scottish food",
            "whisky",
            "seafood",
            "salmon",
        ],
        "weight": 0.8,
    },
    "food_waste_sustainability": {
        "keywords": [
            "food waste",
            "food surplus",
            "food loss",
            "sustainability",
            "sustainable food",
            "circular economy",
            "packaging",
            "environmental impact",
            "carbon footprint",
            "climate change",
        ],
        "weight": 0.85,
    },
    "rural_economy": {
        "keywords": [
            "rural economy",
            "rural development",
            "rural communities",
            "land management",
            "land use",
            "farmer support",
            "agricultural subsidy",
            "common agricultural policy",
            "CAP",
        ],
        "weight": 0.75,
    },
    "environment_water": {
        "keywords": [
            "water quality",
            "water management",
            "agricultural runoff",
            "soil health",
            "biodiversity",
            "ecosystem",
            "land degradation",
        ],
        "weight": 0.7,
    },
    "culinary_heritage": {
        "keywords": [
            "Scottish food",
            "food heritage",
            "culinary",
            "food culture",
            "local food",
            "food tourism",
            "food festival",
        ],
        "weight": 0.6,
    },
}


def get_all_keywords() -> list:
    """Get flattened list of all keywords"""
    keywords = []
    for category_data in FOOD_TAXONOMY.values():
        keywords.extend(category_data["keywords"])
    return keywords


def get_category_for_keyword(keyword: str) -> str:
    """Get category for a specific keyword"""
    keyword_lower = keyword.lower()
    for category, data in FOOD_TAXONOMY.items():
        if any(kw.lower() == keyword_lower for kw in data["keywords"]):
            return category
    return None


def get_keyword_weight(keyword: str) -> float:
    """Get weight for a specific keyword"""
    category = get_category_for_keyword(keyword)
    if category:
        return FOOD_TAXONOMY[category]["weight"]
    return 0.5
