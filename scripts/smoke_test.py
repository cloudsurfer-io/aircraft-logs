"""Quick HTTP smoke test for local dev (run: python scripts/smoke_test.py)."""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_root))
sys.path.insert(0, str(_root / "scripts"))

from SRP import create_app
from SRP.models import flight, srp_user
from seed_dev import DEV_PASSWORD, seed

DT_PARAMS = "draw=1&start=0&length=25&search[value]=&search[regex]=false"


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

        for path in (f"/api/sector_records?{DT_PARAMS}", f"/api/aircraft_records?{DT_PARAMS}"):
            rv = client.get(path)
            if rv.status_code != 200:
                failures.append(f"GET {path} -> {rv.status_code}")
                continue
            body = rv.get_json()
            if not body or "data" not in body:
                failures.append(f"GET {path} missing DataTables JSON shape")

        rv = client.get(f"/api/sector_records?{DT_PARAMS}&search[value]=EHAM")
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