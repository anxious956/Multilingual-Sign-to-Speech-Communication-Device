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
        "The working prototype P5 (Section 7.6) is built only from parts that can be bought in quantity, so it can "
        "serve as a commercial product prototype. A product would use the Jetson module on a custom carrier board, "
        "replace what may be used only for non-commercial research (Section 6.2) by recordings of paid, consenting "
        "Deaf signers and a commercially licensed or pre-approved translation of the template phrases, and pass "
        "UL 62368-1 {ref:28} and FCC equipment authorization. Table 23 compares the device with the alternatives "
        "available today. On-site interpreters cost public agencies about $70–$95 per hour, usually with a two-hour "
        "minimum {cite:md_rates,sf_rates}; video remote interpreting (VRI) costs about $2.00 per minute "
        "{cite:sf_rates} and needs a fast network.")
    b.table("Competition and alternative solutions at a service counter.",
            [1750, 2150, 1650, 1200, 2610],
            ["Solution", "How it works", "Cost to the business", "Works offline", "Main limitation"],
            [["On-site ASL interpreter", "Qualified interpreter present in person",
              "$70–$95 per hour, 2 h minimum {cite:md_rates,sf_rates}", "Yes",
              "Must be booked in advance; not available for short, unplanned visits"],
             ["Video remote interpreting (VRI)", "Interpreter on a tablet or screen over the internet",
              "About $2.00 per minute {cite:sf_rates}", "No", "Needs a fast, stable network; video can freeze"],
             ["Sign-Speak (patent [19])", "Phone camera; recognition on a cloud server", "Not published", "No",
              "Sends video of the signer to a server; network needed"],
             ["SignAll [17]; Avodah [18]", "Several cameras or depth sensors and a computer", "Not published", "Yes",
              "Larger, more expensive installation"],
             ["Pen and paper; typing on a phone", "Written English", "None", "Yes",
              "Slow; English is a second language for many Deaf people [1]"],
             ["**Proposed device**", "One camera, on-device recognition, confirmation before speech",
              "About $1,000 once (Section 9.2); no per-use fees", "Yes",
              "Limited vocabulary (134 words now, 250 or more planned); an aid, not an interpreter"]],
            bold_first_col=True)
    b.body(
        "The device does not compete with interpreters for medical, legal or other important conversations; the "
        "ADA still requires effective communication {ref:22}. It is an aid for short, routine exchanges at a counter "
        "where no interpreter is present, and its advantages are that it is available at once, works offline, keeps "
        "video of the signer on the device, speaks only confirmed sentences, and also speaks Turkish and Spanish.")

    b.heading(2, "9.2 Fabrication Cost, Selling Price and Target Customers")
    b.body(
        "**Fabrication cost.** Table 24 compares the parts cost of the prototype (Table 6) with the team's estimate "
        "for a first batch of 100 units: the same parts bought in quantity, the module on a custom carrier board, "
        "about one hour of assembly and testing per unit, and certification costs shared over the batch. The "
        "battery becomes an optional accessory, because most counters have a power outlet. A first-batch unit costs "
        "about $525–$760, and later units about $425–$560.")
    b.table("Estimated cost per unit: the prototype and a first production batch of 100 units (USD).",
            [3560, 1900, 1900, 2000],
            ["Item", "Prototype (Table 6)", "Batch of 100 (estimate)", "Change"],
            [["Jetson Orin Nano 8 GB (developer kit; module and carrier board)", "250", "230–250",
              "Custom carrier board"],
             ["NVMe solid-state drive, 256 GB", "30–40", "25–35", "Volume price"],
             ["USB RGB camera, 1080p", "40–70", "30–50", "Volume price"],
             ["USB microphone and powered speaker", "35–70", "25–50", "Volume price"],
             ["7-inch touchscreen display", "60–90", "50–70", "Volume price"],
             ["Enclosure, cables, button, LED, adapter", "30–65", "25–45", "Batch printing or molding"],
             ["Battery pack", "50–80", "Optional", "Sold as an accessory"],
             ["Assembly, software installation and test", "Team time", "40–60", "About 1 h per unit"],
             ["Safety and emissions certification, shared", "—", "100–200", "Paid once, spread over 100 units"],
             ["Total", "495–665", "525–760", ""]],
            bold_first_col=False, total_row=True)
    b.body(
        "**Selling price and customers.** We estimate a selling price of about $1,000, with the battery as an option "
        "for about $100, including a one-year warranty and vocabulary updates. This gives a gross margin of about "
        "25–45% on the first batch and 45–55% later, and equals about 10–14 hours of on-site interpreting or "
        "8 hours of VRI {cite:md_rates,sf_rates}. The main customers are businesses and public services with a "
        "service counter: pharmacies, banks, post offices, motor vehicle offices, transit ticket offices, hotels and "
        "university offices. This is the setting where Deaf survey participants were most willing to use automatic "
        "translation, in the stand-alone form most of them accepted {ref:1}. Counters in multilingual neighborhoods "
        "are a second market, and pilot sites at NJIT and in the local Deaf community would be the first customers.")

    b.heading(2, "9.3 Product Lifecycle and Environmental Impact")
    b.body(
        "A product's lifecycle runs from introduction through growth and maturity to decline, and ends with the "
        "disposal of the units {cite:wiki_plc}. Table 25 gives our estimate for the device. The main outside factor "
        "is the processing module: NVIDIA announces the end of life of a Jetson module at least 8 months before the "
        "last shipment and lists the Orin family as available until at least January 2030 {cite:jetson_life}; "
        "because the models run through ONNX Runtime, the software can move to a successor module.")
    b.table("Projected product lifecycle (estimates).",
            [1500, 1250, 3600, 3010],
            ["Stage", "Period", "What happens", "Environmental aspect"],
            [["Introduction", "Years 1–2", "Pilot units at NJIT and local service counters; vocabulary chosen with "
              "Deaf users; small batches", "Small batches; units returned from pilots are refurbished"],
             ["Growth", "Years 2–4", "Larger vocabulary, domain packs (pharmacy, transit), more spoken languages; "
              "sales to chains and public agencies", "Software updates extend the life of units already sold"],
             ["Maturity", "Years 4–6", "Competition from apps and other devices; cost reduction with newer, cheaper "
              "modules", "Repair and part replacement instead of new units"],
             ["Decline", "After about year 6", "Continuous sign translation (Section 3.5) and more powerful phones "
              "make a dedicated device less needed; software moved to general hardware",
              "Take-back of units for refurbishment or recycling"],
             ["End of life of a unit", "About 5 years of daily use", "Battery, fan and touchscreen wear first; all "
              "are standard, replaceable parts", "Electronic waste and battery recycling (below)"]],
            bold_first_col=True)
    b.body(
        "**Disposal.** The parts are screwed rather than glued, so they can be repaired, separated and recycled, and "
        "units are taken back at the end of their life for a certified electronics recycler. The optional "
        "lithium-ion battery must go to a battery recycling or hazardous waste collection point, not to household "
        "trash, because it can start fires {cite:epa_batt}. Parts are chosen with declared compliance with "
        "restrictions on lead, mercury and cadmium.")
    b.body(
        f"**Carbon emissions.** At about {P_W} W (Table 12), {H_DAY} h a day and {DAYS} days a year, the device uses "
        f"about {KWH_YEAR:.0f} kWh per year. At the U.S. average of 823.1 lb CO{{sub:2}} per MWh ({KG_PER_KWH:.3f} kg "
        f"per kWh) {{cite:egrid}}, this is about {KG_YEAR:.0f} kg of CO{{sub:2}} per year, or {5 * KG_YEAR:.0f} kg over "
        "five years, and no video is sent to a data center. All training so far used less than 10 GPU-hours, about "
        f"3 kWh or {3 * KG_PER_KWH:.0f} kg of CO{{sub:2}} at an assumed 0.3 kW. Emissions from manufacturing the parts "
        "were not estimated; long life, repair and recycling are the design's main ways to reduce them.")

    # ================================================================ 10
    b.heading(1, "10. Timeline and Milestones")
    b.body(
        "The project runs over two semesters: the proposal in ECE 414 (Fall 2026) and the design, construction and "
        "testing of the device in ECE 416 (Spring 2027). Fig. 12 is the Gantt chart of the whole project; a Gantt "
        "chart shows each task as a bar along a time axis, so that overlaps and dependencies can be seen at a glance "
        "{cite:wiki_gantt}.")
    b.heading(2, "10.1 Work Completed in ECE 414")
    b.body(
        "The upper part of Fig. 12 shows the fall semester, with the dates recorded in the team's repository. The "
        "proposal followed the course schedule, from the title and technical goals in September to the proposal "
        "defense on 20 November and this report in December. Technical work ran alongside it: the laptop prototype "
        "P1 and five versions of the recognizer were built in October, and the language and speech models were "
        "timed (Section 7.5). Section 11 lists the completed tasks.")
    b.heading(2, "10.2 Schedule for ECE 416")
    b.body(
        "The lower part of Fig. 12 is the plan for the spring semester, counted from the start of classes on about "
        "19 January 2027; each goal is led by the members of Table 4. The Jetson kit and parts are ordered in the "
        "winter break, because hardware delivery is a risk in Table 8, and the recognizer is retrained on mixed data "
        "(v6) to find the cause of the gap between recorded and live accuracy.")
    b.figure(os.path.join(FIG, "fig_gantt.png"), 6.3,
             "Gantt chart of the project over ECE 414 (Fall 2026) and ECE 416 (Spring 2027). Completed tasks are "
             "dark; planned tasks are light, and those on the critical path have a heavy outline. Diamonds are the "
             "milestones of Table 26. Spring 2027 dates are approximate.")
    b.body(
        "The goals then proceed in parallel. Goal 1 records the vocabulary with Deaf signers and fine-tunes and "
        "recalibrates the recognizer for the device camera. Goal 2 tests the screen with the paper prototype P2 and "
        "builds the sentence builder, translation, speech output and reply channel on laptops. Goal 3 sets up the "
        "Jetson (P3), tests landmark extraction first, deploys and optimizes the models, and prints the enclosure "
        "(P4). In April the team assembles P5, verifies it against Table 16 and validates it with Deaf ASL users.")
    b.heading(2, "10.3 Milestones and Critical Path")
    b.body("Table 26 lists the six milestones, each with a completion criterion that can be checked; the risks of "
           "Table 8 are reviewed again at each one.")
    b.table("Milestones of the project (spring dates approximate).",
            [600, 1450, 2150, 3660, 1500],
            ["No.", "Date", "Milestone", "Completion criterion", "Lead"],
            [["M1", "15 Dec 2026", "Proposal report submitted", "Sections 1–12 and the appendix complete; proposal "
              "approved by the instructor", "Whole team"],
             ["M2", "5 Feb 2027", "Hardware running (P3)", "Jetson set up with the Wi-Fi card removed; MediaPipe "
              "Holistic at no less than 15 frames/s, or an alternative from Table 8 chosen", "M. Simmons"],
             ["M3", "12 Mar 2027", "Bench prototype end to end (P3)", "On the Jetson: signs → confirmed English "
              "sentence → speech in English, Turkish and Spanish; P2 results in the screen design", "Whole team"],
             ["M4", "9 Apr 2027", "P5 alpha in the enclosure", "All software running in the P4 enclosure; latency "
              "from confirmation to speech measured", "Whole team"],
             ["M5", "23 Apr 2027", "Verification complete", "Every requirement of Table 16 tested, analyzed, "
              "inspected or demonstrated, with results recorded", "Whole team"],
             ["M6", "7 May 2027", "Final demonstration and report", "Validation with Deaf ASL users done; ECE 416 "
              "report, demonstration and poster delivered", "Whole team"]],
            bold_first_col=True)
    b.body(
        "The critical path runs through the hardware: ordering the kit, landmark extraction on the Jetson (M2), "
        "deployment of all models, assembly of P5 (M4), verification (M5) and validation (M6). The software of "
        "Goals 1 and 2 is developed on laptops first and has several weeks of slack. If MediaPipe Holistic misses "
        "15 frames/s at M2, separate pose and hand models are used (Table 8); if P5 is late at M4, validation starts "
        "in English only. Tasks are tracked in the team's GitHub repository and reviewed at weekly meetings.")

    # ================================================================ 11
    b.heading(1, "11. Conclusion")
    b.body(
        "We proposed a portable, offline device that lets a Deaf ASL user hold a short two-way conversation at a "
        "service counter when no interpreter is present: it recognizes the signs from one camera, speaks the "
        "sentence in English, Turkish or Spanish only after the user confirms it, shows the hearing person's reply "
        "as text, and asks the user instead of guessing when it is unsure.")
    b.body(
        "Four points support the proposal. The need is real, and Deaf users are most willing to use automatic "
        f"translation in a business {{ref:1}}. Recognition already meets its target on recorded data: v5 reaches "
        f"{f1(R['v5_top1'])}% top-1 accuracy on 134 words for 11 unseen Deaf signers, against a 75% target, and "
        f"answers by itself for {CAL['coverage']:.0f}% of signs with {CAL['error']:.1f}% errors. The design fits the "
        f"hardware: about {SIM['mem_total_gb']:.1f} GB of 8 GB and about 0.7 s from confirmation to speech on a "
        "4-core processor. And it is original and affordable: no reviewed patent combines offline processing, "
        "confirmation, abstention and multilingual speech, and the prototype costs about $495–$665. Table 27 lists "
        "the tasks completed in ECE 414.")
    b.table("Tasks completed in ECE 414 and their results.",
            [2900, 6460],
            ["Task", "Result"],
            [["Problem, objectives and technical goals", "Service-counter setting chosen from Deaf users' "
              "priorities; three technical goals with measurable targets (Table 3) and a lead for each (Table 4)"],
             ["Community impact, ethics, standards", "Ethical issues and responses (Table 5); six standards "
              "reviewed (Section 6.1); constraints in six groups and 17 assessed risks (Table 8)"],
             ["Design methodology", "Design flow (Fig. 5), decision matrix (Table 11), hardware block diagram "
              "(Fig. 6), prototypes P1–P5 (Table 14) and verification matrix (Table 16)"],
             ["P1 and the recognizer (Goal 1)", f"Laptop demonstrator at about 20 frames/s; five versions; v5 at "
              f"{f1(R['v5_top1'])}% top-1 on 11 unseen Deaf signers (134 words); calibrated abstention"],
             ["Language and speech models (Goal 2)", "Translation, speech output and speech recognition timed on "
              "a 4-core processor (Table 13); about 0.7 s from confirmation to speech"],
             ["Embedded platform (Goal 3)", f"Platform chosen; memory budget of about {SIM['mem_total_gb']:.1f} GB "
              "of 8 GB; power estimate about 20 W in normal use (Table 12)"],
             ["Literature review", "One article and four patents reviewed in detail; originality of the "
              "combination shown (Table 22)"],
             ["Marketability and schedule", "Competition, cost and lifecycle (Section 9); two-semester Gantt chart "
              "and milestones (Section 10)"]],
            bold_first_col=True)
    b.body(
        "The main open question is real-world use: the first live test of v5 was worse than v4, and nothing has run "
        "on the Jetson yet, so ECE 416 starts with these two risks. If the milestones of Table 26 are met, the "
        "complete device will be verified in April 2027 and validated with Deaf ASL users before the final "
        "demonstration in May 2027. The outcome will be a tested prototype with honest per-signer measurements, "
        "used for routine counter conversations and never in place of an interpreter. Deaf ASL users gain "
        "independence in everyday errands, businesses gain a low-cost way to serve Deaf and multilingual customers, "
        "and the confirmation step shows how such technology can be built with Deaf users rather than for them.")


