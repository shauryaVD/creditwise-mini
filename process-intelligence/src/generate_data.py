"""Generate deterministic synthetic process data for CreditPath applications."""

from __future__ import annotations

import os
import random
from datetime import datetime, timedelta
from typing import Any

from shared import DATE_FORMAT, ROOT, ensure_directories, load_config, write_csv


APP_FIELDS = [
    "application_id",
    "customer_id",
    "application_created_at",
    "province",
    "acquisition_channel",
    "recommendation_source",
    "recommended_card",
    "selected_card",
    "spending_goal",
    "risk_band",
    "application_status",
    "final_decision",
    "missing_document_flag",
    "manual_review_flag",
    "rework_count",
    "customer_contact_count",
    "abandoned_flag",
    "sla_breach_flag",
    "defect_category",
    "current_state_or_improved",
    "total_cycle_time_hours",
    "total_wait_time_hours",
    "processing_time_hours",
    "first_pass_flag",
    "quality_audit_pass_flag",
]

EVENT_FIELDS = [
    "application_id",
    "event_id",
    "stage_name",
    "stage_sequence",
    "event_start_at",
    "event_end_at",
    "processing_minutes",
    "wait_minutes",
    "assigned_team",
    "routing_type",
    "defect_detected",
    "rework_required",
    "event_outcome",
]

PROVINCES = ["ON", "BC", "AB", "QC", "MB", "SK", "NS", "NB", "NL", "PE"]
CHANNELS = ["web", "mobile", "partner", "branch_assisted", "email_campaign"]
SOURCES = ["profile_rules", "spending_match", "cashback_optimizer", "eligibility_filter"]
CARDS = ["Cashback Plus", "Travel Rewards", "Student Starter", "Low Interest", "Balance Builder"]
GOALS = ["cashback", "travel", "build_credit", "lower_interest", "student_rewards"]
RISK_BANDS = ["low", "medium", "high"]
DEFECTS = [
    "None",
    "Missing documents",
    "Data entry inconsistency",
    "Eligibility exception",
    "Risk rule ambiguity",
    "Manual checklist gap",
    "Status notification delay",
]


def weighted_choice(rng: random.Random, weights: dict[str, float]) -> str:
    """Pick a key from a weight dictionary."""
    total = sum(weights.values())
    cursor = rng.random() * total
    upto = 0.0
    for key, weight in weights.items():
        upto += weight
        if upto >= cursor:
            return key
    return next(reversed(weights))


def bounded_gauss(rng: random.Random, mean: float, stddev: float, minimum: float) -> float:
    """Return a rounded Gaussian value clipped at a minimum."""
    return round(max(minimum, rng.gauss(mean, stddev)), 2)


def stage_specs(manual_review: bool, rework_count: int) -> list[tuple[str, str]]:
    """Return ordered stages and owning teams for one application journey."""
    stages = [
        ("Profile created or updated", "Customer Experience"),
        ("Spending data captured", "Data Intake"),
        ("Card recommendation produced", "Recommendation Engine"),
        ("Recommended card selected", "Customer Experience"),
        ("Application started", "Application Intake"),
        ("Completeness validation", "Application Intake"),
        ("Eligibility and risk rules evaluated", "Risk Operations"),
    ]
    if manual_review:
        stages.append(("Manual review", "Manual Review"))
    if rework_count:
        stages.append(("Missing information rework", "Customer Experience"))
    stages.extend(
        [
            ("Final decision prepared", "Risk Operations"),
            ("Status notification sent", "Customer Experience"),
        ]
    )
    return stages


