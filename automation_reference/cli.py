"""Run a reference model against a JSON event stream from the repository root."""
import argparse
import json
from pathlib import Path
from .onboarding import Onboarding
from .procurement import Procurement
from .documents import Documents

MODELS = {
    "onboarding": (Onboarding, "employee-onboarding-automation"),
    "procurement": (Procurement, "procurement-purchase-request-automation"),
    "documents": (Documents, "document-review-compliance-automation"),
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo", choices=MODELS)
    parser.add_argument("--events", type=Path, help="Override sample events JSON")
    parser.add_argument("--config", type=Path, help="Override reference configuration JSON")
    args = parser.parse_args()
    model, folder = MODELS[args.demo]
    base = Path(__file__).resolve().parent.parent / "demos" / folder
    config = json.loads((args.config or base / "configuration" / "reference-config.json").read_text(encoding="utf-8"))
    events = json.loads((args.events or base / "sample-data" / "events.json").read_text(encoding="utf-8"))
    print(json.dumps(model(config).run(events), indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
