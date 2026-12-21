import datetime

from flask_login import UserMixin
from sqlalchemy.sql import func
from SRP import db


class srp_user(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, unique=True)
    username = db.Column(db.String)
    password = db.Column(db.String)


class aircraft(db.Model):
    aircraft_id = db.Column(db.Integer, primary_key=True)
    registration = db.Column(db.String)
    defect = db.Column(db.String)
    servicetime = db.Column(db.Interval)
    hours = db.Column(db.Interval)
    landing_day_total = db.Column(db.Integer)
    landing_night_total = db.Column(db.Integer)
    status = db.Column(db.String)
    fuel = db.Column(db.Integer)
    oil_l = db.Column(db.Integer)
    oil_r = db.Column(db.Integer)
    tks = db.Column(db.Integer)
    srp = db.Column(db.Integer)
    callsign = db.Column(db.String)
    location = db.Column(db.Integer)
    cycles = db.Column(db.Integer)

    def to_dict(self):
        return {
            "aircraft_id": self.aircraft_id,
            "registration": self.registration,
            "defect": self.defect,
            "servicetime": str('%02d' % int((self.servicetime.total_seconds() / 60) // 60) + ":" +
                               '%02d' % int((self.servicetime.total_seconds() / 60) % 60)),
            "hours": str('%02d' % int((self.hours.total_seconds() / 60) // 60) + ":" +
                         '%02d' % int((self.hours.total_seconds() / 60) % 60)),
            "landing_day_total": self.landing_day_total,
            "landing_night_total": self.landing_night_total,
            "status": self.status,
            "fuel": self.fuel,
            "oil_l": self.oil_l,
            "oil_r": self.oil_r,
            "tks": self.tks,
            "srp": str(self.srp),
            "callsign": self.callsign,
            "location": self.location,
            "cycles": self.cycles
        }


class airport(db.Model):
    icao = db.Column(db.String, primary_key=True)


class crew(db.Model):
    crew_id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.employee_id'))


class employee(db.Model):
    employee_id = db.Column(db.Integer, primary_key=True)
    name_first = db.Column(db.String)
    name_last = db.Column(db.String)
    email = db.Column(db.String)


def _fmt_hm(value, default="--:--"):
    if value is None:
        return default
    if isinstance(value, datetime.datetime):
        return value.strftime("%H:%M")
    if isinstance(value, datetime.time):
        return value.strftime("%H:%M")
    return str(value)


def _pilot_name_last(pilot_id):
    if not pilot_id:
        return "-"
    row = (
        employee.query.join(pilot, pilot.employee_id == employee.employee_id)
        .filter_by(pilot_id=pilot_id)
        .first()
    )
    return row.name_last if row else "-"


class flight(db.Model):
    flight_id = db.Column(db.Integer, primary_key=True)
    ac = db.Column(db.Integer, db.ForeignKey('aircraft.aircraft_id'))
    callsign = db.Column(db.String, )
    p1 = db.Column(db.Integer, db.ForeignKey('pilot.pilot_id'))
    p2 = db.Column(db.Integer, db.ForeignKey('pilot.pilot_id'))
    crew = db.Column(db.Integer)
    airport_dep = db.Column(db.String, db.ForeignKey('airport.icao'))
    airport_des = db.Column(db.String, db.ForeignKey('airport.icao'))
    srp = db.Column(db.Integer)
    date = db.Column(db.Date, default=func.now())
    task = db.Column(db.String)
    task_desc = db.Column(db.String)
    fuel_bfwd = db.Column(db.Integer)
    depfuel_uplift_exp = db.Column(db.Integer)
    depfuel_uplift_act = db.Column(db.Integer)
    depfuel_total = db.Column(db.Integer)
    oil_uplift_l = db.Column(db.Float)
    oil_uplift_r = db.Column(db.Float)
    oil_dep_l = db.Column(db.Float)
    oil_dep_r = db.Column(db.Float)
    tks_preflight = db.Column(db.Integer)
    deantiice_type = db.Column(db.String)
    deantiice_temp = db.Column(db.Integer)
    deantiice_time = db.Column(db.DateTime)
    deantiice_mix = db.Column(db.String)
    holdovertime = db.Column(db.Interval)
    takeoff_mass = db.Column(db.Integer)
    preflight_signature = db.Column(db.String)
    preflight_callsign = db.Column(db.String)
    landfuel_main_l = db.Column(db.Integer)
    landfuel_main_r = db.Column(db.Integer)
    landfuel_aux_l = db.Column(db.Integer)
    landfuel_aux_r = db.Column(db.Integer)
    landfuel_other_l = db.Column(db.Integer)
    landfuel_other_r = db.Column(db.Integer)
    tks_postflight = db.Column(db.Integer)
    blockoff = db.Column(db.DateTime)
    takeoff = db.Column(db.DateTime)
    landing = db.Column(db.DateTime)
    blockon = db.Column(db.DateTime)
    landing_day = db.Column(db.Integer)
    landing_night = db.Column(db.Integer)
    postflight_signature = db.Column(db.String)
    postflight_callsign = db.Column(db.String(5))

    def to_dict(self):
        if self.crew:
            crew_row = (
                employee.query.join(crew, employee.employee_id == crew.employee_id)
                .filter_by(crew_id=self.crew)
                .first()
            )
            crew_name = crew_row.name_last if crew_row else "-"
        else:
            crew_name = "-"

        if self.holdovertime:
            holdovertime = str('%02d' % int((self.holdovertime.total_seconds() / 60) // 60) + ":" +
                               '%02d' % int((self.holdovertime.total_seconds() / 60) % 60))
        else:
            holdovertime = "--:--"

        if self.postflight_signature:
            blockoff = _fmt_hm(self.blockoff)
            takeoff = _fmt_hm(self.takeoff)
            landing = _fmt_hm(self.landing)
            blockon = _fmt_hm(self.blockon)
        else:
            blockoff = "--:--"
            takeoff = "--:--"
            landing = "--:--"
            blockon = "--:--"

        ac_row = aircraft.query.filter_by(aircraft_id=self.ac).first()

        return {
            "flight_id": self.flight_id,
            "ac": ac_row.registration if ac_row else "-",
            "callsign": self.callsign,
            "p1": _pilot_name_last(self.p1),
            "p2": _pilot_name_last(self.p2),
            "crew": crew_name,
            "airport_dep": self.airport_dep,
            "airport_des": self.airport_des,
            "srp": self.srp,
            "date": self.date.strftime("%Y-%m-%d") if self.date else "",
            "task": self.task,
            "task_desc": self.task_desc,
            "fuel_bfwd": self.fuel_bfwd,
            "depfuel_uplift_exp": self.depfuel_uplift_exp,
            "depfuel_uplift_act": self.depfuel_uplift_act,
            "depfuel_total": self.depfuel_total,
            "oil_uplift_l": self.oil_uplift_l,
            "oil_uplift_r": self.oil_uplift_r,
            "oil_dep_l": self.oil_dep_l,
            "oil_dep_r": self.oil_dep_r,
            "tks_preflight": self.tks_preflight,
            "deantiice_type": self.deantiice_type,
            "deantiice_temp": self.deantiice_temp,
            "deantiice_time": _fmt_hm(self.deantiice_time, default="-"),
            "deantiice_mix": self.deantiice_mix,
            "holdovertime": holdovertime,
            "takeoff_mass": self.takeoff_mass,
            "preflight_signature": self.preflight_signature,
            "preflight_callsign": self.preflight_callsign,
            "landfuel_main_l": self.landfuel_main_l,
            "landfuel_main_r": self.landfuel_main_r,
            "landfuel_aux_l": self.landfuel_aux_l,
            "landfuel_aux_r": self.landfuel_aux_r,
            "landfuel_other_l": self.landfuel_other_l,
            "landfuel_other_r": self.landfuel_other_r,
            "tks_postflight": self.tks_postflight,
            "blockoff": blockoff,
            "takeoff": takeoff,
            "landing": landing,
            "blockon": blockon,
            "landing_day": self.landing_day,
            "landing_night": self.landing_night,
            "postflight_signature": self.postflight_signature,
            "postflight_callsign": self.postflight_callsign
        }


operation = db.Table('operation',
                     db.Column('flight', db.Integer, db.ForeignKey('flight.flight_id'), primary_key=True),
                     db.Column('crew', db.Integer, db.ForeignKey('crew.crew_id'), primary_key=True)
                     )


class passenger(db.Model):
    pax_id = db.Column(db.Integer, primary_key=True)
    name_first = db.Column(db.String)
    name_last = db.Column(db.String)


class pilot(db.Model):
    pilot_id = db.Column(db.Integer, primary_key=True)
    call_sign = db.Column(db.String)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.employee_id'))


transport = db.Table('transport',
                     db.Column('flight', db.Integer, db.ForeignKey('flight.flight_id'), primary_key=True),
                     db.Column('pax', db.Integer, db.ForeignKey('passenger.pax_id'), primary_key=True)
                     )


def _demo_names_from_user(user):
    """Derive first/last name for demo accounts from username or email local-part."""
    raw = (user.username or "").strip()
    if not raw:
        raw = user.email.split("@", 1)[0]
    if " " in raw:
        parts = raw.split(None, 1)
        return parts[0], parts[1]
    if "." in raw:
        parts = raw.split(".", 1)
        return parts[0].capitalize(), parts[1].capitalize()
    if "_" in raw:
        parts = raw.split("_", 1)
        return parts[0].capitalize(), parts[1].capitalize()
    return raw.capitalize(), raw.capitalize()


def _demo_callsign(name_first, name_last) -> str:
    """
    Build a short pilot callsign (max 5 chars for postflight_callsign).
    Pattern: initials + two-digit sequence, e.g. JD01.
    """
    letters = "".join(ch for ch in (name_first[:1] + name_last[:1]).upper() if ch.isalpha())
    if len(letters) < 2:
        letters = (letters + "X")[:2].ljust(2, "X")
    for n in range(1, 100):
        candidate = f"{letters}{n:02d}"[:5]
        if pilot.query.filter_by(call_sign=candidate).first() is None:
            return candidate
    return f"{letters}99"[:5]


def employee_for_user(user):
    """Ensure login accounts have a matching employee row (same email)."""
    emp = employee.query.filter_by(email=user.email).first()
    if emp is not None:
        return emp
    name_first, name_last = _demo_names_from_user(user)
    emp = employee(email=user.email, name_first=name_first, name_last=name_last)
    db.session.add(emp)
    db.session.commit()
    return emp


def pilot_for_employee(emp):
    """Ensure the employee can act as PIC/FO (demo: auto callsign from initials)."""
    existing = pilot.query.filter_by(employee_id=emp.employee_id).first()
    if existing is not None:
        return existing
    call_sign = _demo_callsign(emp.name_first or "X", emp.name_last or "X")
    row = pilot(call_sign=call_sign, employee_id=emp.employee_id)
    db.session.add(row)
    db.session.commit()
    return row


def provision_user_for_ops(user):
    """
    Demo onboarding: create employee + pilot so the user can run pre/postflight.
    Safe to call repeatedly (idempotent).
    """
    emp = employee_for_user(user)
    return emp, pilot_for_employee(emp)
