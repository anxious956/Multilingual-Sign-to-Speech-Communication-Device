"""Text, tables and references of proposal Section 7, used by tools/build_proposal.py.

Markup: **bold**, *italic*, {cite:key} for a new reference (numbered from 30), {ref:N} for an existing one [N].
Measured numbers are read from docs/figures/section7_benchmarks.json (tools/bench_section7.py).
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
B = json.load(open(os.path.join(FIG, "section7_benchmarks.json")))

REFERENCES = {
    "nvidia_specs": "NVIDIA. Jetson Orin Nano Super Developer Kit: technical specifications. *NVIDIA*, 2026. "
                    "Available: https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/"
                    "nano-super-developer-kit/ [Accessed: 22-Oct-2026].",
    "hyman": "Hyman, B. *Fundamentals of Engineering Design*, 2nd ed. Prentice Hall, Upper Saddle River, NJ, 2003.",
    "guo": "Guo, C., Pleiss, G., Sun, Y., and Weinberger, K. Q. On calibration of modern neural networks. "
           "*Proceedings of the 34th International Conference on Machine Learning (ICML), PMLR*, 70, 1321–1330, 2017.",
    "onnxruntime": "ONNX Runtime developers. ONNX Runtime: cross-platform, high performance ML inferencing and "
                   "training accelerator. *GitHub repository*, 2026. Available: https://github.com/microsoft/onnxruntime "
                   "[Accessed: 22-Oct-2026].",
    "nvidia_guide": "NVIDIA. Jetson Orin Nano Developer Kit user guide: hardware layout and quick start. "
                    "*NVIDIA Developer Documentation*, 2026. Available: "
                    "https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/latest/ [Accessed: 22-Oct-2026].",
    "ctranslate2": "OpenNMT. CTranslate2: fast inference engine for Transformer models. *GitHub repository*, 2026. "
                   "Available: https://github.com/OpenNMT/CTranslate2 [Accessed: 22-Oct-2026].",
    "wiki_proto": "Wikipedia contributors. Prototype. *Wikipedia, The Free Encyclopedia*, 2026. Available: "
                  "https://en.wikipedia.org/wiki/Prototype [Accessed: 22-Oct-2026].",
    "wiki_vv": "Wikipedia contributors. Verification and validation. *Wikipedia, The Free Encyclopedia*, 2026. "
               "Available: https://en.wikipedia.org/wiki/Verification_and_validation [Accessed: 22-Oct-2026].",
    "nasa": "NASA. *NASA Systems Engineering Handbook*. NASA/SP-2016-6105 Rev2, National Aeronautics and Space "
            "Administration, Washington, DC, 2016.",
}


def cpu_label(name):
    """'Intel(R) Xeon(R) Processor @ 2.80GHz' -> 'Intel Xeon, 2.8 GHz'."""
    name = re.sub(r"\((R|TM)\)|\bProcessor\b|\bCPU\b", "", name)
    m = re.search(r"@\s*([\d.]+)\s*GHz", name)
    base = " ".join(name.split("@")[0].split())
    return f"{base}, {float(m.group(1)):g} GHz" if m else base


def f1(x):
    return f"{x:.1f}"


COST = ("495–665", "$495–$665", "$125–$165")  # Table 6 total with the adapters and controls of Fig. 6


def update_earlier_sections(b):
    """Bring Tables 6 and 8 (Section 6) and their text in line with the results reported in Section 7."""
    r, w, sim = B["recognizer"], B["whisper"], B["simulation"]

    # Table 6: parts that the block diagram (Fig. 6) adds
    t6 = b.table_after_caption("Table 6.")
    b.insert_row(t6, 9, ["DisplayPort-to-HDMI adapter, push button, LED and power switch",
                         "Display connection, controls and power selection (Fig. 6)", "10–25"])
    b.set_cell(t6, 10, 2, f"**{COST[0]}**", expect="485–640")
    b.replace_text("Economic constraints.", "about $485–$640, or about $120–$160 per team member",
                   f"about {COST[1]}, or about {COST[2]} per team member")

    # Table 8: risks after v5, the live test and the first Goal 2 measurements
    t8 = b.table_after_caption("Table 8.")
    b.set_cell(t8, 1, 1, "Accuracy with our own camera and users stays below the ≥ 75% top-1 target. On recorded "
               f"data the target is met: v5 reaches {r['v5_top1']}% top-1 on 11 unseen ASL Citizen signers "
               "(134 words), up from 67.2% for v4 on the 250 Kaggle signs",
               expect="Accuracy on unseen signers")
    b.set_cell(t8, 1, 2, "Moderate", expect="High")
    b.set_cell(t8, 1, 3, "Fine-tuning on ASL Citizen (done, v5); merge signs that are spoken the same, such as HURT "
               "and PAIN; fine-tune on recordings from our own camera; abstain and show five candidates when unsure",
               expect="Smaller service-counter")
    b.set_cell(t8, 2, 1, "Accuracy differs between people: 79% to 89% top-1 across the 11 ASL Citizen test signers "
               "for v5 (46% to 79% across three Kaggle signers for v4); at the threshold chosen for 5% error, the "
               f"weakest v5 signer gets {B['calib']['worst_error']}% error", expect="Accuracy differs widely")
    b.set_cell(t8, 2, 2, "Moderate", expect="High")
    b.set_cell(t8, 5, 1, "The first live test of v5 with a laptop webcam was worse than v4, although v5 is far better "
               "on recorded test signers; the live pipeline (camera, lighting, frame rate or preprocessing) differs "
               "from the training videos", expect="The training data was recorded")
    b.set_cell(t8, 5, 2, "High", expect="Moderate")
    b.set_cell(t8, 5, 3, "Compare the models on saved recordings, also slowed down, to find the cause; body-relative "
               "coordinates (v4, v5); record a test set with the device camera and fine-tune on it",
               expect="Body-relative coordinates")
    b.set_cell(t8, 7, 3, "Contact the NJIT ASL community early; start from the draft list of 134 service-counter words "
               "already used to train v5; record missing signs from many signers or replace them with available "
               "signs; use team recordings only for debugging", expect="Contact the NJIT ASL community")
    b.set_cell(t8, 9, 1, "NLLB-200 may translate short, informal phrases poorly; in a first test of 20 translations, "
               "three began with a stray dash and one Turkish word was misspelled", expect="NLLB-200 may translate")
    b.set_cell(t8, 9, 2, "Moderate", expect="Low")
    b.set_cell(t8, 9, 3, "Check the template phrases with native speakers and store approved translations; remove "
               "stray punctuation; rate a fixed test set", expect="Check the template phrases")
    b.set_cell(t8, 11, 1, "Background noise at a service counter raises Whisper's word error rate, Turkish and "
               "Spanish replies must also be translated into English, and larger models may be too slow; even on "
               f"clean synthetic speech, Whisper small had {w['small_wer_tr']:.1f}% error in Turkish "
               f"({w['small_wer_en']:.0f}% English, {w['small_wer_es']:.1f}% Spanish)", expect="Background noise")
    b.set_cell(t8, 13, 1, "All models may not fit together in 8 GB, or the 1.2 s latency target may be missed; the "
               f"estimates are favourable (about {sim['mem_total_gb']:.1f} GB of 8 GB; {sim['lat_tr_s']:.2f}–"
               f"{sim['lat_es_s']:.2f} s from confirmation to first audio on a 4-core CPU) but not yet measured on "
               "the Jetson", expect="All models may not fit")
    b.set_cell(t8, 13, 2, "Low", expect="Moderate")
    b.replace_text("Each risk was rated", "based on our preliminary experiments with the Google Isolated Sign "
                   "Language Recognition (Kaggle) data and a laptop prototype of the recognizer.",
                   "based on our preliminary experiments with the Google Isolated Sign Language Recognition (Kaggle) "
                   "and ASL Citizen data, a laptop prototype of the recognizer, and first measurements of the "
                   "language and speech models (Section 7.5).")
    b.replace_text("The highest risks are",
                   "The highest risks are recognition accuracy, differences between signers, and landmark extraction "
                   "on the Jetson. The first two are reduced by the main design choice of the project: because the "
                   "device abstains when it is unsure and speaks only after the user confirms, lower accuracy mainly "
                   "makes the conversation slower, since most wrong signs are caught before anything is spoken. The "
                   "third risk will be tested first, as soon as the hardware arrives, so that an alternative can be "
                   "adopted early if needed.",
                   "The highest risks are now the gap between recorded test data and live use with our own camera, "
                   "and landmark extraction on the Jetson. On recorded unseen signers the recognizer already meets "
                   "its targets (Section 7.5), and its remaining errors are reduced by the main design choice of the "
                   "project: because the device abstains when it is unsure and speaks only after the user confirms, "
                   "lower accuracy mainly makes the conversation slower, since most wrong signs are caught before "
                   "anything is spoken. The camera gap is being investigated now, and landmark extraction will be "
                   "tested first, as soon as the hardware arrives, so that an alternative can be adopted early if "
                   "needed.")


def build(b):
    r, n, p, w = B["recognizer"], B["nllb"], B["piper"], B["whisper"]
    sim = B["simulation"]

    b.heading(1, "7. Design Methodology, Prototyping, Validation and Hardware Block Diagram")
    b.body(
        "This section describes how the device is designed, built and tested. Section 7.1 gives the design flow "
        "(Fig. 5), Sections 7.2 and 7.3 explain its blocks, and Section 7.4 shows the resulting hardware as a block "
        "diagram (Fig. 6). Section 7.5 gives the preliminary data and simulations, and Sections 7.6–7.8 describe the "
        "prototypes, their verification and validation, and the assembly of the final prototype.")

    # ---------------------------------------------------------------- 7.1
    b.heading(2, "7.1 Design Flow")
    b.body(
        "Fig. 5 keeps the blocks and links of the flow chart recommended for ECE capstone projects and replaces the "
        "generic components X, Y and Z with our three technical goals. Design starts from the objectives and "
        "specifications of Tables 1 and 3, which are benchmarked against published results, patented systems and "
        "the target hardware {cite:nvidia_specs}. They lead to a design concept that respects the constraints of "
        "Section 6.2 and is checked against business and economic factors. The concept is divided into three "
        "components, designed in parallel by the responsible team members (Table 4), which meet again in "
        "prototyping, testing and integration. Double arrows mark steps that feed back into each other, and the "
        "dashed line we added returns the work to the design concept when a test misses its target. The order of "
        "the work is driven by risk: the highest risks in Table 8 are tested first, with the cheapest prototype that "
        "can answer the question, so recognition was prototyped first on a laptop, and landmark extraction on the "
        "Jetson will be the first test once the hardware arrives.")
    b.figure(os.path.join(FIG, "fig_design_flow.png"), 6.3,
             "Design flow chart of the project, based on the flow chart recommended for ECE capstone senior design "
             "projects. Components X, Y and Z are the three technical goals of Section 4, and the italic line at the "
             "bottom of each gives its status in October 2026. The dashed feedback line was added to the "
             "recommended chart.")

    # ---------------------------------------------------------------- 7.2
    b.heading(2, "7.2 Design Objectives, Benchmarking and Design Concept")
    b.body(
        "**Design objectives, requirements and specifications.** The objectives come from the problem statement "
        "in Section 3.2 and from the needs Deaf users reported in surveys {ref:1}, {ref:16}. They are stated as "
        "measurable targets in Tables 1 and 3 and as constraints in Section 6.2, and in Section 7.7 every "
        "requirement receives an identifier, a verification method and a pass criterion (Table 16), as IEEE 1012 "
        "requires {ref:26}.")
    b.body(
        "**Benchmarking.** Table 9 lists the benchmarks the design is compared with. The ASL Citizen baseline "
        "{ref:2} set the accuracy target: 75% top-1 accuracy is above the best published result on unseen signers, "
        "but for a much smaller vocabulary than the 2,731 signs of the full dataset. The Kaggle first-place "
        "solution {ref:7} became the starting architecture of our recognizer, the patented systems of Table 2 show "
        "what the design must not copy, and the Jetson Orin Nano sets the memory and power budget.")
    b.table("Benchmarks used in the design and the current position of the project.",
            [1900, 2500, 1960, 3000],
            ["Benchmark", "What it represents", "Reference value", "Our design or result"],
            [["ASL Citizen baseline {ref:2}", "Best published isolated-sign accuracy on signers not seen in training",
              "63.1% top-1 on all 2,731 signs",
              f"v5: {f1(r['v5_top1'])}% top-1 on a 134-word subset (not directly comparable: smaller vocabulary)"],
             ["Kaggle first-place solution {ref:7}", "State-of-the-art landmark model and training recipe",
              "1D-CNN + transformer on 250 signs", "Recipe adopted in v3: +4.1 points top-1 over our v2 on the same "
              "test signers"],
             ["Sign-Speak patent {ref:19}", "Closest existing system: one camera, menu of three candidates",
              "Recognition on a remote server", "Same candidate idea with five candidates, fully offline"],
             ["SignAll {ref:17}, Avodah {ref:18}", "Commercial and patented multi-sensor systems",
              "Several cameras or a depth sensor", "One ordinary RGB camera"],
             ["Jetson Orin Nano {cite:nvidia_specs}", "Capacity of the target platform",
              "8 GB shared memory, 1024 CUDA cores, 7–25 W", f"All models estimated at {f1(sim['mem_total_gb'])} GB "
              "(Fig. 9(c))"]])
    b.body(
        "**Design concept.** The concept is the chain shown in Fig. 2: one RGB camera, landmarks instead of video, "
        "recognition of single signs with a calibrated confidence, a confirmation screen, and offline translation "
        "and speech. Table 10 lists the main decisions, the options considered and the evidence for each choice.")
    b.table("Main design decisions and the alternatives considered.",
            [1500, 2350, 2110, 3400],
            ["Decision", "Options considered", "Chosen", "Reason and evidence"],
            [["Input sensing", "Sensor gloves; depth camera; several cameras; one RGB camera", "One RGB camera",
              "Nothing to wear and lowest cost; 69% of surveyed Deaf users were comfortable with a stand-alone "
              "system, 38% with wearables {ref:1}"],
             ["Model input", "Video frames; body and hand landmarks", "94 of the 543 MediaPipe landmarks {ref:6}",
              f"Small and fast model ({f1(r['params_M'] * 1.0)} M parameters, {f1(r['ort_ms_1t'])} ms per sign on "
              "one CPU core); the Kaggle training data shrank from 56 GB to 2.02 GB"],
             ["Recognition task", "Continuous translation; isolated signs from a fixed vocabulary",
              "Isolated signs, rest pose between signs",
              "Continuous translation still needs large models and data {ref:4}, {ref:5}; isolated signs can be "
              "tested one by one and give a confidence for each"],
             ["Handling uncertainty", "Always speak the top sign; abstain and confirm",
              "Calibrated threshold, five candidates, confirmation before speech",
              f"Selective prediction {{ref:14}}; v5 accepts {f1(B['calib']['coverage'])}% of signs at "
              f"{f1(B['calib']['error'])}% error"],
             ["Where processing runs", "Cloud server; on the device", "On the device, fully offline",
              "No video leaves the device and no network is needed; the main difference from Sign-Speak {ref:19}"],
             ["Processing platform", "Jetson Orin Nano; Raspberry Pi 5; laptop; cloud", "Jetson Orin Nano",
              "Highest score in the weighted decision matrix (Table 11)"],
             ["Signs to sentence", "Rules only; large language model; templates with a small model as fallback",
              "Templates + small language model",
              "Templates are fast and predictable for frequent phrases; the model covers the rest; every sentence "
              "is confirmed by the user"],
             ["Translation and speech", "Cloud services; offline open models", "NLLB-200, Piper, Whisper",
              "Run offline in all three languages; first timings in Table 13"]],
            bold_first_col=True)
    b.body(
        "The processing platform was chosen with a weighted decision matrix, a method from the course textbook "
        "{cite:hyman}: each option was scored from 1 (poor) to 5 (excellent) on six criteria weighted by the "
        "requirements (Table 11). The scores are the team's judgment, based on published specifications and our "
        "own measurements (Section 7.5). The Jetson Orin Nano scores highest because it alone combines a graphics "
        "processor for the larger models with a small, low-power module. A Raspberry Pi 5 is cheaper but has no "
        "usable graphics processor for translation and speech recognition, and a laptop is larger, more expensive "
        "and not a realistic basis for a product.")
    crit = [("Runs all models in real time", 0.30, [4, 2, 5, 5]),
            ("Privacy and offline operation", 0.20, [5, 5, 5, 1]),
            ("Cost", 0.15, [4, 5, 2, 3]),
            ("Size and power", 0.15, [4, 5, 2, 3]),
            ("Software support (CUDA, TensorRT, ONNX)", 0.10, [5, 3, 5, 4]),
            ("Path to a product", 0.10, [4, 4, 2, 2])]
    totals = [sum(c[1] * c[2][i] for c in crit) for i in range(4)]
    rows = [[c[0], f"{c[1]:.2f}"] + [str(s) for s in c[2]] for c in crit]
    rows.append(["Weighted score (out of 5)", "1.00"] + [f"{t:.2f}" for t in totals])
    b.table("Weighted decision matrix for the processing platform (scores from 1 = poor to 5 = excellent).",
            [3060, 900, 1350, 1350, 1350, 1350],
            ["Criterion", "Weight", "Jetson Orin Nano", "Raspberry Pi 5", "Laptop with GPU", "Cloud server*"],
            rows, center_cols=(1, 2, 3, 4, 5), total_row=True)
    b.body("*Fails the offline requirement; shown for comparison only.", indent=False)
    b.body(
        f"**Business and economic perspectives.** The prototype costs about {COST[1]} in parts (Table 6) and has no "
        "per-use or cloud fees, far below the cost of repeated interpreter services {ref:1}. Its parts are standard "
        "and replaceable, and because ASL Citizen and NLLB-200 may be used only for non-commercial purposes "
        "(Section 6.2), translation is kept behind a narrow interface so that a commercially licensed model could "
        "replace NLLB-200 later. Section 9 discusses the path to a product.")

    # ---------------------------------------------------------------- 7.3
    b.heading(2, "7.3 Component Design")
    b.body(
        "The concept is divided into three components, one per technical goal (Fig. 5), which exchange data through "
        "interfaces agreed at the start so that each can be tested with saved sample data. The recognizer writes "
        "one line of JavaScript Object Notation (JSON) per stretch of signing, with the five most likely signs, "
        "their probabilities, times and an abstain flag; the confirmed English sentence and the chosen language are "
        "then passed to translation and speech.")
    b.body(
        "**Component X: sign recognition (Goal 1).** MediaPipe Holistic {ref:6} converts each camera frame into "
        "landmarks, of which the recognizer keeps 94 (lips, both hands and upper body), converted to body "
        "coordinates and, for each hand, to coordinates relative to its wrist. A sign starts when a hand rises above "
        "a rest line and ends when it is lowered; signs made without lowering the hands are split where the hands "
        "slow down. The classifier is a one-dimensional convolutional network with a transformer, following the "
        f"Kaggle first-place solution {{ref:7}}, with {r['params_M']:.2f} million parameters. Its scores are "
        "calibrated by temperature scaling {cite:guo} on held-out signers, and a threshold on the calibrated "
        "confidence decides whether a sign is accepted or its five most likely labels are shown.")
    b.body(
        "**Component Y: language and speech (Goal 2).** The sentence builder turns accepted signs into English with "
        "templates for frequent phrases and a small language model for other sequences, and only a sentence the "
        "user confirms continues. To keep within the 1.2 s budget, translation with NLLB-200 {ref:11} is skipped "
        "for English, template phrases are translated and synthesized in advance, and Piper {ref:12} starts "
        "speaking before the whole sentence is synthesized. Whisper {ref:13} transcribes the reply and translates "
        "Turkish or Spanish into English in one step; the microphone is muted while the device speaks.")
    b.body(
        "**Component Z: embedded platform (Goal 3).** The Jetson Orin Nano developer kit with the peripherals of "
        "Fig. 6 must hold all models in one 8 GB memory. The models are exported to the Open Neural Network "
        "Exchange (ONNX) format and run with ONNX Runtime {cite:onnxruntime} or TensorRT at reduced precision, "
        "Whisper is loaded only while the hearing person speaks if memory runs short, and the power mode "
        "(7–25 W {cite:nvidia_specs}) is chosen from measurements. The enclosure faces the camera and screen toward "
        "the Deaf user and the speaker and microphone toward the hearing person, with room for airflow.")

    # ---------------------------------------------------------------- 7.4
    b.heading(2, "7.4 Hardware Block Diagram")
    b.body(
        "Fig. 6 is the hardware block diagram of the device. The blocks are its principal parts, grouped by the "
        "side of the counter they face; solid lines carry data in the direction of the arrow and dashed lines carry "
        "power. All processing happens on the Jetson Orin Nano; every other block is an input, an output, storage "
        "or the power supply. Table 12 gives the part, connection, function and estimated power of each block.")
    b.figure(os.path.join(FIG, "fig_hw_block_diagram.png"), 6.0,
             "Hardware block diagram. Light-emitting diode (LED), solid-state drive (SSD); interfaces as documented "
             "for the developer kit {cite:nvidia_guide}. The Wi-Fi card is removed and Ethernet is unplugged, so the "
             "device has no network connection in use.")
    b.body(
        "The connections follow from the developer kit's carrier board {cite:nvidia_guide}. Its only video output "
        "is DisplayPort, so the touchscreen uses a DisplayPort-to-HDMI adapter and the Universal Serial Bus (USB) "
        "for touch. The camera, microphone and speaker use the USB 3.2 ports, which also supply 5 V power. A push "
        "button (backup sign boundary) and an LED that is lit whenever the camera or microphone is on use "
        "general-purpose input/output (GPIO) pins, and the software is stored on a 256 GB NVMe SSD, because the kit "
        "has no storage of its own. The Wi-Fi card is removed and Ethernet stays unplugged, which makes the offline "
        "requirement a physical property that can be checked by inspection (Section 7.7). Power comes from the "
        "kit's 19 V adapter or an optional battery pack; at the estimated 20 W in normal use (Table 12), a 100 Wh "
        "battery would last about 4.5 h, assuming 90% conversion efficiency.")
    b.table("Hardware blocks, connections and estimated power (power figures are estimates to be measured).",
            [1450, 2250, 1750, 2510, 1400],
            ["Block", "Proposed part", "Connection", "Function", "Power (W)"],
            [["Processing", "Jetson Orin Nano 8 GB developer kit", "—",
              "Runs all models: 6-core Arm CPU, 1024-core GPU, 8 GB shared memory {cite:nvidia_specs}",
              "7–25 (power mode)"],
             ["Camera", "USB RGB camera, 1080p, 30 frames/s", "USB 3.2", "Video of the signer for landmark "
              "extraction", "≈ 1–1.5"],
             ["Touchscreen", "7-inch HDMI touchscreen", "DisplayPort → HDMI; USB for touch",
              "Shows the sentence, candidates and reply; language selection", "≈ 3–4"],
             ["Button and LED", "Push button; LED with resistor", "GPIO, 40-pin header",
              "Backup sign boundary; recording indicator", "< 0.1"],
             ["Microphone", "USB directional microphone", "USB 3.2", "Records the hearing person's reply", "< 0.5"],
             ["Speaker", "USB-powered speaker", "USB 3.2", "Plays the spoken sentence", "≈ 1–5"],
             ["Storage", "256 GB NVMe SSD", "M.2 Key-M, PCIe 3.0", "Operating system, models and voices",
              "≈ 1–3.5"],
             ["Power", "19 V adapter (in the kit); optional 19 V battery pack, ≈ 100 Wh", "DC jack via a switch",
              "Supplies the kit, which powers the USB devices", "—"],
             ["Not used", "Wi-Fi card; Ethernet", "M.2 Key-E; RJ45", "Removed or unplugged for offline use", "0"],
             ["Total", "", "", "Normal use / peak", "≈ 20 / 40"]],
            bold_first_col=True, total_row=True)

    # ---------------------------------------------------------------- 7.5
    b.heading(2, "7.5 Preliminary Data and Simulations")
    b.body(
        "Most preliminary data come from Goal 1, which already has a working laptop prototype (P1). We also "
        "measured the computing cost of the recognizer and the timing of the language and speech models, and "
        "simulated corrections and the memory budget. All accuracy numbers are for people never seen in training.")
    b.body(
        "**Recognition accuracy.** Fig. 7(a) shows the five versions of the recognizer. Versions v1–v4 were "
        "trained on the Kaggle data (250 signs, 21 signers) and tested on three unseen signers; they added more "
        "augmentation (v2), the Kaggle first-place recipe (v3), and body coordinates with hand-shape features (v4). "
        f"v4 reached {f1(r['v4_top1'])}% top-1 accuracy, short of the 75% target. v5 is v4 fine-tuned on a "
        "134-word service-counter vocabulary of ASL Citizen and tested on its 11 Deaf test signers; it reaches "
        f"{f1(r['v5_top1'])}% top-1, above the target of Table 3 (the same model trained from random weights "
        f"reached {f1(r['scratch_top1'])}%). Fig. 7(b) shows that the spread between signers shrank from 46–79% "
        "(v4) to 79–89% (v5). The most frequent remaining confusions are signs that look or mean nearly the same, "
        "such as HURT and PAIN or COST and PRICE; such pairs will be merged into one spoken word.")
    b.figure(os.path.join(FIG, "fig_prelim_results.png"), 6.3,
             "Preliminary recognition results on signers never seen in training. (a) Top-1 accuracy of the five "
             "recognizer versions; v1–v4 were trained and tested on the Kaggle data (250 signs), and v5 was "
             "fine-tuned and tested on ASL Citizen (134 words). (b) Top-1 accuracy for each test signer; the "
             "horizontal bars are the means.")
    cal = B["calib"]
    b.body(
        "**Calibration and abstention.** Fig. 8 shows how well the confidence of v5 matches its accuracy. "
        f"Temperature scaling with T = {cal['T']} lowers the expected calibration error from {f1(cal['ece_raw'])}% "
        f"to {f1(cal['ece_scaled'])}%. With a threshold of {cal['threshold']}, chosen on the validation signers for "
        f"a 5% error, the device accepts {f1(cal['coverage'])}% of the test signs, {f1(cal['error'])}% of which are "
        "wrong; for the other signs it shows a list of candidates. For the weakest signer, however, the same "
        f"threshold gives {f1(cal['worst_error'])}% error, so the threshold will be re-validated with our own "
        "camera and many signers (Section 7.7).")
    b.figure(os.path.join(FIG, "fig_calib_v5.png"), 6.0,
             "Calibration of the v5 recognizer on the 11 ASL Citizen test signers (134 words). (a) Reliability "
             "diagram: accuracy against confidence before (raw) and after temperature scaling; the diagonal is "
             "perfect calibration. (b) Risk–coverage curve: error among the signs the device answers against the "
             f"share of signs it answers. The chosen operating point answers {f1(cal['coverage'])}% of signs at "
             f"{f1(cal['error'])}% error.")
    b.body(
        "**Live tests and computing cost.** P1 runs at about 20 frames per second on a laptop, and splitting signs "
        "made without lowering the hands worked in three test recordings of one signer. The first live test of v5 "
        "was worse than v4, which points to a difference between the live pipeline and the training videos; it is "
        "being investigated, and recordings from our own camera are therefore part of the accuracy requirement "
        f"(Table 16). The v5 recognizer has {r['params_M']:.2f} million parameters ({f1(r['fp32_MB'])} MB) and "
        f"runs in {f1(r['ort_ms_1t'])} ms per sign on one processor core with ONNX Runtime {{cite:onnxruntime}}, a "
        "negligible part of the time and memory budget.")
    tr_fp, tr_i8, es_fp, es_i8 = n["tr_fp32_s"], n["tr_int8_s"], n["es_fp32_s"], n["es_int8_s"]
    b.body(
        "**Timing of the language and speech models.** Table 13 gives first measurements on a "
        f"{B['cpu_threads']}-core cloud processor ({cpu_label(B['cpu'])}) with ten typical service-counter "
        "sentences. Converting NLLB-200 to 8-bit integers with CTranslate2 {cite:ctranslate2} cut the median "
        f"translation time from {tr_fp:.2f} s to {tr_i8:.2f} s (Turkish) and from {es_fp:.2f} s to {es_i8:.2f} s "
        f"(Spanish), and Piper produced the first audio within {p['first_max_s']:.2f} s. From confirmation to the "
        f"first audio the median was therefore {sim['lat_tr_s']:.2f} s for Turkish and {sim['lat_es_s']:.2f} s for "
        "Spanish (Fig. 9(b)), within the 1.2 s budget without the graphics processor. Whisper small transcribed the "
        f"synthesized replies with a word error rate of {w['small_wer_en']:.0f}% in English, "
        f"{w['small_wer_es']:.1f}% in Spanish and {w['small_wer_tr']:.1f}% in Turkish, so the Turkish reply "
        "channel is the weakest link so far and will be tested with real voices and background noise. Three of 20 "
        "translations began with a stray dash, which supports storing translations of template phrases checked by "
        "native speakers (Table 8).")
    b.table(f"First timing and size measurements on a {B['cpu_threads']}-core cloud processor (median over ten "
            "service-counter sentences; not yet on the Jetson).",
            [2500, 2860, 1900, 2100],
            ["Model", "Task", "Size", "Time (median)"],
            B["table13"], bold_first_col=False)
    b.body(
        "**Corrections and memory.** Fig. 9(a) uses the measured acceptance and error rates of each v5 test signer "
        "to estimate how often a sentence needs a correction. For a three-sign sentence, the average signer would "
        f"need no correction {sim['p3_none_avg']:.0f}% of the time and {sim['e3_avg']:.1f} corrections on average "
        f"(the weakest signer {sim['e3_worst']:.1f}), so a correction must be a single tap on a candidate. Fig. 9(c) "
        "adds up the memory the device needs: measured model sizes plus assumed allowances for the operating system "
        f"(2.0 GB) and other parts give about {f1(sim['mem_total_gb'])} GB, leaving about "
        f"{f1(8 - sim['mem_total_gb'])} GB of the 8 GB free, to be checked on the Jetson (requirement R10 in "
        "Table 16).")
    b.figure(os.path.join(FIG, "fig_simulations.png"), 5.6,
             "Simulations and estimates based on measured data. (a) Expected corrections per sentence from the "
             "measured acceptance and error rates of the v5 test signers (mean signer and weakest signer). (b) "
             "Median time from confirmation to the first audio on a cloud processor, against the 1.2 s budget. (c) "
             "Memory budget of all models on the 8 GB Jetson Orin Nano; hatched parts are assumed allowances.")

    # ---------------------------------------------------------------- 7.6
    b.heading(2, "7.6 Prototyping Plan")
    b.body(
        "A prototype is an early version of a product, built to test a concept before the final version is made, "
        "and prototypes are grouped into categories by what they represent: function, appearance or the user's "
        "experience {cite:wiki_proto}. We plan five prototypes, each in a different category and ordered by the "
        "risks of Table 8 (Table 14). P1, a *proof-of-principle* prototype, tests key functions without the rest: "
        "the laptop recognizer, already built. P2, a *user-experience* prototype, is a paper and then clickable "
        "confirmation screen tested with Deaf users, with a team member playing the sentence builder and voice "
        "(*Wizard of Oz*). P3, a *functional bench* prototype, is electrically but not physically like the final "
        "device: the Jetson kit with its peripherals on the bench. P4, a *visual (form-study)* prototype, is an "
        "enclosure without electronics, first in cardboard and then 3D-printed. P5, the *working prototype*, "
        "combines P3 and P4 with all software, first as an alpha version (English, template sentences) and then a "
        "feature-complete beta version {cite:wiki_proto}.")
    b.table("Prototypes of the project and their categories.",
            [700, 1850, 2300, 2810, 1700],
            ["No.", "Category", "What is built", "Questions it answers", "Status (Oct. 2026)"],
            [["P1", "Proof of principle (technology demonstrator)",
              "Laptop and webcam: landmarks, segmentation, recognizer, top-3 display",
              "Can one RGB camera and a landmark model recognize signs live?", "Built; v5 at 86.6% top-1 on "
              "unseen signers"],
             ["P2", "User experience: paper and Wizard of Oz",
              "Printed, then clickable, confirmation screen; a team member plays the sentence builder and voice",
              "Do Deaf users understand the screen? How fast can they correct a sentence?",
              "Planned with the NJIT ASL community"],
             ["P3", "Functional bench (breadboard-style)", "Jetson developer kit with USB peripherals, no enclosure",
              "Frame rate, memory, latency and power on the real hardware", "After the purchase"],
             ["P4", "Visual and form study", "Cardboard, then 3D-printed, enclosure without electronics",
              "Screen angle, camera view, speaker and microphone direction, ventilation", "Planned"],
             ["P5", "Working prototype (alpha, then beta)", "P3 electronics in the P4 enclosure with all software",
              "Does the device meet Table 16, and do Deaf users find it useful?", "ECE 416"]],
            bold_first_col=True)
    b.body(
        "Each prototype ends with a review against Tables 3 and 8; a missed target sends the work back to the "
        "design concept (the dashed line in Fig. 5).")

    # ---------------------------------------------------------------- 7.7
    b.heading(2, "7.7 Verification and Validation")
    b.body(
        "Verification asks whether the device is built right, that is, whether it meets its specifications; "
        "validation asks whether the right device is built, that is, whether it meets the needs of its users "
        "{cite:wiki_vv}. Both are needed: a recognizer can meet its target on a dataset and still fail at a real "
        "counter, as the first live test of v5 showed. Our plan follows IEEE 1012 {ref:26} and the V-model of "
        "Fig. 10, in which each design level is checked by the test level opposite it.")
    b.figure(os.path.join(FIG, "fig_vmodel.png"), 6.0,
             "V-model of verification and validation. Each design level (left) is verified or validated by the "
             "test level opposite it (right); the prototypes used at each level are named between them. P2 "
             "validates the user interface early, before P5 exists.")
    b.body(
        "**Verification methods.** Each requirement is verified by *test* (a measurement under controlled "
        "conditions), *analysis* (a calculation or simulation), *inspection* (an examination of the design, code or "
        "device) or *demonstration* (showing that a function works) {cite:nasa}. The verification matrix, "
        "Table 16, gives each requirement its method, pass criterion and preliminary result.")
    b.body(
        "**Validation and qualification categories.** Table 15 lists the categories {cite:wiki_vv} and how each "
        "applies. Most results so far are *retrospective* (recorded datasets); before any result is reported, the "
        "protocol, criteria and threshold are fixed in advance and the test data used once (*prospective*), and "
        "every retraining, threshold change or new camera triggers *re-validation*. For the hardware, design, "
        "installation, operational and performance qualification check the purchased parts, the setup, each "
        "function within its limits, and real use.")
    b.table("Validation and qualification categories and how the project applies them.",
            [1900, 2900, 3160, 1400],
            ["Category", "Meaning", "Application in this project", "When"],
            [["Validation", "", "", ""],
             ["Retrospective", "Checking against existing, recorded data",
              "Recognizer tested on Kaggle and ASL Citizen signers never seen in training (Figs. 7, 8)",
              "Done for v1–v5"],
             ["Prospective", "Done before release, with criteria fixed in advance",
              "Protocol, pass criteria and threshold fixed on validation signers before the test set is opened; "
              "test set used once", "Before every reported result"],
             ["Partial", "A limited test of the most important effects, e.g. a pilot",
              "Pilot checks such as fluent splitting on three recordings and first live tests; not reported as "
              "results", "Ongoing"],
             ["Concurrent", "Done during normal operation",
              "The device logs times, confidences and corrections (never video or audio) during sessions with "
              "Deaf signers", "P5 sessions"],
             ["Cross-validation", "Confirming a result with independent data or a second method",
              "Same model on Kaggle and ASL Citizen; pretrained against trained from scratch; our own camera "
              "recordings as a third data set", "Done; own data planned"],
             ["Re-validation", "Repeated after a change, repair or move",
              "Regression tests after retraining, a vocabulary, threshold or software change, or a new camera",
              "After every change"],
             ["Qualification", "", "", ""],
             ["Design (DQ)", "Purchased equipment meets the written specification",
              "Jetson, camera, display, microphone and speaker checked against Tables 6 and 12", "Before purchase"],
             ["Installation (IQ)", "The equipment is installed and configured correctly",
              "Operating system version, model checksums, Wi-Fi card removed, networking off", "P3 and P5"],
             ["Operational (OQ)", "Every function works within its operating limits",
              "Frame rate, latency, memory, temperature and power in each power mode", "P3 and P5"],
             ["Performance (PQ)", "The system performs under real conditions",
              "Mock service counter with Deaf signers, background noise and different lighting", "P5"]],
            group_rows=(0, 7), bold_first_col=False)
    b.body(
        "**Validation with Deaf ASL users.** The final validation uses P5 at a mock service counter. Deaf and fluent "
        "ASL signers from the NJIT community (target: at least five, depending on recruitment and IRB review) will "
        "complete scripted tasks with a hearing staff member, such as asking a price. We will measure task "
        "completion, time per sentence, corrections and the accuracy of the spoken sentences, and ask in a short "
        "questionnaire whether they would use the device.")
    b.table("Verification matrix (T = test, A = analysis, I = inspection, D = demonstration).",
            [560, 2280, 900, 2720, 2900],
            ["ID", "Requirement", "Method", "Pass criterion", "Preliminary result (Oct. 2026)"],
            [["R1", "Top-1 accuracy on unseen signers", "T", "≥ 75% on the ASL Citizen test split and on "
              "recordings from our own test users", f"{f1(r['v5_top1'])}% on ASL Citizen (11 signers); own "
              "recordings pending"],
             ["R2", "Accuracy reported for each signer", "I", "Every test signer listed", "79.3–88.9% (Fig. 7(b))"],
             ["R3", "Accuracy of accepted signs", "A", "Risk–coverage curve and operating point reported",
              f"{f1(cal['coverage'])}% accepted at {f1(cal['error'])}% error (Fig. 8)"],
             ["R4", "Vocabulary of 100–250 signs", "I", "Final list reviewed with Deaf ASL users",
              "Draft list of 134 words; review pending"],
             ["R5", "Nothing spoken without confirmation", "T, I",
              "No speech without a confirmation event in any test log; code review", "Planned (P2, P5)"],
             ["R6", "Latency from confirmation to speech", "T", "< 1.2 s for every test sentence",
              f"{sim['lat_tr_s']:.2f} s (TR) and {sim['lat_es_s']:.2f} s (ES) median on a CPU; Jetson pending"],
             ["R7", "Turkish and Spanish output quality", "T", "Rated acceptable by native speakers",
              "Sample translations produced; rating pending"],
             ["R8", "Reply shown as readable English", "T", "Word error rate reported per language",
              f"{w['small_wer_en']:.0f}% / {w['small_wer_tr']:.1f}% / {w['small_wer_es']:.1f}% (EN / TR / ES) on "
              "synthetic speech; real voices pending"],
             ["R9", "Frame rate on the Jetson", "T", "≥ 15 frames/s for landmarks and recognition",
              "About 20 frames/s on a laptop; Jetson pending"],
             ["R10", "All models within 8 GB", "A, T", "Estimate, then measured peak use below 8 GB",
              f"Estimate {f1(sim['mem_total_gb'])} GB (Fig. 9(c))"],
             ["R11", "Fully offline operation", "D, I", "Full conversation with Wi-Fi removed and networking off",
              "Planned (IQ)"],
             ["R12", "No video or audio stored or sent", "I, T",
              "No media files written and no network traffic during a session", "Planned (IQ, OQ)"],
             ["R13", "Power draw measured", "T", "Idle and active power in each power mode", "Planned (P3)"],
             ["R14", "Safe surface temperature", "T", "Enclosure within the touch-temperature limits of ANSI/UL "
              "62368-1 {ref:28} after 1 h at full load", "Planned (P5)"]],
            bold_first_col=True, center_cols=(2,))

    # ---------------------------------------------------------------- 7.8
    b.heading(2, "7.8 Prototype Assembly and Integration")
    b.body(
        "The final prototype is assembled step by step, so that a problem can always be traced to the last part "
        "added. The Jetson is first set up and checked (installation qualification), and landmark extraction is "
        "tested on it first, because it is the highest Goal 3 risk in Table 8. The recognizer, the sentence builder "
        "and touchscreen, translation and speech, and the reply channel are then added in turn, and the frame rate, "
        "memory use and latency are measured after each addition. Finally the electronics are mounted in the P4 "
        "enclosure with strain relief and vents (Section 6.1), and the complete device, P5, is verified against "
        "Table 16 and validated with Deaf ASL users in ECE 416.")
