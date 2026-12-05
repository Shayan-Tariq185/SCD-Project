"""Human/offline generator; no external calls. models.py is canonical."""
import json
from pathlib import Path

from pydantic.json_schema import models_json_schema

from contracts import accounts, models, verdict, workflows


def export() -> str:
    records = [value for module in (models, accounts, verdict, workflows) for value in vars(module).values()
               if isinstance(value, type) and issubclass(value, models.WireModel)
               and value not in (models.WireModel, models.Record)]
    _, schema = models_json_schema([(model, "validation") for model in sorted(set(records), key=lambda m: m.__name__)])
    schema.update({"$schema": "https://json-schema.org/draft/2020-12/schema",
                   "$id": "urn:scd:contracts:0.1.0-draft",
                   "title": "Shared contracts (generated from contracts/models.py)"})
    return json.dumps(schema, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    Path(__file__).with_name("schema.json").write_text(export(), encoding="utf-8")
