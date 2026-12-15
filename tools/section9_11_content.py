"""Text, tables and references of proposal Sections 9 (marketability and lifecycle), 10 (timeline and milestones),
11 (conclusion) and the Project Appendix, used by tools/build_proposal.py. Markup as in section7_content.py.

Section titles and contents follow ECE_414_Proposal_Template_2026_1.docx. Measured numbers are read from
docs/figures/section7_benchmarks.json; costs of the prototype are those of Table 6. Production costs, the selling
price and the lifecycle periods are the team's estimates and are labelled as such in the text. Interpreter rates and
the emission factor were checked on 14 Dec 2026 in the sources cited.
"""
import json
import os

from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
B = json.load(open(os.path.join(FIG, "section7_benchmarks.json")))
R, CAL, SIM = B["recognizer"], B["calib"], B["simulation"]

ACC = "Accessed: 14-Dec-2026"
REFERENCES = {
    "sf_rates": "City and County of San Francisco. American Sign Language (ASL) vendor information, revised "
                f"30 April 2021. *SF.gov*, 2022. Available: https://sf.gov/sites/default/files/2022-08/"
                f"ASL%20Vendor%20Information04.30.2021%20revised_0.pdf [{ACC}].",
    "md_rates": "Maryland Division of Rehabilitation Services. DORS-approved vendors for American Sign Language "
                "interpreting services. *Maryland State Department of Education*. Available: "
                f"https://dors.maryland.gov/InDORS/Resources/Documents/ASL_Vendors.doc [{ACC}].",
    "wiki_plc": "Wikipedia contributors. Product lifecycle. *Wikipedia, The Free Encyclopedia*, 2026. Available: "
                f"https://en.wikipedia.org/wiki/Product_lifecycle [{ACC}].",
    "jetson_life": "NVIDIA. Jetson product lifecycle. *NVIDIA Developer*, 2026. Available: "
                   f"https://developer.nvidia.com/embedded/lifecycle [{ACC}].",
    "epa_batt": "U.S. Environmental Protection Agency. Used lithium-ion batteries. *EPA Recycling*, 2026. Available: "
                f"https://www.epa.gov/recycle/used-lithium-ion-batteries [{ACC}].",
    "egrid": "U.S. Environmental Protection Agency. eGRID2022 summary tables. *Emissions & Generation Resource "
             "Integrated Database*, 2024. Available: https://www.epa.gov/system/files/documents/2024-01/"
             f"egrid2022_summary_tables.pdf [{ACC}].",
    "wiki_gantt": "Wikipedia contributors. Gantt chart. *Wikipedia, The Free Encyclopedia*, 2026. Available: "
                  f"https://en.wikipedia.org/wiki/Gantt_chart [{ACC}].",
}

f1 = lambda x: f"{x:.1f}"

# use-phase energy: Table 12 normal-use power, a working day at a counter
P_W, H_DAY, DAYS = 20, 8, 250
KWH_YEAR = P_W * H_DAY * DAYS / 1000                     # 40 kWh
KG_PER_KWH = 823.1 * 0.45359237 / 1000                   # eGRID2022 U.S. average, 823.1 lb/MWh
KG_YEAR = KWH_YEAR * KG_PER_KWH                          # ~14.9 kg


