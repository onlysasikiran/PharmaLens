import argparse
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from .study import ALL_PEERS, CORE, ROOT

INK = "15243A"
MUTED = "51637B"
BLUE = "1457BD"
PALE = "DCE7F3"
PAPER = "F7F9FC"
WHITE = "FFFFFF"


def box(slide, x, y, w, h, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(color)
    shape.line.fill.background()
    return shape


def label(slide, value, x, y, w, h, size=16, color=INK, bold=False, link=None):
    frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = str(value)
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    if link:
        run.hyperlink.address = link
    return frame


def page(deck, section, title, takeaway, source, dark=False):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    background = INK if dark else PAPER
    foreground = WHITE if dark else INK
    secondary = PALE if dark else MUTED
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(background)
    label(slide, section, 0.65, 0.35, 12, 0.25, 13, secondary, True)
    label(slide, title, 0.65, 0.78, 12, 0.8, 34, foreground, True)
    box(slide, 0.65, 6.54, 12.03, 0.02, PALE)
    label(slide, takeaway, 0.65, 6.7, 12, 0.3, 15, foreground, True)
    label(slide, f"PharmaLens  •  Synthetic study  •  {source}", 0.65, 7.1, 11.45, 0.19, 9, secondary)
    label(slide, f"{len(deck.slides):02}", 12.34, 7.1, 0.4, 0.19, 9, secondary)
    return slide


def number(value, suffix="", signed=False):
    if pd.isna(value):
        return "—"
    spec = "+g" if signed and value != 0 else "g"
    return f"{value:{spec}}{suffix}".replace("-", "−")


def measure(value, unit):
    return number(value, "%" if unit == "%" else "/5")


def gap(row):
    unit = "point" if row.gap_unit == "points" and abs(row.gap) == 1 else row.gap_unit
    return number(row.gap, f" {unit}", signed=True)


def pair(slide, row, x, y, width):
    label(slide, row.label, x, y, width, 0.42, 21, INK, True)
    maximum = 100 if row.unit == "%" else 5
    for offset, name, value, color in [
        (0.62, "Company X", row.company_x, BLUE),
        (1.36, "Peer median", row.peer_median, "708AA9"),
    ]:
        start = x + 1.45
        track = width - 2.5
        label(slide, name, x, y + offset, 1.35, 0.3, 13, MUTED)
        box(slide, start, y + offset + 0.04, track, 0.22, PALE)
        if pd.notna(value) and value > 0:
            box(slide, start, y + offset + 0.04, track * value / maximum, 0.22, color)
        label(slide, measure(value, row.unit), start + track + 0.15, y + offset, 0.9, 0.31, 16, INK, True)
    label(slide, f"{gap(row)}  |  {row.peer_n} valid peers  |  {row.question}", x, y + 2.01, width, 0.32, 13, MUTED)


def scorecard_table(slide, rows):
    headers = ("Metric", "Company X", "Peer Q1", "Median", "Peer Q3", "Percentile", "Gap", "Valid n")
    table = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(0.65), Inches(2.15), Inches(12.03), Inches(3.4)).table
    for column, width in zip(table.columns, (3.0, 1.45, 1.2, 1.2, 1.2, 1.4, 1.35, 1.23)):
        column.width = Inches(width)
    values = [headers]
    for row in rows.itertuples():
        values.append((
            row.label, measure(row.company_x, row.unit), measure(row.peer_q1, row.unit),
            measure(row.peer_median, row.unit), measure(row.peer_q3, row.unit),
            number(round(row.percentile_rank * 100, 1), "%"), gap(row), row.peer_n,
        ))
    for i, items in enumerate(values):
        for j, value in enumerate(items):
            cell = table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(INK if i == 0 else WHITE if i % 2 else "EAF0F7")
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(14)
            paragraph.font.bold = i == 0 or j in (0, 6)
            paragraph.font.color.rgb = RGBColor.from_string(WHITE if i == 0 else INK)


