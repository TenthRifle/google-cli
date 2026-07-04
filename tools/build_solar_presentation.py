"""
Build Google Slides presentation from solar video transcript.
Uses gws CLI for Slides API calls.
"""

import json
import subprocess
import sys

PRESENTATION_ID = "1ratt_X6R7mgzzWPq0B4u_dCW94CnbVfjFwurV-XV0SM"

SLIDES = [
    {
        "id": "slide_02",
        "title_id": "sl02_title",
        "body_id": "sl02_body",
        "title": "About This Video",
        "body": "- Channel: Electronics and All\n- 2025 year-end review of a home solar system\n- Narrated by AI for accessibility\n- Duration: ~3 minutes of data-packed insights",
    },
    {
        "id": "slide_03",
        "title_id": "sl03_title",
        "body_id": "sl03_body",
        "title": "Battery Issues",
        "body": "- One battery completely died - warranty replacement saved the day\n- Another battery went undetected by the system\n- Root cause: BMS charge limit dropped below 200A, slowing charging\n- Fix: Swapped CAN Ethernet cables + rebooted - problem solved",
    },
    {
        "id": "slide_04",
        "title_id": "sl04_title",
        "body_id": "sl04_body",
        "title": "Power Production Stats",
        "body": "- Monthly average: ~1 MWh (1,000 kWh)\n- Daily average: ~55 kWh - enough to power multiple homes\n- Rainy summer = free panel cleaning (nature's car wash)\n- System running consistently through the year",
    },
    {
        "id": "slide_05",
        "title_id": "sl05_title",
        "body_id": "sl05_body",
        "title": "Year-Over-Year Comparison",
        "body": "- 2023: 7.8 MWh  (system upgraded halfway through the year)\n- 2024: 17.9 MWh  (best year on record)\n- 2025: 15.9 MWh  (slight dip vs. 2024)\n- Total lifetime generation continues to grow",
    },
    {
        "id": "slide_06",
        "title_id": "sl06_title",
        "body_id": "sl06_body",
        "title": "Record Days and Months",
        "body": "- Best month in 2025: January - 1.47 MWh\n- Best single day in 2025: October 15th - 62 kWh\n- 2023 and 2024 peak single day: 66 kWh\n- System approaching but not quite matching prior peak days",
    },
    {
        "id": "slide_07",
        "title_id": "sl07_title",
        "body_id": "sl07_body",
        "title": "The ROI - After 30 Months",
        "body": "- 67% of total system cost already recovered\n- On track for full payback within the warranty period\n- Still generating - every kWh is pure return\n- Was it worth it? You decide.",
    },
    {
        "id": "slide_08",
        "title_id": "sl08_title",
        "body_id": "sl08_body",
        "title": "Inverter Issues",
        "body": "- Issue 1: Asymmetric three-phase voltages\n  Annoying, but usually self-recovers\n- Issue 2: Earth leakage trips inside the inverter\n  Requires manually opening the panel each time to reset\n- Neither issue caused permanent damage",
    },
    {
        "id": "slide_09",
        "title_id": "sl09_title",
        "body_id": "sl09_body",
        "title": "Final Advice",
        "body": "- Get a good installer - seriously\n- After-sales support matters more than you think\n- Warranty enforcement is crucial\n- Don't just shop on price - vet the support behind the system",
    },
    {
        "id": "slide_10",
        "title_id": "sl10_title",
        "body_id": "sl10_body",
        "title": "What's Next",
        "body": "- Next video: Heating water with solar, even on a cloudy day\n- Subscribe to Electronics and All so you don't miss it\n- Drop your opinion on the 67% ROI in the comments",
    },
]


GWS = r"C:\Users\Sa'adAlly\AppData\Local\nodejs-portable\node-v20.19.1-win-x64\gws.cmd"


def run_gws(args: list[str], body: dict | None = None) -> dict:
    cmd = [GWS, "slides", "presentations"] + args + ["--format", "json"]
    if body:
        cmd += ["--json", json.dumps(body)]
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    output = result.stdout.strip()
    if not output:
        output = result.stderr.strip()
    # Strip leading "Using keyring..." lines
    lines = [l for l in output.splitlines() if not l.startswith("Using")]
    joined = "\n".join(lines).strip()
    if not joined:
        raise RuntimeError(f"Empty response.\nstdout: {result.stdout[:200]}\nstderr: {result.stderr[:500]}\nreturncode: {result.returncode}")
    try:
        return json.loads(joined)
    except json.JSONDecodeError:
        raise RuntimeError(f"Non-JSON output (first 500 chars): {joined[:500]}\nstderr: {result.stderr[:200]}")


