"""Two-part statistical analysis and PDF report for an experiment run."""

from __future__ import annotations

import math
import random
from typing import Mapping, Sequence


def write_results_pdf(path, report: Mapping, overlay_path) -> None:
    """Write the architecture's compact, reproducible final report."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER,
                              fontSize=20, leading=24, textColor=colors.HexColor("#17324d")))
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8, leading=10))
    story = [Paragraph("SIRS Epidemic Waves: Experiment Results", styles["ReportTitle"]),
             Spacer(1, 5 * mm), Paragraph("Run configuration and provenance", styles["Heading1"])]
    config = report["effective_configuration"]
    manifest = report["manifest"]
    config_rows = [["Setting", "Value"]]
    for key, value in [
        ("Pivot model", f"{config['model_roles']['pivot']['model_id']} (tau={config['model_roles']['pivot']['tau']})"),
        ("Other model", f"{config['model_roles']['other']['model_id']} (tau={config['model_roles']['other']['tau']})"),
        ("lambda pivot / other", f"{config['parameters']['pivot']['lambda']} / {report['calibration']['lambda_other']}"),
        ("eta immunity loss / mu recovery", f"{config['parameters']['shared']['eta']} / {config['parameters']['shared']['mu']}"),
        ("T_wave multiplier", config["t_wave_multiplier"]),
        ("Initial infected fraction", config["initial_infected_fraction"]),
        ("Smoothing window", config["smoothing_window"]),
        ("Nodes / graphs per model", f"{config['nodes_per_graph']} / {config['graphs_per_model']}"),
        ("Simulation samples / interval", f"{config['simulation_time']} / 1 time unit"),
        ("Bootstrap resamples / seeds", f"{config['bootstrap_resamples']} / "
         f"all={manifest['effective_seeds']['bootstrap_all_runs']}, "
         f"nonzero-R={manifest['effective_seeds']['bootstrap_nonzero_R']}"),
        ("Master seed / code revision", f"{config['master_seed']} / {manifest['code_revision']}"),
        ("Extensive generation", config["extensive_generation"]),
    ]:
        config_rows.append([str(key), str(value)])
    story.append(_table(config_rows, widths=[58 * mm, 115 * mm]))
    story += [Spacer(1, 4 * mm), Paragraph("Graph generation", styles["Heading1"])]
    for role, summary in report["graph_summaries"].items():
        story.append(Paragraph(
            f"<b>{role}</b>: {summary['graph_count']} graphs, N={summary['graph_size']}, "
            f"{summary['edge_count']} edges, mean degree {summary['mean_degree']:.4f}; "
            f"disconnected samples: {summary['disconnected_count']}. "
            "The batch shares one sampled degree sequence and consecutive degree-preserving "
            "edge-switch chain states, so graph samples are dependent.", styles["BodyText"]
        ))
    story += [Spacer(1, 3 * mm), Paragraph("Fair-control calibration", styles["Heading1"])]
    story.append(Paragraph(
        f"The pivot mean curve's first peak was at t={report['calibration']['pivot_average_first_peak']['time']:.3g}, "
        f"height={report['calibration']['pivot_average_first_peak']['height']:.6g}. "
        f"Selected lambda_other={report['calibration']['lambda_other']:.6g} "
        f"({report['calibration']['selection_method']}).", styles["BodyText"]
    ))
    if report.get("calibration_overlay_path"):
        story.append(Spacer(1, 2 * mm))
        story.append(Image(str(overlay_path), width=160 * mm, height=88 * mm))
    trace = report["calibration"]["candidate_trace"]
    if trace:
        rows = [["Phase", "lambda", "Peak height", "Peak time", "Height diff.", "Time diff.", "MSE", "Match"]]
        rows += [[row["phase"], f"{row['lambda_other']:.4f}", f"{row['peak_height']:.5g}",
                  f"{row['peak_time']:.4g}", f"{row['height_difference']:.4g}",
                  f"{row['time_difference']:.4g}", f"{row['mean_squared_error']:.5g}",
                  str(row["matched"])] for row in trace]
        story.append(_table(rows, widths=[18 * mm, 19 * mm, 23 * mm, 20 * mm,
                                         23 * mm, 20 * mm, 24 * mm, 16 * mm], small=True))
    story += [Spacer(1, 3 * mm), Paragraph("Wave analysis and sample flow", styles["Heading1"])]
    flow = report["statistics"]["sample_flow"]
    story.append(_table([
        ["Role", "Attempted", "Completed", "Outlier exclusions", "Analyzed"],
        ["Pivot", flow["pivot_attempted"], flow["pivot_completed"], flow["pivot_outliers_excluded"], flow["pivot_analyzed"]],
        ["Other", flow["other_attempted"], flow["other_completed"], flow["other_outliers_excluded"], flow["other_analyzed"]],
    ], small=True))
    for role, counts in report["wave_summaries"].items():
        story.append(Paragraph(
            f"<b>{role}</b>: wave statuses {counts['status_counts']}; "
            f"early extinctions={counts['early_extinctions']}; analyzed trajectories={counts['count']}.",
            styles["BodyText"]
        ))
    story += [PageBreak(), Paragraph("Statistical analysis", styles["Heading1"])]
    stats = report["statistics"]
    part_a = stats["part_A_early_extinction"]
    story.append(Paragraph("Part A: early-extinction frequency", styles["Heading2"]))
    counts = part_a["table"]["counts"]
    story.append(_table([
        ["Role", "Early extinction", "Not early extinct", "Rate"],
        ["Pivot", counts[0][0], counts[0][1], _fmt(part_a["rates"]["pivot"])],
        ["Other", counts[1][0], counts[1][1], _fmt(part_a["rates"]["other"])],
    ], small=True))
    story.append(Paragraph(
        f"T_wave={part_a['T_wave']:.6g}; Fisher exact two-sided p="
        f"{part_a['fisher_exact']['p_value_two_sided']:.6g}; odds ratio="
        f"{_fmt(part_a['fisher_exact']['odds_ratio'])}; alpha=0.05; "
        f"decision={'reject' if part_a['fisher_exact']['reject_null'] else 'do not reject'} the null.",
        styles["BodyText"]
    ))
    part_b = stats["part_B_second_wave_ratio"]
    story.append(Paragraph(
        "Part B: second-wave ratio (R=0 when no significant second peak is found)",
        styles["Heading2"]
    ))
    for title, key, n_label in [
        ("B1: all analyzed simulations", "all_simulations", "n"),
        ("B2: simulations with R greater than zero", "nonzero_R", "n_nonzero_R"),
    ]:
        section = part_b[key]
        story.append(Paragraph(title, styles["Heading3"]))
        story.append(_table([
            ["Role", "n", "Mean R", "R=0 count"],
            ["Pivot", section[f"pivot_{n_label}"], _fmt(section["pivot_mean_R"]),
             section["pivot_zero_R_count"]],
            ["Other", section[f"other_{n_label}"], _fmt(section["other_mean_R"]),
             section["other_zero_R_count"]],
        ], small=True))
        interval = section["bootstrap"]["interval_95"]
        estimate = section["bootstrap"]["estimate"]
        if interval is None:
            interval_text = "Bootstrap comparison not estimable because a group has no nonzero R values."
        else:
            interval_text = (f"Difference in means (pivot minus other)={estimate:.6g}; "
                             f"95% bootstrap CI [{interval[0]:.6g}, {interval[1]:.6g}]; "
                             f"decision={'reject' if section['bootstrap']['reject_null'] else 'do not reject'} "
                             "the null based on whether the interval includes zero.")
        story.append(Paragraph(interval_text, styles["BodyText"]))
    exclusions = stats["exclusions"]
    story.append(Paragraph(
        f"Pivot outlier graph IDs: {', '.join(exclusions['pivot_graph_ids']) or 'none'}. "
        f"Selected other-model outlier graph IDs: {', '.join(exclusions['other_graph_ids']) or 'none'}.",
        styles["Small"]
    ))
    story += [Spacer(1, 4 * mm), Paragraph("Methods and scope", styles["Heading1"])]
    story.append(Paragraph(
        "The process uses the existing synchronous discrete-time SIRS simulator on a fixed "
        "simple undirected graph. Each infected-susceptible edge transmits independently "
        "with probability lambda per step; infected vertices recover after one step, and "
        "recovered vertices lose immunity independently with probability eta per step. "
        "Infection trajectories are sampled once per time step. A second wave is recorded when its smoothed "
        "prominence exceeds three population standard deviations of the smoothing residuals; "
        "R is the second peak's height above its preceding trough divided by the first peak's "
        "height above its preceding trough. Residuals pair the equal-length raw and smoothed "
        "vectors by sample index; the separately reported smoothed times retain the centered "
        "half-sample alignment for even windows. Early extinction means infection reaches zero before "
        f"T_wave={config['t_wave_multiplier']:.6g}(1/mu+1/eta). Part B bootstraps the mean-R "
        "difference both across all analyzed runs (with R=0 when no significant second peak is found) "
        "and across the subset with R>0. "
        "Calibration outliers are excluded as listed above. "
        "The graph-chain length is 5|E| proposals per sample; this is not evidence that the "
        "finite chain has mixed adequately. The mean-field ODE/eigenvalue validation in "
        "Experimental Protocol Section 7 is outside this project phase.", styles["BodyText"]
    ))
    story += [PageBreak(), Paragraph("Per-run wave landmarks", styles["Heading1"])]
    story.append(Paragraph(
        "Times and values below refer to the smoothed trajectory. Edge samples use the midpoint "
        "of the samples actually averaged; even windows are centered between their two central samples.",
        styles["Small"]
    ))
    landmark_rows = [["Role", "Graph", "Window", "Sigma", "M0 (t; value)", "P1 (t; value)",
                      "M1 (t; value)", "P2 (t; value)", "R / status"]]
    for role, records in report.get("wave_records", {}).items():
        for record in records:
            wave = record["wave"]
            landmarks = wave.get("landmarks", {})
            landmark_rows.append([
                role, record["graph_id"],
                f"{wave['smoothing_window']} ({wave['smoothing_window_source']})",
                f"{wave['residual_sigma']:.3g}",
                _landmark_text(landmarks.get("M0")), _landmark_text(landmarks.get("P1")),
                _landmark_text(landmarks.get("M1")), _landmark_text(landmarks.get("P2")),
                f"{wave['R']:.4g}; {wave['second_wave_status']}" +
                ("; excluded" if record.get("excluded") else ""),
            ])
    story.append(_table(landmark_rows,
                        widths=[12 * mm, 20 * mm, 27 * mm, 17 * mm, 34 * mm, 34 * mm,
                                34 * mm, 34 * mm, 48 * mm], small=True))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        f"Execution status: {report['manifest']['status']}. Failures: "
        f"{report['statistics']['failed_runs'] or 'none recorded'}. "
        f"Software versions: {report['manifest']['software_versions']}.", styles["Small"]
    ))
    doc = SimpleDocTemplate(str(path), pagesize=landscape(A4), rightMargin=14 * mm,
                            leftMargin=14 * mm, topMargin=12 * mm, bottomMargin=12 * mm)
    doc.build(story)


def _table(rows, widths=None, small=False):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import Table, TableStyle, Paragraph
    body = ParagraphStyle("TableBody", parent=getSampleStyleSheet()["BodyText"],
                          fontSize=7 if small else 8, leading=9 if small else 10)
    formatted = [[Paragraph(str(cell), body) for cell in row] for row in rows]
    table = Table(formatted, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#17324d")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#b8c3cc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return table


def _fmt(value):
    if value is None:
        return "not estimable"
    if isinstance(value, float) and math.isinf(value):
        return "infinity"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _landmark_text(value):
    if not value:
        return "absent"
    return f"{value['time']:.4g}; {value['value']:.4g}"


def fisher_exact_two_sided(table: Sequence[Sequence[int]]) -> dict:
    """Two-sided Fisher exact test using probability ordering."""
    a, b = map(int, table[0])
    c, d = map(int, table[1])
    if min(a, b, c, d) < 0:
        raise ValueError("Fisher table counts must be nonnegative")
    row1, row2, col1 = a + b, c + d, a + c
    total = row1 + row2
    low = max(0, col1 - row2)
    high = min(row1, col1)

    def probability(x: int) -> float:
        return math.comb(row1, x) * math.comb(row2, col1 - x) / math.comb(total, col1)

    observed = probability(a)
    pvalue = min(1.0, sum(probability(x) for x in range(low, high + 1)
                           if probability(x) <= observed + 1e-12))
    denominator = b * c
    odds_ratio = math.inf if denominator == 0 and a * d > 0 else (
        0.0 if denominator == 0 else (a * d) / denominator
    )
    return {"odds_ratio": odds_ratio, "p_value_two_sided": pvalue, "alpha": 0.05,
            "reject_null": pvalue < 0.05}


def _quantile(values: Sequence[float], probability: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot take a quantile of an empty sequence")
    position = probability * (len(ordered) - 1)
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    return ordered[lower] + (position - lower) * (ordered[upper] - ordered[lower])


def bootstrap_mean_difference(
    pivot_values: Sequence[float],
    other_values: Sequence[float],
    *,
    resamples: int,
    seed: int,
) -> dict:
    if not pivot_values or not other_values:
        return {"estimate": None, "interval_95": None, "resamples": resamples, "seed": seed}
    if resamples <= 0:
        raise ValueError("bootstrap_resamples must be positive")
    pivot = [float(x) for x in pivot_values]
    other = [float(x) for x in other_values]
    estimate = sum(pivot) / len(pivot) - sum(other) / len(other)
    rng = random.Random(seed)
    differences = []
    for _ in range(resamples):
        pmean = sum(pivot[rng.randrange(len(pivot))] for _ in pivot) / len(pivot)
        omean = sum(other[rng.randrange(len(other))] for _ in other) / len(other)
        differences.append(pmean - omean)
    interval = [_quantile(differences, 0.025), _quantile(differences, 0.975)]
    return {
        "estimate": estimate,
        "interval_95": interval,
        "resamples": resamples,
        "seed": seed,
        "reject_null": interval[0] > 0 or interval[1] < 0,
    }


def analyze_runs(
    pivot_runs: Sequence[Mapping],
    other_runs: Sequence[Mapping],
    *,
    pivot_exclusions: Sequence[str],
    other_exclusions: Sequence[str],
    recovery_rate: float,
    immunity_loss_rate: float,
    bootstrap_resamples: int,
    bootstrap_seed: int,
    t_wave_multiplier: float = 1.0,
) -> dict:
    p_excluded, o_excluded = set(pivot_exclusions), set(other_exclusions)
    pivot = [run for run in pivot_runs if run["graph_id"] not in p_excluded]
    other = [run for run in other_runs if run["graph_id"] not in o_excluded]
    p_early = [bool(run["early_extinction"]) for run in pivot]
    o_early = [bool(run["early_extinction"]) for run in other]
    table = [[sum(p_early), len(p_early) - sum(p_early)],
             [sum(o_early), len(o_early) - sum(o_early)]]
    fisher = fisher_exact_two_sided(table)

    p_all_R = [float(run["wave"]["R"]) for run in pivot]
    o_all_R = [float(run["wave"]["R"]) for run in other]
    p_nonzero_R = [value for value in p_all_R if value != 0.0]
    o_nonzero_R = [value for value in o_all_R if value != 0.0]
    bootstrap_all = bootstrap_mean_difference(
        p_all_R, o_all_R, resamples=bootstrap_resamples, seed=bootstrap_seed
    )
    bootstrap_nonzero = bootstrap_mean_difference(
        p_nonzero_R, o_nonzero_R, resamples=bootstrap_resamples, seed=bootstrap_seed
    )
    twave = t_wave_multiplier * (1.0 / recovery_rate + 1.0 / immunity_loss_rate)
    return {
        "part_A_early_extinction": {
            "T_wave": twave,
            "table": {
                "rows": ["pivot", "other"],
                "columns": ["early_extinction", "not_early_extinction"],
                "counts": table,
            },
            "rates": {
                "pivot": sum(p_early) / len(p_early) if p_early else None,
                "other": sum(o_early) / len(o_early) if o_early else None,
            },
            "fisher_exact": fisher,
        },
        "part_B_second_wave_ratio": {
            "R_zero_definition": "no significant second peak; encoded as R=0",
            "all_simulations": {
                "pivot_n": len(p_all_R), "other_n": len(o_all_R),
                "pivot_zero_R_count": sum(value == 0.0 for value in p_all_R),
                "other_zero_R_count": sum(value == 0.0 for value in o_all_R),
                "pivot_mean_R": sum(p_all_R) / len(p_all_R) if p_all_R else None,
                "other_mean_R": sum(o_all_R) / len(o_all_R) if o_all_R else None,
                "bootstrap": bootstrap_all,
            },
            "nonzero_R": {
                "pivot_n_nonzero_R": len(p_nonzero_R), "other_n_nonzero_R": len(o_nonzero_R),
                "pivot_zero_R_count": 0, "other_zero_R_count": 0,
                "pivot_mean_R": sum(p_nonzero_R) / len(p_nonzero_R) if p_nonzero_R else None,
                "other_mean_R": sum(o_nonzero_R) / len(o_nonzero_R) if o_nonzero_R else None,
                "bootstrap": bootstrap_nonzero,
            },
        },
        "sample_flow": {
            "pivot_attempted": len(pivot_runs), "pivot_completed": len(pivot_runs),
            "pivot_outliers_excluded": len(p_excluded), "pivot_analyzed": len(pivot),
            "other_attempted": len(other_runs), "other_completed": len(other_runs),
            "other_outliers_excluded": len(o_excluded), "other_analyzed": len(other),
        },
        "exclusions": {"pivot_graph_ids": sorted(p_excluded), "other_graph_ids": sorted(o_excluded)},
        "failed_runs": [],
    }

