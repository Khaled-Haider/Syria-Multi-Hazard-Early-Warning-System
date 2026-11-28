from .csv_connector import CsvConnector

# Register new connectors here.
REGISTRY = {c.name: c for c in (CsvConnector,)}


def get_connector(name):
    try:
        return REGISTRY[name]()
    except KeyError:
        raise ValueError(f"Unknown connector '{name}'. Available: {', '.join(REGISTRY)}")
