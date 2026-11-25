"""Command line:

  python -m flatpack_wheelchair schema                      # print the parameter schema (JSON)
  python -m flatpack_wheelchair validate params.json        # check a parameter set, print the report
  python -m flatpack_wheelchair generate params.json out/   # write DXFs, nest, BOM, model, report
  python -m flatpack_wheelchair generate - out/             # defaults

params.json holds user-facing ids from parameters.schema.json, e.g. {"seat_width": 400, "caster_kit": "offroad", "caster_size": 8}.
Add  --both-kits  to cut both caster kits,  --no-nest  to skip nesting.
"""
import json, sys
from . import params, api


def _load(path):
    if path in (None, "-"): return {}
    d = json.load(open(path))
    return d.get("params", d)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0
    cmd = argv[0]
    flags = [a for a in argv if a.startswith("--")]; args = [a for a in argv[1:] if not a.startswith("--")]
    if cmd == "schema":
        print(json.dumps(params.schema_json(), indent=1, ensure_ascii=False)); return 0
    if cmd == "validate":
        r = api.validate(_load(args[0] if args else None))
        print(json.dumps(r, indent=1, ensure_ascii=False, default=str)); return 0 if r["ok"] else 1
    if cmd == "generate":
        user = _load(args[0] if args else None); out = args[1] if len(args) > 1 else "out"
        kits = ("frame", "everyday", "offroad") if "--both-kits" in flags else None
        r = api.generate(user, out, kits=kits, nest="--no-nest" not in flags)
        print(json.dumps(dict(ok=r["ok"], status=r["status"], errors=r["errors"], warnings=r["warnings"], out=out), indent=1, ensure_ascii=False))
        return 0 if r["ok"] else 1
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