def build_report(data_dir, output):
    processed = data_dir / "processed"
    scores = pd.read_csv(processed / "benchmark_scorecard.csv")
    scores = scores.loc[scores["cohort"] == ALL_PEERS].set_index("metric")
    coverage = pd.read_csv(processed / "cohort_coverage.csv").set_index("cohort")
    log = pd.read_csv(processed / "cleaning_log.csv")
    actions = pd.read_csv(processed / "recommendations.csv")
    count = int(coverage.loc[ALL_PEERS, "peer_companies"]) + 1
    adoption, training, governance, automation = (scores.loc[metric] for metric in CORE)
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    deck.core_properties.title = "PharmaLens | GenAI adoption benchmark"
    deck.core_properties.author = "PharmaLens"

    slide = page(deck, "Executive summary", "Company X’s GenAI readiness",
                 f"Adoption is {gap(adoption)} versus peers. Training coverage is {gap(training)}.",
                 "Q04, Q07, Q10, Q13", dark=True)
    for i, row in enumerate((training, governance, automation)):
        x = 0.65 + i * 4.08
        box(slide, x, 2.32, 3.88, 2.52, "233856")
        label(slide, gap(row), x + 0.22, 2.65, 3.42, 0.66, 38, WHITE, True)
        label(slide, row.label, x + 0.22, 3.46, 3.42, 0.4, 17, WHITE, True)
        label(slide, f"{measure(row.company_x, row.unit)} vs {measure(row.peer_median, row.unit)} peer median",
              x + 0.22, 4.05, 3.42, 0.37, 14, PALE)

    slide = page(deck, "Business objective", "Where should Company X invest?",
                 "Compare technology use and the capabilities that support it.", "Client brief")
    for i, (title, body) in enumerate((
        ("Decision", "Choose the first improvements for commercial analytics as GenAI use expands."),
        ("Respondent", "One commercial analytics or operations lead per fictional company."),
        ("Measures", "Workflow adoption, training coverage, governance maturity and reporting automation."),
    )):
        y = 2.02 + i * 1.22
        label(slide, title, 0.65, y, 2.6, 0.45, 23, BLUE, True)
        label(slide, body, 3.1, y, 9.2, 0.48, 19)
        box(slide, 0.65, y + 0.8, 12.03, 0.01, PALE)

    slide = page(deck, "Secondary research", "Public research shaped the questions",
                 "The scorecard uses fictional responses. Public research guided survey design.", "Research sources")
    for i, (title, body, url) in enumerate((
        ("Trinity TGaS AI Readiness Benchmark", "Separate technology, talent and governance measures.",
         "https://trinitylifesciences.com/ai-readiness-benchmark-tgas-advisors/"),
        ("Trinity life sciences L&D brief, 2026", "Ask about training, skills and support separately.",
         "https://trinitylifesciences.com/resources/2026-annual-state-of-learning-development-in-life-sciences/"),
        ("McKinsey State of AI, 2025", "Measure workflow use and ask who oversees adoption.",
         "https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai-how-organizations-are-rewiring-to-capture-value"),
        ("Governance of AI in the pharmaceutical industry, 2025", "Capture approval ownership and review cadence.",
         "https://doi.org/10.1016/j.greeac.2025.100268"),
    )):
        y = 1.97 + i * 0.98
        label(slide, title, 0.65, y, 12, 0.38, 17, BLUE, True, url)
        label(slide, body, 0.65, y + 0.43, 12, 0.32, 15, MUTED)

    slide = page(deck, "Methodology", "Benchmark one company against its peers",
                 "Each metric needs at least five valid peer answers.", "Survey codebook and cleaning log")
    signatures = (
        ("15 questions", "Five blocks cover profile, adoption, workforce, governance and efficiency."),
        (f"{count} companies", f"Company X plus {count - 1} masked peers. Peer cohorts contain "
         f"{coverage.loc['Small', 'peer_companies']} small, {coverage.loc['Mid-sized', 'peer_companies']} mid-sized "
         f"and {coverage.loc['Large', 'peer_companies']} large firms."),
        (f"{len(log)} logged issues", f"{sum(log['action'].eq('excluded'))} rows excluded. Missing or invalid answers stay blank."),
    )
    for i, (title, body) in enumerate(signatures):
        x = 0.65 + i * 4.08
        box(slide, x, 2.17, 3.88, 2.47, WHITE)
        label(slide, title, x + 0.21, 2.43, 3.46, 0.46, 23, BLUE, True)
        label(slide, body, x + 0.21, 3.04, 3.46, 1.16, 17, MUTED)
    label(slide, "Training and adoption, adoption and automation, and size and governance were linked in the simulation.",
          0.65, 5.03, 12, 0.52, 15, MUTED)

    slide = page(deck, "AI adoption", "Workflow adoption and reporting automation",
                 f"Company X records {gap(adoption)} on adoption and {gap(automation)} on reporting automation.",
                 "Q04 and Q13")
    pair(slide, adoption, 0.65, 2.42, 5.7)
    pair(slide, automation, 6.93, 2.42, 5.7)
    label(slide, "Adoption tracks approved GenAI use. Reporting automation includes any technology.",
          0.65, 5.46, 12, 0.4, 15, MUTED)

    slide = page(deck, "Workforce and governance", "Training coverage and governance maturity",
                 f"Training coverage is {measure(training.company_x, training.unit)} and governance maturity is {measure(governance.company_x, governance.unit)}.",
                 "Q07 and Q10")
    pair(slide, training, 0.65, 2.42, 5.7)
    pair(slide, governance, 6.93, 2.42, 5.7)
    label(slide, "Governance stage 2 indicates a draft process. Stage 3 indicates documented use on some cases.",
          0.65, 5.46, 12, 0.4, 15, MUTED)

    slide = page(deck, "Peer scorecard", "Company X against the peer distribution",
                 "Quartiles show how spread out the peer results are.", "Q04, Q07, Q10, Q13")
    scorecard_table(slide, scores.loc[list(CORE)])
    label(slide, "Percentiles below the observed peer range are shown at 0%. Valid counts vary by question.",
          0.65, 5.84, 12, 0.36, 14, MUTED)

    slide = page(deck, "Recommendations", "Set priorities for the next 90 days",
                 "Measure completion and coverage before deciding what to scale.", "Company X scorecard and recommendations")
    if actions.empty:
        label(slide, "No negative gaps with enough valid peer responses.", 0.65, 2.03, 12, 0.41, 20)
    for i, action in enumerate(actions.itertuples()):
        y = 2.02 + i * 1.28
        label(slide, action.recommendation, 0.65, y, 12, 0.4, 19, BLUE, True)
        label(slide, f"Track  •  {action.success_metric}", 0.65, y + 0.48, 12, 0.39, 16)
    label(slide, "Use a real, representative sample before making investment decisions.",
          0.65, 5.95, 12, 0.32, 13, MUTED)

    output.parent.mkdir(parents=True, exist_ok=True)
    deck.save(output)


def main():
    parser = argparse.ArgumentParser(description="Build the PharmaLens executive deck.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT / "powerpoint" / "Final_Report.pptx")
    args = parser.parse_args()
    build_report(args.data_dir, args.output)
    print(args.output)


if __name__ == "__main__":
    main()
