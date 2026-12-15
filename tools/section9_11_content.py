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
    b.body(
        "This section asks whether the project can lead to a commercial product. It compares the device with the "
        "products and services that Deaf customers and businesses use today, estimates its fabrication cost and "
        "selling price, names the target customers, and follows the product through its lifecycle from "
        "introduction to disposal, including its environmental impact.")

    # ---------------------------------------------------------------- 9.1
    b.heading(2, "9.1 Competition and Alternative Solutions")
    b.body(
        "The working prototype P5 (Section 7.6) is built only from parts that can be bought in quantity, so it can "
        "serve as a commercial product prototype. Three changes would turn it into a product, and none of them "
        "changes the design concept. First, the developer kit is replaced by the Jetson Orin Nano module on a "
        "smaller custom carrier board, as Section 7.2 anticipates. Second, the parts of the software that may be "
        "used only for non-commercial research are replaced (Section 6.2): the recognizer is retrained on "
        "recordings made with paid, consenting Deaf signers, and NLLB-200 is replaced either by a commercially "
        "licensed translation model or, for the template phrases, by translations approved by native speakers and "
        "stored on the device. Third, the device passes safety certification under UL 62368-1 {ref:28} and FCC "
        "equipment authorization (Section 6.2).")
    b.body(
        "Table 23 compares the device with the alternatives a business or a Deaf customer has today. On-site "
        "interpreters remain the standard for important conversations, and public agencies pay about $70–$95 per "
        "hour for them, usually with a two-hour minimum {cite:md_rates,sf_rates}. Video remote interpreting (VRI) "
        "costs about $2.00 per minute {cite:sf_rates} and needs a fast network connection and a screen. The "
        "automatic systems reviewed in Section 8 either need a network connection (Sign-Speak) or several cameras "
        "and sensors (SignAll, Avodah). Writing notes or typing on a phone costs nothing, but it is slow, and for "
        "many Deaf people English is a second language {ref:1}.")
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
        "The device does not compete with interpreters for medical, legal or other important conversations. The "
        "ADA still requires effective communication, which often means a qualified interpreter {ref:22}, and the "
        "device is sold as an aid for the short, routine exchanges at a counter where no interpreter is present. "
        "Its advantages over the alternatives in Table 23 are that it is available at once, works without a "
        "network, keeps video of the signer on the device, speaks only sentences the user has confirmed, and also "
        "speaks Turkish and Spanish.")

    # ---------------------------------------------------------------- 9.2
    b.heading(2, "9.2 Fabrication Cost, Selling Price and Target Customers")
    b.body(
        "**Fabrication cost.** Table 24 compares the parts cost of the prototype (Table 6) with an estimate for a "
        "first production batch of 100 units. The production estimate assumes the same parts bought in quantity, "
        "the module on a custom carrier board, about one hour of assembly, software installation and testing per "
        "unit, and the cost of safety and emissions certification shared over the first 100 units. The battery pack "
        "becomes an optional accessory, because most counters have a power outlet. These are the team's "
        "estimates, not quotations. A first-batch unit costs about $525–$760; once certification is paid, later "
        "units cost about $425–$560.")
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
        "**Selling price.** The parts alone cost about $495–$665 (Table 6), and the device has no per-use or cloud "
        "fees. We estimate a selling price of about $1,000 per unit, with the battery pack as an option for about "
        "$100. The price includes a one-year warranty and vocabulary updates during that year. It gives a gross "
        "margin of about 25–45% on the first batch and 45–55% on later units, which pays for support, repairs, "
        "the paid recordings of Deaf signers and further development. For the business, $1,000 is about the cost "
        "of 10–14 hours of on-site interpreting or about 8 hours of VRI at the rates of Table 23 "
        "{cite:md_rates,sf_rates}. Because the device is an aid and not a replacement, the comparison shows only "
        "that the price is reasonable for a counter where Deaf customers come often; the business still provides "
        "interpreters when the conversation requires one.")
    b.body(
        "**Target customers.** The main buyers are businesses and public services with a service counter: "
        "pharmacies, banks, post offices, motor vehicle offices, transit ticket offices, hotel front desks, and "
        "university offices and libraries. These match the setting where Deaf survey participants were most "
        "willing to use automatic translation, going into a business, and the form factor most of them accepted, "
        "a stand-alone counter device {ref:1}. Because the device also speaks Turkish and Spanish, "
        "counters in multilingual neighborhoods are a second target. Deaf users who want a portable device of "
        "their own are a later market, which would need a larger vocabulary first. The first customers would be "
        "pilot sites at NJIT and in the local Deaf community, chosen together with Deaf users.")

    # ---------------------------------------------------------------- 9.3
    b.heading(2, "9.3 Product Lifecycle and Environmental Impact")
    b.body(
        "A product's lifecycle runs from its introduction through growth and maturity to its decline, and it ends "
        "with the disposal of the units in use {cite:wiki_plc}. Table 25 gives our projection for the device. "
        "The periods are estimates. The main outside factor is the processing module: NVIDIA publishes a "
        "lifecycle for each Jetson module, announces the end of life at least 8 months before the last shipment, "
        "and lists the Orin family as available until at least January 2030 {cite:jetson_life}. Because the "
        "models run through ONNX Runtime (Section 7.3), the software can move to a successor module before the "
        "Orin Nano is discontinued.")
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
        "**Disposal and hazardous waste.** The device contains a printed circuit board, a display, cables and an "
        "optional lithium-ion battery. Its parts are screwed rather than glued, so they can be separated, repaired "
        "and recycled, and at the end of its life the device is taken back and sent to a certified electronics "
        "recycler. Lithium-ion batteries must not go into household trash or recycling bins, because they can "
        "start fires; they go to a battery recycling or hazardous waste collection point {cite:epa_batt}. Parts "
        "are chosen with declared compliance with restrictions on hazardous substances such as lead, mercury and "
        "cadmium.")
    b.body(
        f"**Carbon emissions.** In use, the device draws about {P_W} W (Table 12). At a counter open "
        f"{H_DAY} h a day for {DAYS} days a year it uses about {KWH_YEAR:.0f} kWh per year. With the average U.S. "
        f"grid emission rate of 823.1 lb CO{{sub:2}} per MWh, or {KG_PER_KWH:.3f} kg per kWh {{cite:egrid}}, this "
        f"is about {KG_YEAR:.0f} kg of carbon dioxide (CO{{sub:2}}) per year, or about {5 * KG_YEAR:.0f} kg over "
        "a five-year life. Running the models on the device also avoids the energy of sending video to a data "
        "center and processing it there. Training is small by comparison: all recognizer versions so far used "
        "less than 10 hours on one cloud GPU, which at an assumed 0.3 kW for the GPU and its share of the server "
        f"is about 3 kWh, or about {3 * KG_PER_KWH:.0f} kg of CO{{sub:2}}. We have not estimated the emissions of "
        "manufacturing the parts, which for small electronics are often larger than those of use; long life, "
        "repair and recycling are the main ways the design reduces them.")

    # ================================================================ 10
    b.heading(1, "10. Timeline and Milestones")
    b.body(
        "The project runs over two semesters: the proposal in ECE 414 (Fall 2026) and the design, construction "
        "and testing of the device in ECE 416 (Spring 2027). Fig. 12 is the Gantt chart of the whole project. A "
        "Gantt chart shows each task as a bar along a time axis, so that the start, end and overlap of tasks and "
        "the dependencies between them can be seen at a glance {cite:wiki_gantt}.")

    # ---------------------------------------------------------------- 10.1
    b.heading(2, "10.1 Work Completed in ECE 414")
    b.body(
        "The upper part of Fig. 12 shows the work of the fall semester, with the dates recorded in the team's "
        "repository. The proposal followed the ECE 414 schedule: title and technical goals in September, "
        "constraints and design methodology in October, the literature review at the end of October, the "
        "proposal defense on 20 November and this report in December. Technical work started at the same time "
        "instead of waiting for the proposal. The laptop prototype P1 and five versions of the recognizer were "
        "built in October, and the translation, speech and speech recognition models were timed on a 4-core "
        "processor (Section 7.5). Section 11 lists the completed tasks and their results.")

    # ---------------------------------------------------------------- 10.2
    b.heading(2, "10.2 Schedule for ECE 416")
    b.body(
        "The lower part of Fig. 12 is the plan for the spring semester. The dates are approximate, counted from "
        "the start of classes on about 19 January 2027, and the tasks of each goal are led by the members of "
        "Table 4. Two tasks start in the winter break. The Jetson kit and the other parts of Table 6 are ordered "
        "at once, because hardware delivery is a risk in Table 8, and the recognizer is retrained on a mix of the "
        "Kaggle and ASL Citizen data (v6) to find the cause of the gap between recorded and live accuracy.")
    b.figure(os.path.join(FIG, "fig_gantt.png"), 6.3,
             "Gantt chart of the project over ECE 414 (Fall 2026) and ECE 416 (Spring 2027). Completed tasks are "
             "dark; planned tasks are light, and those on the critical path have a heavy outline. Diamonds are the "
             "milestones of Table 26. Spring 2027 dates are approximate.")
    b.body(
        "The three goals then proceed in parallel, as Section 6.2 requires. Goal 1 records the vocabulary with "
        "Deaf signers, after consent and any IRB review, fine-tunes the recognizer on recordings from the device "
        "camera and recalibrates the confidence threshold for it. Goal 2 tests the confirmation screen with the "
        "paper prototype P2, then builds the sentence builder and interface, translation and speech output, and "
        "the reply channel, first on laptops. Goal 3 sets up the Jetson (P3), tests landmark extraction on it "
        "first, then deploys and optimizes all models, while the enclosure (P4) is designed and printed. In "
        "April the whole team assembles P5, verifies it against Table 16 and validates it with Deaf ASL users at "
        "a mock service counter (Section 7.7), and the results go into the ECE 416 report and demonstration.")

    # ---------------------------------------------------------------- 10.3
    b.heading(2, "10.3 Milestones and Critical Path")
    b.body(
        "Table 26 lists the six milestones. Each has a completion criterion that can be checked, so the team can "
        "tell whether the project is on schedule. At each milestone the risks of Table 8 are reviewed again.")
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
        "The critical path, the chain of tasks with no slack, runs through the hardware: ordering the kit, "
        "landmark extraction on the Jetson (M2), deployment and optimization of all models, assembly of P5 (M4), "
        "verification (M5) and validation with Deaf users (M6). A delay in any of these delays the end of the "
        "project. The software of Goals 1 and 2 is developed on laptops first and is therefore not on the "
        "critical path, which gives it several weeks of slack. Two fallbacks protect the critical path. If "
        "MediaPipe Holistic misses 15 frames/s at M2, separate pose and hand models are used instead (Table 8). "
        "If P5 is late at M4, validation is done first in English only, and Turkish and Spanish are added "
        "afterwards. The team tracks tasks in its GitHub repository and meets weekly to update the chart.")

    # ================================================================ 11
    b.heading(1, "11. Conclusion")
    b.body(
        "We proposed a portable device that lets a Deaf American Sign Language user hold a short two-way "
        "conversation at a service counter without an interpreter present. One camera captures the signer, the "
        "device recognizes the signs and builds an English sentence, and only after the user confirms the "
        "sentence does it speak it in English, Turkish or Spanish; the hearing person's reply is shown as text. "
        "Everything runs offline on a Jetson Orin Nano, and when the device is unsure it asks the user instead of "
        "guessing.")
    b.body(
        "The proposal rests on four points. First, the need is real: Deaf users often cannot get an interpreter, "
        "and they are most willing to use automatic translation when going into a business {ref:1}. Second, the "
        f"recognition is already good enough on recorded data: the v5 recognizer reaches {f1(R['v5_top1'])}% "
        "top-1 accuracy on 134 words for 11 Deaf signers it has never seen, above the target of 75%, and with its "
        f"calibrated threshold it answers by itself for {CAL['coverage']:.0f}% of signs with "
        f"{CAL['error']:.1f}% errors among them. Third, the design fits the hardware: the measured models need about "
        f"{SIM['mem_total_gb']:.1f} GB of the Jetson's 8 GB, and speech starts about 0.7 s after confirmation on "
        "an ordinary 4-core processor, below the 1.2 s target. Fourth, the design is original and affordable: the "
        "patents reviewed in Section 8 each have some of its features, but none combines offline processing, "
        "confirmation before speech, abstention and multilingual output, and the prototype costs about $495–$665.")
    b.body("Table 27 lists the tasks completed in ECE 414 and their results.")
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
        "The main open question is not accuracy on recorded data but use in the real world. The first live test "
        "of v5 with a laptop camera was worse than v4, and nothing has yet run on the Jetson. ECE 416 therefore "
        "starts with these two risks: the hardware is ordered in the winter break, landmark extraction is tested "
        "on it first (M2), and the recognizer is fine-tuned and recalibrated on recordings from the device camera. "
        "If the milestones of Table 26 are met, a complete device will be verified in April 2027 and validated "
        "with Deaf ASL users before the final demonstration in May 2027.")
    b.body(
        "The outcome of the project will be a working, tested prototype of an offline sign-to-speech device and "
        "honest measurements of how well it works for different signers. It will be used at service counters for "
        "short, routine conversations when no interpreter is present, never in place of one. Deaf ASL users "
        "benefit first, through more independence in everyday errands; businesses and public services benefit "
        "through a low-cost way to communicate with Deaf and multilingual customers; and the design, with its "
        "confirmation step and per-signer evaluation, shows how such technology can be built with Deaf users "
        "rather than for them.")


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
