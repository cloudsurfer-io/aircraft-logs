"""Quick HTTP smoke test for local dev (run: python scripts/smoke_test.py)."""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_root))
sys.path.insert(0, str(_root / "scripts"))

from SRP import create_app
from SRP.models import flight, srp_user
from seed_dev import DEV_PASSWORD, seed

def _datatables_payload(search: str = "") -> dict:
    """Mimic DataTables serverSide POST body (avoids long query strings / 414)."""
    data = {
        "draw": "1",
        "start": "0",
        "length": "25",
        "search[value]": search,
        "search[regex]": "false",
        "order[0][column]": "0",
        "order[0][dir]": "asc",
    }
    # Enough columns to resemble the sector table URI that broke on PythonAnywhere.
    for i, name in enumerate(
        [
            "flight_id",
            "ac",
            "callsign",
            "p1",
            "p2",
            "crew",
            "airport_dep",
            "airport_des",
            "srp",
            "date",
            "task",
            "task_desc",
            "fuel_bfwd",
            "depfuel_uplift_exp",
            "depfuel_uplift_act",
            "depfuel_total",
            "oil_uplift_l",
            "oil_uplift_r",
            "oil_dep_l",
            "oil_dep_r",
            "tks_preflight",
            "deantiice_type",
            "deantiice_temp",
            "deantiice_time",
            "deantiice_mix",
            "holdovertime",
            "takeoff_mass",
            "preflight_signature",
            "preflight_callsign",
            "landfuel_main_l",
            "landfuel_main_r",
            "landfuel_aux_l",
            "landfuel_aux_r",
            "landfuel_other_l",
            "landfuel_other_r",
            "tks_postflight",
            "blockoff",
            "takeoff",
            "landing",
            "blockon",
            "landing_day",
            "landing_night",
            "postflight_signature",
            "postflight_callsign",
        ]
    ):
        data[f"columns[{i}][data]"] = name
        data[f"columns[{i}][name]"] = ""
        data[f"columns[{i}][searchable]"] = "true"
        data[f"columns[{i}][orderable]"] = "true"
        data[f"columns[{i}][search][value]"] = ""
        data[f"columns[{i}][search][regex]"] = "false"
    return data


def main() -> int:
    app = create_app()
    failures = []

    with app.app_context():
        seed()

        for row in flight.query.all():
            try:
                row.to_dict()
            except Exception as exc:
                failures.append(f"flight.to_dict() flight_id={row.flight_id}: {exc}")

        user = srp_user.query.filter_by(email="sara.bakker@fake.aero").first()
        if user is None:
            print("No sara.bakker@fake.aero user; run scripts/seed_dev.py first.")
            return 1

        open_preflights = flight.query.filter_by(postflight_signature=None).count()
        if open_preflights:
            failures.append(
                f"seed left {open_preflights} open preflight(s); "
                "postflight uses aircraft.srp and would update the wrong row"
            )

    with app.test_client() as client:
        routes_get = [
            "/login",
            "/records",
            "/preflight-ac",
            "/postflight",
            "/test",
        ]
        for path in routes_get:
            rv = client.get(path)
            if rv.status_code not in (200, 302):
                failures.append(f"GET {path} -> {rv.status_code}")

        rv = client.post(
            "/login",
            data={"email": "sara.bakker@fake.aero", "password": DEV_PASSWORD},
            follow_redirects=False,
        )
        if rv.status_code not in (302, 303):
            failures.append(f"POST /login -> {rv.status_code}")

        for path in ("/api/sector_records", "/api/aircraft_records"):
            rv = client.post(path, data=_datatables_payload())
            if rv.status_code != 200:
                failures.append(f"POST {path} -> {rv.status_code}")
                continue
            body = rv.get_json()
            if not body or "data" not in body:
                failures.append(f"POST {path} missing DataTables JSON shape")

        rv = client.post("/api/sector_records", data=_datatables_payload(search="EHAM"))
        if rv.status_code != 200:
            failures.append(f"sector_records search -> {rv.status_code}")

        rv = client.get("/preflight-ac")
        if rv.status_code != 200:
            failures.append(f"GET /preflight-ac (auth) -> {rv.status_code}")

    if failures:
        print("Smoke test FAILED:")
        for line in failures:
            print(f"  - {line}")
        return 1

    print("Smoke test OK (seed data, APIs, and main routes).")
    print("Manual UI check: flask run → login sara.bakker@fake.aero / dev123")
    print("Open preflight flow: submit a new preflight in the UI, then postflight.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())