def batch1_structure() -> list[dict]:
    """Title slide content + create all 9 content slides."""
    reqs = []
    reqs += [
        {"insertText": {"objectId": "i0", "text": "My Solar Year 2025", "insertionIndex": 0}},
        {"insertText": {"objectId": "i1", "text": "15,900 kWh Generated — Was It Worth It?", "insertionIndex": 0}},
        {
            "updatePageProperties": {
                "objectId": "p",
                "pageProperties": {"pageBackgroundFill": {"solidFill": {"color": {"rgbColor": {"red": 0.098, "green": 0.137, "blue": 0.227}}}}},
                "fields": "pageBackgroundFill",
            }
        },
        {
            "updateTextStyle": {
                "objectId": "i0",
                "style": {"foregroundColor": {"opaqueColor": {"rgbColor": {"red": 1.0, "green": 0.843, "blue": 0.0}}}, "bold": True},
                "fields": "foregroundColor,bold",
            }
        },
        {
            "updateTextStyle": {
                "objectId": "i1",
                "style": {"foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.8, "green": 0.9, "blue": 1.0}}}},
                "fields": "foregroundColor",
            }
        },
    ]
    for i, slide in enumerate(SLIDES):
        reqs.append({
            "createSlide": {
                "objectId": slide["id"],
                "insertionIndex": i + 1,
                "slideLayoutReference": {"predefinedLayout": "TITLE_AND_BODY"},
                "placeholderIdMappings": [
                    {"layoutPlaceholder": {"type": "TITLE", "index": 0}, "objectId": slide["title_id"]},
                    {"layoutPlaceholder": {"type": "BODY", "index": 0}, "objectId": slide["body_id"]},
                ],
            }
        })
    return reqs


def per_slide_text_batches() -> list[tuple[str, list[dict]]]:
    """One batch per slide for text insertion (avoids CLI length limits)."""
    batches = []
    for slide in SLIDES:
        reqs = [
            {"insertText": {"objectId": slide["title_id"], "text": slide["title"], "insertionIndex": 0}},
            {"insertText": {"objectId": slide["body_id"], "text": slide["body"], "insertionIndex": 0}},
        ]
        batches.append((f"text: {slide['title'][:30]}", reqs))
    return batches


def batch3_style() -> list[dict]:
    """Style all content slides."""
    reqs = []
    for slide in SLIDES:
        reqs.append({
            "updatePageProperties": {
                "objectId": slide["id"],
                "pageProperties": {"pageBackgroundFill": {"solidFill": {"color": {"rgbColor": {"red": 0.055, "green": 0.094, "blue": 0.165}}}}},
                "fields": "pageBackgroundFill",
            }
        })
        reqs.append({
            "updateTextStyle": {
                "objectId": slide["title_id"],
                "style": {"foregroundColor": {"opaqueColor": {"rgbColor": {"red": 1.0, "green": 0.843, "blue": 0.0}}}, "bold": True},
                "fields": "foregroundColor,bold",
            }
        })
        reqs.append({
            "updateTextStyle": {
                "objectId": slide["body_id"],
                "style": {"foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.85, "green": 0.93, "blue": 1.0}}}},
                "fields": "foregroundColor",
            }
        })
    return reqs


def send_batch(requests: list[dict], label: str) -> None:
    print(f"  Sending {label} ({len(requests)} requests)...")
    result = run_gws(
        ["batchUpdate", "--params", json.dumps({"presentationId": PRESENTATION_ID})],
        {"requests": requests},
    )
    if "error" in result:
        print("ERROR:", json.dumps(result["error"], indent=2))
        sys.exit(1)
    print(f"  {label} done.")


def main():
    print(f"Building presentation: {PRESENTATION_ID}")
    # send_batch(batch1_structure(), "batch 1 (structure)")  # already applied
    # slides 02-05 text already inserted; start from index 4 (slide_06)
    for label, reqs in per_slide_text_batches()[4:]:
        send_batch(reqs, label)
    send_batch(batch3_style(), "batch 3 (style)")
    print("Success!")
    print(f"View: https://docs.google.com/presentation/d/{PRESENTATION_ID}/edit")


if __name__ == "__main__":
    main()
