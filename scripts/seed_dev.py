"""Populate SRP/db.sqlite3 with dev dummy data. Safe to re-run (skips existing keys)."""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from werkzeug.security import generate_password_hash

from SRP import create_app, db
from SRP.models import (
    aircraft,
    airport,
    crew,
    employee,
    flight,
    operation,
    passenger,
    pilot,
    srp_user,
    transport,
)

DEV_PASSWORD = "dev123"


def seed():
    app = create_app()
    with app.app_context():
        for icao in ("EHAM", "EHRD", "EDDL", "LFPB"):
            if db.session.get(airport, icao) is None:
                db.session.add(airport(icao=icao))

        emp_pic = employee.query.filter_by(email="mn@fake.aero").first()
        if emp_pic is None:
            emp_pic = employee(
                name_first="Max",
                name_last="Nieuwenhuis",
                email="mn@fake.aero",
            )
            db.session.add(emp_pic)
            db.session.flush()
        elif emp_pic.name_last == "mn":
            emp_pic.name_first = "Max"
            emp_pic.name_last = "Nieuwenhuis"

        emp_fo = employee.query.filter_by(email="sara.bakker@fake.aero").first()
        if emp_fo is None:
            emp_fo = employee(
                name_first="Sara",
                name_last="Bakker",
                email="sara.bakker@fake.aero",
            )
            db.session.add(emp_fo)
            db.session.flush()

        emp_cc = employee.query.filter_by(email="eva.visser@fake.aero").first()
        if emp_cc is None:
            emp_cc = employee(
                name_first="Eva",
                name_last="Visser",
                email="eva.visser@fake.aero",
            )
            db.session.add(emp_cc)
            db.session.flush()

        pil_pic = pilot.query.filter_by(employee_id=emp_pic.employee_id).first()
        if pil_pic is None:
            pil_pic = pilot(call_sign="DEA01", employee_id=emp_pic.employee_id)
            db.session.add(pil_pic)
            db.session.flush()

        pil_fo = pilot.query.filter_by(employee_id=emp_fo.employee_id).first()
        if pil_fo is None:
            pil_fo = pilot(call_sign="DEA02", employee_id=emp_fo.employee_id)
            db.session.add(pil_fo)
            db.session.flush()

        cre_cc = crew.query.filter_by(employee_id=emp_cc.employee_id).first()
        if cre_cc is None:
            cre_cc = crew(employee_id=emp_cc.employee_id)
            db.session.add(cre_cc)
            db.session.flush()

        # Always rehash so Werkzeug 3 upgrades (scrypt/pbkdf2) stay login-compatible.
        pw = generate_password_hash(DEV_PASSWORD, method="pbkdf2:sha256")
        demo_user = srp_user.query.filter_by(email="sara.bakker@fake.aero").first()
        if demo_user is None:
            db.session.add(
                srp_user(
                    email="sara.bakker@fake.aero",
                    username="sara.bakker",
                    password=pw,
                )
            )
        else:
            demo_user.password = pw

        if aircraft.query.filter_by(registration="PH-DEA").first() is None:
            db.session.add(
                aircraft(
                    registration="PH-DEA",
                    defect="N",
                    servicetime=timedelta(hours=120),
                    hours=timedelta(hours=2450, minutes=30),
                    landing_day_total=1842,
                    landing_night_total=210,
                    status="Available",
                    fuel=3200,
                    oil_l=12,
                    oil_r=12,
                    tks=85,
                    srp=1001,
                    callsign="DEA01",
                    location=1,
                    cycles=420,
                )
            )
        if aircraft.query.filter_by(registration="PH-LOG").first() is None:
            db.session.add(
                aircraft(
                    registration="PH-LOG",
                    defect="N",
                    servicetime=timedelta(hours=80),
                    hours=timedelta(hours=980),
                    landing_day_total=620,
                    landing_night_total=45,
                    status="Available",
                    fuel=2800,
                    oil_l=10,
                    oil_r=10,
                    tks=70,
                    srp=1002,
                    callsign="DEA02",
                    location=2,
                    cycles=180,
                )
            )
        db.session.flush()

        ac1 = aircraft.query.filter_by(registration="PH-DEA").first()
        ac2 = aircraft.query.filter_by(registration="PH-LOG").first()

        if passenger.query.count() < 2:
            db.session.add_all(
                [
                    passenger(name_first="Client", name_last="One"),
                    passenger(name_first="Client", name_last="Two"),
                ]
            )
            db.session.flush()

        today = date.today()
        pic_last = emp_pic.name_last

        # Completed PH-DEA sector (not left open): postflight uses aircraft.srp, so an
        # orphan open preflight with an older srp would update the wrong flight row.
        t_phdea = datetime.combine(today, datetime.strptime("09:00", "%H:%M").time())
        flt_phdea = flight.query.filter_by(
            ac=ac1.aircraft_id, airport_dep="EHRD", airport_des="EHAM", srp=1001
        ).first()
        if flt_phdea is None:
            flt_phdea = flight(
                ac=ac1.aircraft_id,
                callsign="DEA01",
                p1=pil_pic.pilot_id,
                p2=pil_fo.pilot_id,
                crew=cre_cc.crew_id,
                airport_dep="EHRD",
                airport_des="EHAM",
                srp=1001,
                date=today,
                task="TR",
                task_desc="Positioning",
                fuel_bfwd=800,
                depfuel_uplift_exp=400,
                depfuel_uplift_act=395,
                depfuel_total=1195,
                oil_dep_l=12.0,
                oil_dep_r=12.0,
                tks_preflight=85,
                takeoff_mass=5200,
                preflight_signature=pic_last,
                preflight_callsign="DEA01",
                blockoff=t_phdea,
                takeoff=t_phdea + timedelta(minutes=10),
                landing=t_phdea + timedelta(minutes=40),
                blockon=t_phdea + timedelta(minutes=50),
                landing_day=1,
                landing_night=0,
                landfuel_main_l=500,
                landfuel_main_r=500,
                tks_postflight=80,
                postflight_signature=pic_last,
                postflight_callsign="DEA01",
            )
            db.session.add(flt_phdea)
            db.session.flush()

        # Close leftover open seed-style preflights (e.g. older runs left postflight NULL).
        for open_pf in flight.query.filter_by(
            ac=ac1.aircraft_id,
            preflight_signature=pic_last,
            postflight_signature=None,
        ).all():
            sector_day = open_pf.date or today
            t_close = datetime.combine(
                sector_day, datetime.strptime("09:00", "%H:%M").time()
            )
            open_pf.blockoff = open_pf.blockoff or t_close
            open_pf.takeoff = open_pf.takeoff or t_close + timedelta(minutes=10)
            open_pf.landing = open_pf.landing or t_close + timedelta(minutes=40)
            open_pf.blockon = open_pf.blockon or t_close + timedelta(minutes=50)
            open_pf.landing_day = open_pf.landing_day if open_pf.landing_day is not None else 1
            open_pf.landing_night = (
                open_pf.landing_night if open_pf.landing_night is not None else 0
            )
            open_pf.landfuel_main_l = open_pf.landfuel_main_l or 500
            open_pf.landfuel_main_r = open_pf.landfuel_main_r or 500
            open_pf.tks_postflight = (
                open_pf.tks_postflight
                if open_pf.tks_postflight is not None
                else (open_pf.tks_preflight or 80)
            )
            open_pf.postflight_signature = pic_last
            open_pf.postflight_callsign = open_pf.preflight_callsign or "DEA01"

        t0 = datetime.combine(today - timedelta(days=1), datetime.strptime("08:30", "%H:%M").time())
        flt_done = flight.query.filter_by(
            ac=ac2.aircraft_id, airport_dep="EHAM", airport_des="EDDL"
        ).first()
        if flt_done is None:
            flt_done = flight(
                ac=ac2.aircraft_id,
                callsign="DEA02",
                p1=pil_fo.pilot_id,
                p2=pil_pic.pilot_id,
                crew=cre_cc.crew_id,
                airport_dep="EHAM",
                airport_des="EDDL",
                srp=1002,
                date=today - timedelta(days=1),
                task="PAX",
                task_desc="Charter",
                fuel_bfwd=600,
                depfuel_total=2100,
                depfuel_uplift_act=1500,
                tks_preflight=70,
                deantiice_type="Type I",
                deantiice_temp=-3,
                deantiice_time=t0 - timedelta(minutes=25),
                deantiice_mix="50/50",
                holdovertime=timedelta(minutes=12),
                preflight_signature=emp_fo.name_last,
                preflight_callsign="DEA02",
                blockoff=t0,
                takeoff=t0 + timedelta(minutes=12),
                landing=t0 + timedelta(hours=1, minutes=5),
                blockon=t0 + timedelta(hours=1, minutes=22),
                landing_day=1,
                landing_night=0,
                landfuel_main_l=900,
                landfuel_main_r=900,
                tks_postflight=65,
                postflight_signature=emp_fo.name_last,
                postflight_callsign="DEA02",
            )
            db.session.add(flt_done)
            db.session.flush()
        elif flt_done.deantiice_time is None and flt_done.blockoff is not None:
            t0 = flt_done.blockoff
            flt_done.deantiice_type = "Type I"
            flt_done.deantiice_temp = -3
            flt_done.deantiice_time = t0 - timedelta(minutes=25)
            flt_done.deantiice_mix = "50/50"
            flt_done.holdovertime = timedelta(minutes=12)

        if flt_done is not None and flt_done.flight_id:
            existing_op = db.session.execute(
                operation.select().where(
                    operation.c.flight == flt_done.flight_id,
                    operation.c.crew == cre_cc.crew_id,
                )
            ).first()
            if existing_op is None:
                db.session.execute(
                    operation.insert().values(
                        flight=flt_done.flight_id, crew=cre_cc.crew_id
                    )
                )

            pax_list = passenger.query.limit(2).all()
            for p in pax_list:
                existing_tr = db.session.execute(
                    transport.select().where(
                        transport.c.flight == flt_done.flight_id,
                        transport.c.pax == p.pax_id,
                    )
                ).first()
                if existing_tr is None:
                    db.session.execute(
                        transport.insert().values(
                            flight=flt_done.flight_id, pax=p.pax_id
                        )
                    )

        db.session.commit()
        print(f"Seeded {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"Login: mn@fake.aero (your password) or sara.bakker@fake.aero / {DEV_PASSWORD}")


if __name__ == "__main__":
    seed()