def update_earlier_sections(b):
    """Forward references to Section 9 now point at the subsection that holds the estimate."""
    b.replace_text("Economically, certified interpreters", "A detailed cost estimate is given in Section 9.",
                   "Section 9 estimates the fabrication cost and selling price of a product version and analyzes "
                   "its lifecycle.")
    # the team reports only top-1 (overall) accuracy: drop the top-5 target and requirement
    b.replace_text("The objective of this project", "at no less than 75% top-1 and 90% top-5 accuracy",
                   "at no less than 75% top-1 accuracy")
    b.replace_text("The confidence scores are as important", "at least 75% top-1 and 90% top-5 accuracy",
                   "at least 75% top-1 accuracy")
    t1 = b.table_after_caption("Table 1.")
    row = t1.findall(qn("w:tr"))[3]
    assert "".join(x.text or "" for x in row.iter(qn("w:t"))).startswith("Top-5 accuracy"), "Table 1 row 3"
    t1.remove(row)
    b.set_cell(b.table_after_caption("Table 3."), 1, 1, "≥ 75% top-1 accuracy on unseen signers, for 100–250 signs",
               expect="≥ 75% top-1 and ≥ 90% top-5")
    b.replace_text("Economic constraints.", "(the detailed estimate will be given in Section 9)",
                   "(Section 9.2 estimates the cost of a production version, and Appendix A lists all components "
                   "and equipment)")


