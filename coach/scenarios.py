import json

from .common import ROOT

SCENARIO_LIST = json.loads(
    (ROOT / "content/financial-scenario-materials.json").read_text("utf8")
)
SCENARIOS_BY_ID = {item["id"]: item for item in SCENARIO_LIST}
SCENARIO_MATERIALS: dict[str, dict] = {}
for item in SCENARIO_LIST:
    SCENARIO_MATERIALS.setdefault(item["courseId"], item)