def event_minutes(
    rng: random.Random,
    stage: str,
    scenario: str,
    manual_review: bool,
    missing_doc: bool,
    rework_count: int,
) -> tuple[float, float]:
    """Generate logically related processing and waiting time for one event."""
    improved = scenario == "improved"
    wait_multiplier = 0.58 if improved else 1.0
    processing_multiplier = 0.82 if improved else 1.0

    base_processing = {
        "Profile created or updated": 9,
        "Spending data captured": 16,
        "Card recommendation produced": 4,
        "Recommended card selected": 6,
        "Application started": 13,
        "Completeness validation": 18,
        "Eligibility and risk rules evaluated": 24,
        "Manual review": 72,
        "Missing information rework": 42,
        "Final decision prepared": 21,
        "Status notification sent": 5,
    }[stage]
    base_wait = {
        "Profile created or updated": 4,
        "Spending data captured": 14,
        "Card recommendation produced": 1,
        "Recommended card selected": 30,
        "Application started": 10,
        "Completeness validation": 95,
        "Eligibility and risk rules evaluated": 160,
        "Manual review": 1500,
        "Missing information rework": 1320,
        "Final decision prepared": 320,
        "Status notification sent": 70,
    }[stage]

    if manual_review and stage in {"Eligibility and risk rules evaluated", "Manual review"}:
        base_wait *= 1.28
    if missing_doc and stage in {"Completeness validation", "Missing information rework"}:
        base_wait *= 1.65
    if rework_count and stage == "Missing information rework":
        base_wait *= 1 + (0.22 * rework_count)
        base_processing *= 1 + (0.12 * rework_count)

    if improved and stage in {"Completeness validation", "Manual review", "Status notification sent"}:
        processing_multiplier *= 0.78
    if improved and stage in {"Eligibility and risk rules evaluated", "Manual review", "Final decision prepared"}:
        wait_multiplier *= 0.72

    processing = bounded_gauss(rng, base_processing * processing_multiplier, base_processing * 0.18, 1)
    wait = bounded_gauss(rng, base_wait * wait_multiplier, max(base_wait * 0.35, 1), 0)
    return processing, wait