def build(b):
    # ================================================================ 9
    b.heading(1, "9. Marketability and Lifecycle")
    b.heading(2, "9.1 Competition and Alternative Solutions")
    b.body(
        "The working prototype P5 (Section 7.6) uses only parts that can be bought in quantity, so it can serve as "
        "a commercial product prototype. A product would put the Jetson module on a custom carrier board, replace "
        "the data and models licensed for non-commercial use only (Section 6.2) with recordings of paid, consenting "
        "Deaf signers and a commercially licensed translation, and pass UL 62368-1 [28] and FCC authorization. "
        "{tab:compete} compares it with today's alternatives. It does not compete with interpreters for medical, "
        "legal or other important conversations, which the ADA still covers [22]; it is an aid for short, routine "
        "exchanges at a counter where no interpreter is present.")
    b.table("Competition and alternative solutions at a service counter.",
            [1900, 2900, 2200, 2360],
            ["Solution", "How it works", "Cost to the business", "Main limitation"],
            [["On-site ASL interpreter", "Interpreter present in person",
              "$70–$95 per hour, 2 h minimum {cite:md_rates,sf_rates}", "Must be booked in advance"],
             ["Video remote interpreting (VRI)", "Interpreter on a screen over the internet",
              "About $2.00 per minute {cite:sf_rates}", "Needs a fast, stable network"],
             ["Sign-Speak [19]", "Phone camera, recognition on a cloud server", "Not published",
              "Network needed; video leaves the device"],
             ["SignAll [17], Avodah [18]", "Several cameras or depth sensors", "Not published",
              "Large, expensive installation"],
             ["Pen and paper, phone", "Written English", "None", "Slow; English is a second language for many [1]"],
             ["**Proposed device**", "One camera, offline recognition, confirmation before speech",
              "About $1,000 once; no per-use fees", "Limited vocabulary; an aid only"]],
            bold_first_col=True, key="compete")

    b.heading(2, "9.2 Fabrication Cost, Selling Price and Target Customers")
    b.body(
        "{tab:cost} compares the parts cost of the prototype with the team's estimate for a first batch of 100 "
        "units: the same parts bought in quantity, a custom carrier board, about one hour of assembly and testing "
        "per unit, and certification costs shared over the batch, with the battery as an optional accessory. A "
        "first-batch unit costs about $525–$760 and later units about $425–$560. We estimate a selling price of "
        "about $1,000 (battery about $100 extra), with a one-year warranty and vocabulary updates, for a gross "
        "margin of about 25–45% on the first batch and 45–55% later. For a business this equals about 10–14 hours "
        "of on-site interpreting or 8 hours of VRI. The target customers are businesses and public services with a "
        "service counter (pharmacies, banks, post offices, motor vehicle and transit offices, hotels, university "
        "offices), the setting where Deaf survey participants were most willing to use automatic translation [1], "
        "and counters in multilingual neighborhoods; pilot sites at NJIT would be the first.")
    b.table("Estimated cost per unit: prototype and first production batch of 100 units (USD).",
            [4160, 1700, 1700, 1800],
            ["Item", "Prototype", "Batch of 100", "Change"],
            [["Jetson Orin Nano 8 GB (kit; module and carrier)", "250", "230–250", "Custom carrier"],
             ["Solid-state drive, camera, microphone, speaker", "105–180", "80–135", "Volume price"],
             ["7-inch touchscreen", "60–90", "50–70", "Volume price"],
             ["Enclosure, cables, button, LED, adapter", "30–65", "25–45", "Batch printing"],
             ["Battery pack", "50–80", "Optional", "Accessory"],
             ["Assembly and test; certification share", "Team time", "140–260", "Per unit"],
             ["Total", "495–665", "525–760", ""]],
            total_row=True, key="cost")

    b.heading(2, "9.3 Product Lifecycle and Environmental Impact")
    b.body(
        "A product passes through introduction, growth, maturity and decline, and ends with the disposal of its "
        "units {cite:wiki_plc}. We expect pilot units at NJIT and local counters in years 1–2, growth through a "
        "larger vocabulary, domain packs and more languages in years 2–4, maturity with cheaper modules in years "
        "4–6, and decline once continuous sign translation runs on phones. The main outside factor is the module: "
        "NVIDIA announces a Jetson end of life at least 8 months ahead and lists the Orin family until at least "
        "January 2030 {cite:jetson_life}, and the ONNX-based software can move to a successor. A unit should last "
        "about five years; its battery, fan and screen are standard, replaceable parts.")
    b.body(
        "**Disposal and emissions.** The parts are screwed, not glued, so units can be repaired and, at the end of "
        "their life, taken back for a certified electronics recycler; the optional lithium-ion battery must go to "
        "battery recycling, not household trash {cite:epa_batt}. At about "
        f"{P_W} W, {H_DAY} h a day and {DAYS} days a year, the device uses about {KWH_YEAR:.0f} kWh per year, or "
        f"about {KG_YEAR:.0f} kg of CO{{sub:2}} at the U.S. average of 823.1 lb per MWh {{cite:egrid}}, and sends no "
        "video to a data center. All training so far used less than 10 GPU-hours, about "
        f"{3 * KG_PER_KWH:.0f} kg of CO{{sub:2}}. Emissions from manufacturing were not estimated; long life, repair "
        "and recycling are the design's main ways to reduce them.")

    # ================================================================ 10
    b.heading(1, "10. Timeline and Milestones")
    b.body(
        "The project spans ECE 414 (Fall 2026, the proposal) and ECE 416 (Spring 2027, building and testing). "
        "{fig:gantt} is the Gantt chart of both semesters {cite:wiki_gantt}. In the fall the proposal followed the "
        "course schedule, from the technical goals in September to the defense on 20 November and this report on "
        "15 December, while the laptop prototype P1, five recognizer versions and the timing of the language and "
        "speech models were completed. In the winter break the Jetson kit and parts are ordered and the recognizer "
        "is retrained on mixed data (v6) to close the gap between recorded and live accuracy. In the spring the "
        "three goals proceed in parallel under the leads of Table 4, and the whole team assembles, verifies and "
        "validates P5 in April.")
    b.figure(os.path.join(FIG, "fig_gantt.png"), 6.0,
             "Gantt chart of the project over ECE 414 and ECE 416. Dark bars are completed; light bars are planned, "
             "and those on the critical path have a heavy outline. Diamonds are the milestones of {tab:milestones}. "
             "Spring 2027 dates are approximate.", key="gantt")
    b.table("Milestones (spring dates approximate).",
            [600, 1400, 2400, 4960],
            ["No.", "Date", "Milestone", "Completion criterion"],
            [["M1", "15 Dec 2026", "Proposal report", "Submitted and approved"],
             ["M2", "5 Feb 2027", "Hardware running (P3)", "MediaPipe Holistic at ≥ 15 frames/s on the Jetson, or "
              "an alternative from Table 8 chosen"],
             ["M3", "12 Mar 2027", "Bench prototype end to end", "Signs → confirmed sentence → speech in three "
              "languages on the Jetson"],
             ["M4", "9 Apr 2027", "P5 alpha", "All software in the enclosure; latency measured"],
             ["M5", "23 Apr 2027", "Verification complete", "All requirements of {tab:verif} checked"],
             ["M6", "7 May 2027", "Final demonstration", "Validation with Deaf ASL users; ECE 416 report"]],
            bold_first_col=True, key="milestones")
    b.body(
        "The critical path runs through the hardware: ordering the kit, landmark extraction on the Jetson (M2), "
        "deployment of all models, P5 (M4), verification (M5) and validation (M6). The software of Goals 1 and 2 is "
        "developed on laptops first and has several weeks of slack. If M2 fails, separate pose and hand models are "
        "used; if M4 is late, validation starts in English only.")

    # ================================================================ 11
    b.heading(1, "11. Conclusion")
    b.body(
        "We proposed a portable, offline device that lets a Deaf ASL user hold a short two-way conversation at a "
        "service counter: it recognizes signs from one camera, speaks the sentence in English, Turkish or Spanish "
        "only after the user confirms it, shows the reply as text, and asks instead of guessing when unsure. "
        "In ECE 414 we defined three goals with measurable targets, reviewed standards, constraints and risks, "
        "designed the system and its validation, reviewed the related article and patents, and built the first "
        f"prototype. The evidence supports the design: v5 reaches {f1(R['v5_top1'])}% top-1 accuracy on 134 words "
        f"for 11 unseen Deaf signers (target 75%) and answers by itself for {CAL['coverage']:.0f}% of signs with "
        f"{CAL['error']:.1f}% errors; the models need about {SIM['mem_total_gb']:.1f} GB of 8 GB and about 0.7 s "
        "from confirmation to speech; no reviewed patent combines offline processing, confirmation, abstention and "
        "multilingual speech; and the prototype costs about $495–$665.")
    b.body(
        "The open risks are live use, since the first live test of v5 was worse than v4, and the Jetson, on which "
        "nothing has run yet; ECE 416 starts with both. If the milestones are met, the complete device will be "
        "verified in April 2027 and validated with Deaf ASL users before the final demonstration in May 2027. The "
        "outcome will be a tested prototype for routine counter conversations, never a replacement for an "
        "interpreter: Deaf ASL users gain independence in everyday errands, businesses gain a low-cost way to serve "
        "Deaf and multilingual customers, and the confirmation step shows how such technology can be built with "
        "Deaf users rather than for them.")


