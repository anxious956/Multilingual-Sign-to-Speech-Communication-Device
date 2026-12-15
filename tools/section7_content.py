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


COST = ("495–665", "$495–$665", "$125–$165")  # Table 6 total with the adapters and controls of the block diagram


def update_earlier_sections(b):
    """Bring Tables 6 and 8 (Section 6) and their text in line with the results reported in Section 7."""
    r, w, sim = B["recognizer"], B["whisper"], B["simulation"]

    # Table 6: parts that the block diagram (block diagram) adds
    t6 = b.table_after_caption("Table 6.")
    b.insert_row(t6, 9, ["DisplayPort-to-High-Definition Multimedia Interface (HDMI) adapter, push button, "
                          "light-emitting diode (LED) and power switch",
                         "Display connection, controls and power selection (Fig. {fig:block})", "10–25"])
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
    sim, cal = B["simulation"], B["calib"]

    b.heading(1, "7. Design Methodology, Prototyping, Validation and Hardware Block Diagram")

    # ---------------------------------------------------------------- 7.1
    b.heading(2, "7.1 Design Flow")
    b.body(
        "Fig. {fig:flow} follows the flow chart recommended for ECE capstone projects, with the generic components "
        "X, Y and Z replaced by our three technical goals. The objectives and specifications of Tables 1 and 3 are "
        "benchmarked against published results, patented systems and the target hardware {cite:nvidia_specs}, and "
        "lead to a design concept that respects the constraints of Section 6.2. The three components are designed in "
        "parallel by their leads (Table 4) and meet again in prototyping, testing and integration; the dashed line "
        "we added returns the work to the concept when a test misses its target. The highest risks in Table 8 are "
        "tested first, with the cheapest prototype that can answer the question.")
    b.figure(os.path.join(FIG, "fig_design_flow.png"), 5.6,
             "Design flow chart of the project, based on the flow chart recommended for ECE capstone senior design "
             "projects. Components X, Y and Z are the three technical goals of Section 4; the italic line in each "
             "gives its status. The dashed feedback line was added to the recommended chart.", key="flow")

    # ---------------------------------------------------------------- 7.2
    b.heading(2, "7.2 Design Objectives, Benchmarking and Design Concept")
    b.body(
        "**Objectives and benchmarking.** The objectives come from the problem statement (Section 3.2) and the needs "
        "Deaf users reported {ref:1}, {ref:16}; they are the measurable targets of Tables 1 and 3, and each receives "
        "a verification method and pass criterion in Section 7.7, as IEEE 1012 requires {ref:26}. Four benchmarks "
        "shaped them. The ASL Citizen baseline reaches 63.1% top-1 accuracy on unseen signers over all 2,731 signs "
        "{ref:2}, which sets a realistic target of 75% for our smaller vocabulary; the Kaggle first-place solution "
        "{ref:7} became the starting architecture of our recognizer; the patented systems of Table 2 show what the "
        "design must not copy; and the Jetson Orin Nano (8 GB shared memory, 7–25 W {cite:nvidia_specs}) sets the "
        "memory and power budget.")
    b.body(
        "**Design concept.** The concept is the chain of Fig. 2: one RGB camera, landmarks instead of video, "
        "recognition of single signs with a calibrated confidence, a confirmation screen, and offline translation and "
        "speech. One camera needs nothing worn, and 69% of surveyed Deaf users accepted a stand-alone device {ref:1}; "
        "isolated signs, unlike continuous translation {ref:4}, {ref:5}, can be tested one by one and give a "
        "confidence for each. The platform was chosen with a weighted decision matrix from the course textbook "
        f"{{cite:hyman}} (Table {{tab:matrix}}): the Jetson Orin Nano alone combines a graphics processor for the "
        "larger models with a small, low-power module, while a Raspberry Pi 5 lacks a usable graphics processor and a "
        "laptop is too large and expensive for a product.")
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
            rows, center_cols=(1, 2, 3, 4, 5), total_row=True, key="matrix")
    b.body("*Fails the offline requirement; shown for comparison only.", indent=False)
    b.body(
        f"**Business and economic perspectives.** The prototype costs about {COST[1]} in parts (Table 6) and has no "
        "per-use or cloud fees. Because ASL Citizen and NLLB-200 may be used only for non-commercial purposes "
        "(Section 6.2), translation sits behind a narrow interface so that a licensed model can replace it later; "
        "Section 9 discusses the path to a product.")

    # ---------------------------------------------------------------- 7.3
    b.heading(2, "7.3 Component Design")
    b.body(
        "**Component X: sign recognition (Goal 1).** MediaPipe Holistic {ref:6} turns each frame into landmarks, of "
        "which 94 (lips, hands, upper body) are kept in body- and wrist-relative coordinates. A sign starts when a "
        "hand rises above a rest line and ends when it is lowered. The classifier, a one-dimensional convolutional "
        f"network with a transformer after the Kaggle first-place solution {{ref:7}}, has {r['params_M']:.2f} million "
        "parameters; its scores are calibrated by temperature scaling {cite:guo}, and a threshold decides whether a "
        "sign is accepted or its five most likely labels are shown.")
    b.body(
        "**Component Y: language and speech (Goal 2).** Templates and a small language model turn accepted signs "
        "into an English sentence, and only a confirmed sentence continues. NLLB-200 {ref:11} translates it, Piper "
        "{ref:12} starts speaking before the whole sentence is synthesized, and template phrases are prepared in "
        "advance to stay within 1.2 s. Whisper {ref:13} transcribes the reply and translates Turkish or Spanish into "
        "English; the microphone is muted while the device speaks.")
    b.body(
        "**Component Z: embedded platform (Goal 3).** All models must share the Jetson's 8 GB. They run with ONNX "
        "Runtime {cite:onnxruntime} or TensorRT at reduced precision, Whisper is loaded only while the hearing person "
        "speaks if memory runs short, and the power mode is chosen from measurements. The enclosure faces the camera "
        "and screen toward the Deaf user and the speaker and microphone toward the hearing person.")

    # ---------------------------------------------------------------- 7.4
    b.heading(2, "7.4 Hardware Block Diagram")
    b.body(
        "Fig. {fig:block} shows the principal parts, grouped by the side of the counter they face; solid lines carry "
        "data and dashed lines power. All processing runs on the Jetson; the touchscreen is driven through a "
        "DisplayPort-to-HDMI adapter, the camera, microphone and speaker use USB 3.2, a push button and a recording "
        "LED use general-purpose input/output (GPIO) pins, and the software sits on a 256 GB NVMe SSD {cite:nvidia_guide}. The Wi-Fi card is "
        "removed and Ethernet unplugged, so offline operation can be checked by inspection. The estimated draw is "
        "about 20 W in normal use and 40 W at peak, so an optional 100 Wh battery would last about 4.5 h.")
    b.figure(os.path.join(FIG, "fig_hw_block_diagram.png"), 5.6,
             "Hardware block diagram. Light-emitting diode (LED), solid-state drive (SSD); interfaces as documented "
             "for the developer kit {cite:nvidia_guide}. The Wi-Fi card is removed and Ethernet is unplugged.",
             key="block")

    # ---------------------------------------------------------------- 7.5
    b.heading(2, "7.5 Preliminary Data and Simulations")
    b.body(
        f"**Recognition accuracy.** Fig. {{fig:results}}(a) shows the five recognizer versions, all tested on people "
        "never seen in training. v1–v4 were trained on the Kaggle data (250 signs) and added augmentation, the "
        f"Kaggle first-place recipe and hand-shape features; v4 reached {f1(r['v4_top1'])}%, short of the 75% target. "
        "v5 is v4 fine-tuned on a 134-word service-counter vocabulary of ASL Citizen and reaches "
        f"{f1(r['v5_top1'])}% on its 11 Deaf test signers (from scratch: {f1(r['scratch_top1'])}%), and the spread "
        "between signers shrank from 46–79% to 79–89% (Fig. {fig:results}(b)). P1 runs at about 20 frames/s on a "
        f"laptop, and the recognizer needs only {f1(r['ort_ms_1t'])} ms per sign on one processor core. The first "
        "live test of v5 was, however, worse than v4, so recordings from our own camera are part of the accuracy "
        "requirement.")
    b.figure(os.path.join(FIG, "fig_prelim_results.png"), 5.8,
             "Preliminary recognition results on signers never seen in training. (a) Top-1 accuracy of the five "
             "recognizer versions; v1–v4 on the Kaggle data (250 signs), v5 on ASL Citizen (134 words). (b) Top-1 "
             "accuracy for each test signer; bars are the means.", key="results")
    b.body(
        f"**Calibration and abstention.** Temperature scaling with T = {cal['T']} lowers the calibration error of v5 "
        f"from {f1(cal['ece_raw'])}% to {f1(cal['ece_scaled'])}%. With a threshold of {cal['threshold']}, the device "
        f"answers {f1(cal['coverage'])}% of the test signs by itself with {f1(cal['error'])}% errors and shows "
        f"candidates for the rest; for the weakest signer the error is {f1(cal['worst_error'])}%, so the threshold "
        "will be re-validated with our own camera.")
    b.body(
        "**Language, speech and memory.** On a "
        f"{B['cpu_threads']}-core processor ({cpu_label(B['cpu'])}), NLLB-200 converted to 8-bit with CTranslate2 "
        f"{{cite:ctranslate2}} translates in {n['tr_int8_s']:.2f} s (Turkish) and {n['es_int8_s']:.2f} s (Spanish), and "
        f"Piper produces the first audio within {p['first_max_s']:.2f} s, so speech starts about "
        f"{sim['lat_tr_s']:.1f} s after confirmation, within the 1.2 s budget even without the graphics processor. "
        f"Whisper small needs about {w['small_s_tr']:.1f} s per reply, with word error rates of "
        f"{w['small_wer_en']:.0f}% (English), {w['small_wer_tr']:.1f}% (Turkish) and {w['small_wer_es']:.1f}% "
        "(Spanish) on synthesized speech. Measured model sizes plus allowances for the operating system give about "
        f"{f1(sim['mem_total_gb'])} GB of the 8 GB. None of this has yet been measured on the Jetson.")

    # ---------------------------------------------------------------- 7.6
    b.heading(2, "7.6 Prototyping Plan")
    b.body(
        "Prototypes are early versions built to test a concept, grouped into categories by what they represent "
        "{cite:wiki_proto}. We plan five, each in a different category and ordered by the risks of Table 8 "
        "(Table {tab:proto}): a *proof-of-principle* laptop recognizer (P1, built), a *user-experience* paper and "
        "Wizard-of-Oz screen (P2), a *functional bench* prototype on the Jetson (P3), a *form-study* enclosure (P4), "
        "and the *working prototype* (P5), first as an alpha and then a beta version.")
    b.table("Prototypes of the project and their categories.",
            [600, 1900, 2500, 2660, 1700],
            ["No.", "Category", "What is built", "Question it answers", "Status"],
            [["P1", "Proof of principle", "Laptop and webcam: landmarks, recognizer, candidates",
              "Can one camera and landmarks recognize signs live?", f"Built; v5 at {f1(r['v5_top1'])}%"],
             ["P2", "User experience (paper, Wizard of Oz)", "Printed, then clickable, confirmation screen",
              "Do Deaf users understand and correct the screen quickly?", "Planned"],
             ["P3", "Functional bench", "Jetson kit with USB peripherals, no enclosure",
              "Frame rate, memory, latency and power on real hardware", "After purchase"],
             ["P4", "Visual (form study)", "Cardboard, then 3D-printed enclosure",
              "Screen angle, camera view, audio direction, ventilation", "Planned"],
             ["P5", "Working (alpha, then beta)", "P3 electronics in the P4 enclosure, all software",
              f"Does it pass Table {{tab:verif}} and help Deaf users?", "ECE 416"]],
            bold_first_col=True, key="proto")

    # ---------------------------------------------------------------- 7.7
    b.heading(2, "7.7 Verification and Validation")
    b.body(
        "Verification asks whether the device meets its specifications; validation asks whether it meets its users' "
        "needs {cite:wiki_vv}. Following IEEE 1012 {ref:26}, each requirement is verified by test (T), analysis (A), "
        "inspection (I) or demonstration (D) {cite:nasa} (Table {tab:verif}), and Table {tab:vv} lists the "
        "validation and qualification categories. Before any result is reported, its protocol and threshold are "
        "fixed in advance; the final validation uses P5 at a mock service counter with at least five Deaf and "
        "fluent ASL signers, measuring task completion, time per sentence, corrections and their opinion.")
    b.table("Validation and qualification categories and how the project applies them.",
            [1900, 3000, 3060, 1400],
            ["Category", "Meaning", "Application in this project", "When"],
            [["Retrospective", "Against existing, recorded data", "Recognizer tested on unseen Kaggle and ASL Citizen "
              "signers", "Done (v1–v5)"],
             ["Prospective", "Criteria fixed before testing", "Protocol and threshold fixed before the test set is "
              "opened; test set used once", "Every result"],
             ["Re-validation", "Repeated after a change", "After retraining, a threshold change or a new camera",
              "Every change"],
             ["Installation (IQ)", "Installed and configured correctly", "Software versions, model checksums, "
              "Wi-Fi removed", "P3, P5"],
             ["Operational (OQ)", "Works within operating limits", "Frame rate, latency, memory, temperature, power",
              "P3, P5"],
             ["Performance (PQ)", "Performs under real conditions", "Mock counter with Deaf signers, noise, varied "
              "lighting", "P5"]],
            bold_first_col=True, key="vv")
    b.table("Verification matrix (T = test, A = analysis, I = inspection, D = demonstration).",
            [560, 2500, 900, 2800, 2600],
            ["ID", "Requirement", "Method", "Pass criterion", "Preliminary result"],
            [["R1", "Top-1 accuracy, unseen signers", "T", "≥ 75% on ASL Citizen and our own recordings",
              f"{f1(r['v5_top1'])}% on ASL Citizen; own pending"],
             ["R2", "Accuracy of accepted signs", "A", "Operating point reported for every signer",
              f"{f1(cal['coverage'])}% answered at {f1(cal['error'])}% error"],
             ["R3", "Nothing spoken without confirmation", "T, I", "No speech without a confirmation event in any "
              "log", "Planned (P2, P5)"],
             ["R4", "Confirmation to speech", "T", "< 1.2 s for every test sentence",
              f"{sim['lat_tr_s']:.2f}–{sim['lat_es_s']:.2f} s on a CPU"],
             ["R5", "Frame rate on the Jetson", "T", "≥ 15 frames/s", "20 frames/s on a laptop"],
             ["R6", "All models within 8 GB", "A, T", "Measured peak below 8 GB",
              f"Estimate {f1(sim['mem_total_gb'])} GB"],
             ["R7", "Fully offline", "D, I", "Full conversation with Wi-Fi removed", "Planned (IQ)"],
             ["R8", "Safe surface temperature", "T", "Within ANSI/UL 62368-1 {ref:28} limits after 1 h",
              "Planned (P5)"]],
            bold_first_col=True, center_cols=(2,), key="verif")

    # ---------------------------------------------------------------- 7.8
    b.heading(2, "7.8 Prototype Assembly and Integration")
    b.body(
        "The device is assembled one part at a time, so that a problem can be traced to the last part added. After "
        "installation qualification, landmark extraction is tested on the Jetson first, as the highest Goal 3 risk; "
        "the recognizer, sentence builder and screen, translation and speech, and the reply channel follow, with "
        "frame rate, memory and latency measured after each. The electronics are then mounted in the P4 enclosure "
        f"with strain relief and vents, and P5 is verified against Table {{tab:verif}} and validated in ECE 416.")