def build_application(
    rng: random.Random,
    index: int,
    scenario: str,
    start_date: datetime,
    end_date: datetime,
    sla_hours: float,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Build one application row plus its process event rows."""
    improved = scenario == "improved"
    app_id = f"APP-{scenario[:3].upper()}-{index:06d}"
    created = start_date + timedelta(seconds=rng.randint(0, int((end_date - start_date).total_seconds())))
    channel = weighted_choice(
        rng,
        {"web": 0.42, "mobile": 0.29, "partner": 0.13, "branch_assisted": 0.1, "email_campaign": 0.06},
    )
    risk_band = weighted_choice(rng, {"low": 0.48, "medium": 0.37, "high": 0.15})
    recommended_card = rng.choice(CARDS)
    selected_card = recommended_card if rng.random() < (0.86 if improved else 0.8) else rng.choice(CARDS)

    channel_completeness = {
        "web": 0.84,
        "mobile": 0.8,
        "partner": 0.72,
        "branch_assisted": 0.9,
        "email_campaign": 0.68,
    }[channel]
    risk_penalty = {"low": 0.0, "medium": 0.04, "high": 0.09}[risk_band]
    completeness_probability = min(0.97, channel_completeness + (0.1 if improved else 0.0) - risk_penalty)
    missing_doc = rng.random() > completeness_probability

    manual_probability = {"low": 0.1, "medium": 0.27, "high": 0.58}[risk_band]
    if missing_doc:
        manual_probability += 0.12
    if improved:
        manual_probability *= 0.72
    manual_review = rng.random() < min(manual_probability, 0.82)

    defect_probability = 0.07 + (0.18 if missing_doc else 0) + (0.08 if manual_review else 0)
    if improved:
        defect_probability *= 0.55
    has_defect = rng.random() < defect_probability
    if not has_defect:
        defect = "None"
    elif missing_doc:
        defect = "Missing documents"
    else:
        defect = weighted_choice(
            rng,
            {
                "Data entry inconsistency": 0.26,
                "Eligibility exception": 0.18,
                "Risk rule ambiguity": 0.17,
                "Manual checklist gap": 0.23,
                "Status notification delay": 0.16,
            },
        )

    rework_lambda = (1.3 if missing_doc else 0.25) + (0.3 if has_defect else 0) + (0.2 if manual_review else 0)
    if improved:
        rework_lambda *= 0.56
    rework_count = min(4, sum(1 for _ in range(4) if rng.random() < rework_lambda / 4))
    if missing_doc and rework_count == 0:
        rework_count = 1

    events: list[dict[str, Any]] = []
    current_time = created
    total_wait = 0.0
    total_processing = 0.0
    for sequence, (stage, team) in enumerate(stage_specs(manual_review, rework_count), start=1):
        processing, wait = event_minutes(rng, stage, scenario, manual_review, missing_doc, rework_count)
        event_start = current_time + timedelta(minutes=wait)
        event_end = event_start + timedelta(minutes=processing)
        defect_detected = defect != "None" and stage in {
            "Completeness validation",
            "Manual review",
            "Missing information rework",
            "Status notification sent",
        }
        event_rework = rework_count > 0 and stage in {"Completeness validation", "Missing information rework"}
        outcome = "completed"
        if stage == "Manual review" and manual_review:
            outcome = "review_completed"
        if event_rework:
            outcome = "rework_requested" if stage == "Completeness validation" else "rework_resolved"
        routing = "automated"
        if stage == "Manual review":
            routing = "manual"
        elif improved and stage in {"Completeness validation", "Eligibility and risk rules evaluated"}:
            routing = "rules_based"

        events.append(
            {
                "application_id": app_id,
                "event_id": f"EVT-{app_id}-{sequence:02d}",
                "stage_name": stage,
                "stage_sequence": sequence,
                "event_start_at": event_start.strftime(DATE_FORMAT),
                "event_end_at": event_end.strftime(DATE_FORMAT),
                "processing_minutes": processing,
                "wait_minutes": wait,
                "assigned_team": team,
                "routing_type": routing,
                "defect_detected": int(defect_detected),
                "rework_required": int(event_rework),
                "event_outcome": outcome,
            }
        )
        total_wait += wait
        total_processing += processing
        current_time = event_end

    cycle_hours = round((current_time - created).total_seconds() / 3600, 2)
    abandonment_probability = 0.025 + (0.09 if cycle_hours > sla_hours else 0) + (0.04 * rework_count)
    if improved:
        abandonment_probability *= 0.55
    abandoned = rng.random() < min(abandonment_probability, 0.45)
    if abandoned:
        status = "abandoned"
        decision = "abandoned"
    else:
        approval_probability = {"low": 0.82, "medium": 0.62, "high": 0.34}[risk_band]
        if missing_doc:
            approval_probability -= 0.06
        if improved:
            approval_probability += 0.03
        decision = "approved" if rng.random() < approval_probability else "declined"
        status = "closed"
    if not abandoned and rng.random() < (0.035 if improved else 0.06):
        status = "pending"
        decision = "pending"

    first_pass = rework_count == 0 and not missing_doc and defect == "None"
    audit_pass_probability = 0.985 - (0.05 if defect != "None" else 0) - (0.025 * rework_count)
    if improved:
        audit_pass_probability += 0.025
    quality_pass = rng.random() < min(max(audit_pass_probability, 0.7), 0.995)
    customer_contacts = max(0, rework_count + (1 if missing_doc else 0) + (1 if abandoned else 0))

    app = {
        "application_id": app_id,
        "customer_id": f"CUST-{rng.randint(1, 38000):06d}",
        "application_created_at": created.strftime(DATE_FORMAT),
        "province": rng.choice(PROVINCES),
        "acquisition_channel": channel,
        "recommendation_source": rng.choice(SOURCES),
        "recommended_card": recommended_card,
        "selected_card": selected_card,
        "spending_goal": rng.choice(GOALS),
        "risk_band": risk_band,
        "application_status": status,
        "final_decision": decision,
        "missing_document_flag": int(missing_doc),
        "manual_review_flag": int(manual_review),
        "rework_count": rework_count,
        "customer_contact_count": customer_contacts,
        "abandoned_flag": int(abandoned),
        "sla_breach_flag": int(cycle_hours > sla_hours),
        "defect_category": defect,
        "current_state_or_improved": scenario,
        "total_cycle_time_hours": cycle_hours,
        "total_wait_time_hours": round(total_wait / 60, 2),
        "processing_time_hours": round(total_processing / 60, 2),
        "first_pass_flag": int(first_pass),
        "quality_audit_pass_flag": int(quality_pass),
    }
    return app, events


def generate_dataset(application_count: int, seed: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Generate application and event rows split evenly by scenario."""
    if application_count < 2:
        raise ValueError("application_count must be at least 2")
    rng = random.Random(seed)
    start_date = datetime(2025, 7, 1)
    end_date = datetime(2026, 6, 30, 23, 59, 59)
    config = load_config()
    sla_hours = float(config["targets"]["cycle_time_sla_hours"])
    current_count = application_count // 2
    improved_count = application_count - current_count
    applications: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    index = 1
    for scenario, count in [("current", current_count), ("improved", improved_count)]:
        for _ in range(count):
            app, app_events = build_application(rng, index, scenario, start_date, end_date, sla_hours)
            applications.append(app)
            events.extend(app_events)
            index += 1
    return applications, events


def main() -> None:
    """Generate raw synthetic application and event CSV files."""
    ensure_directories()
    config = load_config()
    app_count = int(os.environ.get("CREDITPATH_PI_APPLICATIONS", config["project"]["default_application_count"]))
    seed = int(config["project"]["random_seed"])
    applications, events = generate_dataset(app_count, seed)
    write_csv(ROOT / "data" / "raw" / "applications.csv", applications, APP_FIELDS)
    write_csv(ROOT / "data" / "raw" / "application_events.csv", events, EVENT_FIELDS)
    print(f"Generated {len(applications):,} synthetic applications and {len(events):,} events.")


if __name__ == "__main__":
    main()
