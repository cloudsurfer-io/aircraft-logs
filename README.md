# Aircraft Logs

A backend-focused web application designed to track, record, and manage operational aircraft flight records with high data precision and reliability.

---

## Overview

**Aircraft Logs** provides a structured digital workflow for recording flight sectors, airframe time, and operational details. Built with **Python** and **Flask**, the application replaces manual paper-based logging with a centralized system that ensures auditability, consistent data entry, and straightforward record lookup for flight operations.

---

## Key Features

- **Sector Recording**: Log essential flight parameters including departure/arrival locations, times, block times, and fuel usage.
- **Airframe & Engine Tracking**: Calculate cumulative hours and operational cycles automatically to assist in scheduled maintenance tracking.
- **Role-Based Access**: Manage flight crew entries with secure access controls and data validation rules.
- **Historical Audit Trail**: Fast, searchable history of past sector logs and airframe events for compliance and review.

---

## Technical Stack

- **Core Framework**: Python, Flask
- **Data & Persistence**: SQLite (Development) / PostgreSQL (Production)
- **Templating & Interface**: Jinja2, HTML5, CSS3
- **Authentication & Security**: Flask-Login / Werkzeug security tools
- **Deployment**: Gunicorn, Docker-ready configuration

---

## Architecture & Design Principles

1. **Domain Integrity**: Flight time calculations and time-zone conversions are managed strictly in the backend to prevent discrepancies.
2. **Defensive Data Entry**: Enforces form-level and model-level validation to block conflicting or overlapping sector entries.
3. **Clean Separation of Concerns**: Utilizes Flask Blueprints to isolate routing, core domain logic, and authentication components cleanly.

---

## Getting Started

### Prerequisites

- Python 3.10+
- `pip` package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone [https://github.com/martijnnieuwland/Aircraft-Logs.git](https://github.com/martijnnieuwland/Aircraft-Logs.git)
   cd Aircraft-Logs