def build_appendix(b):
    """Project Appendix, placed after Section 12 (References) as in the template."""
    b.start_appendix()
    b.heading(1, "Project Appendix")
    b.heading(2, "A. Proposed Components and Equipment")
    b.table("Proposed components and equipment.",
            [4000, 3060, 2300],
            ["Item", "Use", "Source and cost (USD)"],
            [["Device components (Table 6)", "", ""],
             ["Jetson Orin Nano 8 GB developer kit with 19 V adapter", "Runs all models", "To buy, 250"],
             ["NVMe solid-state drive, 256 GB", "Operating system and models", "To buy, 30–40"],
             ["USB camera, USB microphone, USB speaker", "Signer video, reply, speech", "To buy, 75–140"],
             ["7-inch HDMI touchscreen", "Confirmation screen", "To buy, 60–90"],
             ["Enclosure, cables, adapter, button, LED, switch", "Housing and controls", "To buy or print, 30–65"],
             ["Battery pack, 19 V, about 100 Wh (optional)", "Portable use", "To buy, 50–80"],
             ["Development and test equipment", "", ""],
             ["Team laptops with webcams; Google Colab (L4 GPU); Kaggle", "Development, P1, training", "Owned or "
              "cloud, 0–20"],
             ["USB power meter", "Power of USB devices", "To buy, 15–25"],
             ["Multimeter, bench supply, infrared thermometer", "Power and temperature tests", "NJIT ECE lab"],
             ["3D printer", "Enclosure (P4)", "NJIT makerspace"]],
            group_rows=(0, 7), key="parts")
    b.heading(2, "B. Modern Engineering Tools")
    b.body(
        "Python and PyTorch (training), MediaPipe Holistic (landmarks), ONNX "
        "Runtime and CTranslate2 (deployment and timing), NumPy and Matplotlib (calibration, simulations, figures "
        "and the Gantt chart), Google Colab and Kaggle (cloud GPUs), GitHub (version control, task tracking and "
        "logbook) and a computer-aided design (CAD) program for the enclosure (planned). Project management used "
        "GitHub issues and the commit history in place of Microsoft Project, with the schedule kept as the Gantt "
        "chart of {fig:gantt}. Simulation results are in Section 7.5 ({fig:results}). Manuals and technical "
        "reports used in the design: the Jetson Orin Nano developer kit user guide {cite:nvidia_guide} and "
        "specifications {cite:nvidia_specs}, the ONNX Runtime {cite:onnxruntime} and CTranslate2 "
        "{cite:ctranslate2} documentation, and the NASA Systems Engineering Handbook {cite:nasa}.", indent=False)
    b.heading(2, "C. Logbook Excerpt: Sign Recognizer")
    b.table("Training record of the sign recognizer (top-1 accuracy on unseen signers).",
            [950, 1350, 2400, 2960, 1700],
            ["Version", "Date", "Training data", "Change", "Accuracy"],
            [["v1", "13 Oct 2026", "Kaggle, 250 signs", "Baseline", "61.0%"],
             ["v2", "13 Oct 2026", "Kaggle, 250 signs", "More augmentation", "62.3%"],
             ["v3", "14 Oct 2026", "Kaggle, 250 signs", "Kaggle winning recipe", "66.4%"],
             ["v4", "14 Oct 2026", "Kaggle, 250 signs", "Body-relative features", "67.2%"],
             ["v5", "22 Oct 2026", "ASL Citizen, 134 words", "v4 fine-tuned", f"{f1(R['v5_top1'])}%"],
             ["v6", "Planned", "Both datasets", "Mixed training", "—"]],
            bold_first_col=True, key="train")
    b.heading(2, "D. Team Meeting Log")
    b.body(
        "The team did not keep formal minutes. {tab:meet} was reconstructed afterwards from the dates and contents "
        "of the commits in the team's GitHub repository.", indent=False)
    b.table("Team meeting log, reconstructed from the repository history.",
            [1500, 2500, 5360],
            ["Date", "Topic", "Decisions and actions"],
            [["17 Sep 2026", "Team and project", "Project chosen; shared repository created"],
             ["24–25 Sep 2026", "Introduction", "Patents and survey [1] selected; introduction drafted and "
              "checked against the template"],
             ["1–2 Oct 2026", "Goals, impact, ethics", "Sections 4 and 5 written; responsibilities agreed (Table 4)"],
             ["13–14 Oct 2026", "Goal 1 and datasets", "P1 working; v1–v4 trained; ASL Citizen chosen as main "
              "dataset; interfaces between goals agreed"],
             ["15 Oct 2026", "Constraints and risk", "Section 6 updated with the v4 results"],
             ["22 Oct 2026", "Design methodology", "v5 at 86.6%; live gap found, v6 planned; Section 7 drafted"],
             ["26–30 Oct 2026", "Literature review", "Section 8: article and patents reviewed"],
             ["6 Nov 2026", "Presentation", "Eight-slide presentation drafted"],
             ["20 Nov 2026", "Proposal defense", "Presentation given; slides updated"],
             ["14–15 Dec 2026", "Final report", "Sections 9–11 and appendix added; report shortened; submitted "
              "15 December"]],
            bold_first_col=True, key="meet")