def build_appendix(b):
    """Project Appendix, placed after Section 12 (References) as in the template."""
    b.start_appendix()
    b.heading(1, "Project Appendix")
    b.body(
        "The appendix contains the list of proposed components and equipment, the modern engineering tools used "
        "in the project, an excerpt of the team's logbook for the sign recognizer, and the team's meeting log. The full records, including "
        "the training scripts, measurement scripts and results, are kept in the team's GitHub repository.")
    b.heading(2, "A. Proposed Components and Equipment")
    b.table("Proposed components and equipment.",
            [3300, 3060, 1500, 1500],
            ["Item", "Use", "Source", "Cost (USD)"],
            [["Device components (Table 6)", "", "", ""],
             ["NVIDIA Jetson Orin Nano 8 GB developer kit, with 19 V adapter", "Runs all models", "To buy", "250"],
             ["NVMe solid-state drive, 256 GB", "Operating system and models", "To buy", "30–40"],
             ["USB RGB camera, 1080p, 30 frames/s", "Captures the signer", "To buy", "40–70"],
             ["USB directional microphone", "Records the reply", "To buy", "20–40"],
             ["USB-powered speaker", "Plays the speech", "To buy", "15–30"],
             ["7-inch HDMI touchscreen", "Confirmation screen", "To buy", "60–90"],
             ["3D-printed enclosure, cables, mounts", "Housing (P4, P5)", "To buy / print", "20–40"],
             ["Battery pack, 19 V, about 100 Wh (optional)", "Portable use", "To buy", "50–80"],
             ["DisplayPort-to-HDMI adapter, push button, LED, power switch", "Display, controls, power",
              "To buy", "10–25"],
             ["Test and development equipment", "", "", ""],
             ["Team laptops with webcams", "Development; prototype P1", "Owned", "0"],
             ["Google Colab (L4 GPU) and Kaggle notebooks", "Training the recognizer", "Cloud", "0–20"],
             ["USB power meter", "Power of USB devices", "To buy", "15–25"],
             ["Digital multimeter, bench power supply", "Power and battery tests", "NJIT ECE lab", "0"],
             ["Infrared thermometer", "Enclosure temperature (UL 62368-1)", "NJIT ECE lab", "0"],
             ["3D printer", "Enclosure (P4)", "NJIT makerspace", "Material only"]],
            group_rows=(0, 10))
    b.heading(2, "B. Modern Engineering Tools")
    b.table("Modern engineering tools used in the project.",
            [2600, 4460, 2300],
            ["Tool", "Use", "Results in"],
            [["Python, PyTorch", "Training and testing the recognizer", "Section 7.5, Fig. 7"],
             ["MediaPipe Holistic", "Body and hand landmarks from video", "P1; Sections 4.1, 7.3"],
             ["ONNX Runtime, CTranslate2", "Deployment and timing of the models at reduced precision",
              "Table 13"],
             ["NumPy, Matplotlib", "Calibration, simulations, memory budget, figures and the Gantt chart",
              "Figs. 7–10 and 12"],
             ["Google Colab, Kaggle", "Cloud GPU training; data preparation", "Appendix C"],
             ["GitHub", "Version control, task tracking and logbook (commit history)", "Section 10"],
             ["Computer-aided design (CAD) program", "Enclosure design for 3D printing (planned)", "P4"]],
            bold_first_col=True)
    b.heading(2, "C. Logbook Excerpt: Sign Recognizer")
    b.body(
        "Table 30 summarizes the training record of the recognizer from the team's logbook. Accuracy is top-1 on "
        "signers never seen in training.")
    b.table("Training record of the sign recognizer.",
            [950, 1250, 2250, 3010, 1900],
            ["Version", "Date", "Training data", "Change", "Test accuracy"],
            [["v1", "13 Oct 2026", "Kaggle, 250 signs", "Baseline, 40 epochs", "61.0% (250 signs)"],
             ["v2", "13 Oct 2026", "Kaggle, 250 signs", "More augmentation and dropout, 60 epochs",
              "62.3% (250 signs)"],
             ["v3", "13 Oct 2026", "Kaggle, 250 signs", "Recipe of the Kaggle winning solution, 300 epochs",
              "66.4% (250 signs)"],
             ["v4", "13 Oct 2026", "Kaggle, 250 signs", "Body-relative coordinates, hand-shape features",
              "67.2% (250 signs)"],
             ["v5", "22 Oct 2026", "ASL Citizen, 134 words", "v4 fine-tuned on ASL Citizen",
              f"{f1(R['v5_top1'])}% (134 words)"],
             ["v6", "Planned", "Kaggle and ASL Citizen", "Mixed training for live robustness", "—"]],
            bold_first_col=True)
    b.heading(2, "D. Team Meeting Log")
    b.body(
        "The team did not keep formal minutes during the semester. Table 31 was reconstructed afterwards from the "
        "dates and contents of the commits in the team's GitHub repository, which record when each piece of work "
        "was discussed, agreed and delivered.")
    b.table("Team meeting log, reconstructed from the repository history.",
            [1300, 2700, 5360],
            ["Date", "Topic", "Decisions and actions"],
            [["17 Sep 2026", "Team formation and project idea", "Sign-to-speech device chosen as the project; "
              "shared repository created; members start reading on sign language recognition"],
             ["24 Sep 2026", "Literature and introduction", "Four related patents and the Deaf community survey [1] "
              "selected; first introduction draft written"],
             ["25 Sep 2026", "Review against the course template", "Introduction split into subsections 3.1–3.7 "
              "and expanded to five pages; reference format and acronyms fixed"],
             ["1–2 Oct 2026", "Technical goals, impact and ethics", "Sections 4 and 5 written and reviewed; "
              "responsibilities for each goal agreed (Table 4)"],
             ["13 Oct 2026", "Goal 1 progress", "Webcam landmark capture and laptop demonstrator (P1) working; "
              "Kaggle data reduced; recognizer versions v1 and v2 trained"],
             ["14 Oct 2026", "Datasets and interfaces", "ASL Citizen chosen as the main dataset and WLASL dropped; "
              "v3 and v4 trained; confidence calibration added; data passed between the goals agreed"],
             ["15 Oct 2026", "Constraints and risk", "Section 6 updated with the v4 results and the time "
              "constraint; team number added to the cover page"],
             ["22 Oct 2026", "Design methodology", "v5 reaches 86.6% top-1; first live test of v5 worse than v4, "
              "so v6 (mixed training) is planned; Section 7 and the block diagram drafted"],
             ["26–30 Oct 2026", "Literature review", "Section 8 written: articles and patents reviewed; separate "
              "upload file prepared"],
             ["6 Nov 2026", "Presentation draft", "Eight-slide presentation in the course format; plain, readable "
              "design agreed"],
             ["20 Nov 2026", "Proposal defense", "Presentation given; slides updated (benchmark, vocabulary goal, "
              "constraints)"],
             ["14–15 Dec 2026", "Final proposal report", "Sections 9–11 and the appendix added; report shortened; "
              "only top-1 accuracy reported; submitted on 15 December"]],
            bold_first_col=True)
