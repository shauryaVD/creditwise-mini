"""Create static SVG dashboard previews for the Tableau design guide."""

from __future__ import annotations

from pathlib import Path

from shared import ROOT, read_csv


def rect(x: float, y: float, width: float, height: float, fill: str, stroke: str = "none") -> str:
    """Return an SVG rectangle."""
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="6" fill="{fill}" stroke="{stroke}" />'


def text(x: float, y: float, value: str, size: int = 14, weight: int = 500, fill: str = "#102033") -> str:
    """Return an SVG text node."""
    escaped = value.replace("&", "&amp;")
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" font-family="Inter, Arial">{escaped}</text>'


def write_svg(path: Path, title: str, body: list[str]) -> None:
    """Write a complete SVG file."""
    content = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="760" viewBox="0 0 1280 760">',
        rect(0, 0, 1280, 760, "#f6f8fb"),
        text(40, 56, title, 28, 800),
        text(40, 86, "Synthetic design preview for Tableau construction; not a Tableau workbook.", 14, 500, "#5f6f82"),
        *body,
        "</svg>",
    ]
    path.write_text("\n".join(content), encoding="utf-8")


def scorecard_preview() -> None:
    """Create the executive scorecard preview."""
    rows = read_csv(ROOT / "data" / "processed" / "kpi_summary.csv")
    y = 140
    body: list[str] = []
    for row in rows:
        x = 40 if row["current_state_or_improved"] == "current" else 660
        body.append(rect(x, 116, 580, 220, "#ffffff", "#dbe4ef"))
        body.append(text(x + 24, 154, row["current_state_or_improved"].title(), 20, 800))
        metrics = [
            ("Applications", row["application_count"]),
            ("Avg cycle hours", row["average_cycle_time_hours"]),
            ("First-pass yield", f"{row['first_pass_yield_pct']}%"),
            ("SLA compliance", f"{row['sla_compliance_pct']}%"),
        ]
        for idx, (label, value) in enumerate(metrics):
            col_x = x + 24 + (idx % 2) * 260
            row_y = y + (idx // 2) * 78
            body.append(text(col_x, row_y, label, 13, 700, "#5f6f82"))
            body.append(text(col_x, row_y + 32, str(value), 28, 800))
    body.append(rect(40, 390, 1200, 290, "#ffffff", "#dbe4ef"))
    body.append(text(64, 430, "Monthly performance trend placeholder", 18, 800))
    for i in range(12):
        bar_h = 60 + (i % 5) * 30
        body.append(rect(92 + i * 86, 640 - bar_h, 36, bar_h, "#2563eb"))
        body.append(rect(132 + i * 86, 620 - bar_h * 0.75, 36, bar_h * 0.75, "#10b981"))
    write_svg(ROOT / "tableau" / "dashboard-preview" / "executive-scorecard.svg", "Executive Process Scorecard", body)


def bottleneck_preview() -> None:
    """Create the journey and bottlenecks preview."""
    rows = read_csv(ROOT / "data" / "processed" / "bottleneck_analysis.csv")[:10]
    body = [rect(40, 118, 1200, 570, "#ffffff", "#dbe4ef"), text(64, 156, "Stage wait-time bottleneck ranking", 18, 800)]
    max_wait = max(float(row["average_wait_minutes"]) for row in rows) or 1
    for idx, row in enumerate(rows):
        y = 198 + idx * 42
        width = 820 * (float(row["average_wait_minutes"]) / max_wait)
        color = "#ef4444" if row["current_state_or_improved"] == "current" else "#10b981"
        body.append(text(64, y + 18, row["stage_name"][:38], 13, 600))
        body.append(rect(370, y, width, 24, color))
        body.append(text(1210, y + 18, f"{float(row['average_wait_minutes']) / 60:.1f}h", 13, 700, "#5f6f82"))
    write_svg(ROOT / "tableau" / "dashboard-preview" / "journey-bottlenecks.svg", "Application Journey and Bottlenecks", body)


def quality_preview() -> None:
    """Create the quality and control preview."""
    rows = read_csv(ROOT / "data" / "tableau" / "defect_pareto.csv")[:8]
    body = [rect(40, 118, 1200, 570, "#ffffff", "#dbe4ef"), text(64, 156, "Defect Pareto and control signals", 18, 800)]
    max_count = max(int(row["defect_count"]) for row in rows) or 1
    for idx, row in enumerate(rows):
        y = 200 + idx * 46
        width = 700 * (int(row["defect_count"]) / max_count)
        body.append(text(64, y + 18, row["defect_category"], 13, 600))
        body.append(rect(340, y, width, 26, "#f59e0b" if row["current_state_or_improved"] == "current" else "#10b981"))
        body.append(text(1080, y + 18, f"{row['defect_count']} defects", 13, 700, "#5f6f82"))
    write_svg(ROOT / "tableau" / "dashboard-preview" / "quality-control-centre.svg", "Quality and Control Centre", body)


def main() -> None:
    """Create all dashboard preview SVG files."""
    (ROOT / "tableau" / "dashboard-preview").mkdir(parents=True, exist_ok=True)
    scorecard_preview()
    bottleneck_preview()
    quality_preview()
    print("Created static Tableau dashboard preview SVGs.")


if __name__ == "__main__":
    main()
