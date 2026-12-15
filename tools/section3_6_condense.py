"""Condensed wording of proposal Sections 3-6 (from the team's base file), used by tools/build_proposal.py.

Runs last among the update_earlier_sections steps, so every rewrite keeps the edits made by the other content modules
(Table 6 total, the Section 9.2/Appendix A pointer, the freedom-to-operate sentence, top-1-only targets). Section 3
is trimmed to the five-page minimum the course requires; Sections 4-6 are cut by more than half. Headings, tables and
figures stay, so their numbers do not change; Tables 3, 5 and 7 get shorter cells, and Table 8 is rebuilt in the
template's risk-table format (one row per technical goal, one column per risk level) with the nine most important
risks. Every reference cited in the base file is still cited, so the reference numbers do not change.
Citations already numbered are written as [N].
"""

REFERENCES = {}

# Section 6.1: each standard's "Description." paragraph is merged into its "Relevance" paragraph
STANDARDS = [
    ("Description. This standard defines a process for identifying",
     "Relevance to the project. The Deaf community's main concerns",
     "*Description and relevance.* A process for turning the values of the people a system affects into ethical "
     "requirements that are traced through the design and its risk assessment. We will collect Deaf users’ values "
     "during vocabulary selection, write them as requirements such as “nothing is spoken without the user’s "
     "confirmation,” and trace each to a design feature and a test, starting from Table 5."),
    ("Description. This standard specifies an engineering process",
     "Relevance to the project. The device continuously captures",
     "*Description and relevance.* A process for building privacy into products that use personal data, including "
     "privacy impact assessments. The device captures faces, hands and voices, so our assessment will confirm that "
     "all processing stays on the device, nothing is stored or sent in normal use, and test recordings are made "
     "with written consent and kept in private storage."),
    ("Description. This standard defines verification and validation",
     "Relevance to the project. Our system combines",
     "*Description and relevance.* Verification and validation (V&V) processes for systems, software and hardware, "
     "scaled to the integrity level of each part. Our V&V plan links every target in Table 3 to a test and a pass "
     "criterion, and treats the confidence threshold and the confirmation screen as the highest-integrity parts."),
    ("Description. This recommended practice gives",
     "Relevance to the project. Sign recognition, translation",
     "*Description and relevance.* Indicators and a process for evaluating deep learning algorithms. All of our "
     "models are deep learning models, and each will be evaluated on people not seen in training, with accuracy "
     "for each signer, calibration and risk–coverage curves [14] rather than a single average."),
    ("Description. This is the U.S. national safety standard",
     "Relevance to the project. The device is used close to people",
     "*Description and relevance.* The U.S. safety standard for electronic equipment, published by UL (Underwriters "
     "Laboratories) as an American National Standards Institute (ANSI) standard and harmonized with International "
     "Electrotechnical Commission (IEC) 62368-1, "
     "which specifies safeguards against electrical, thermal and fire hazards. We will use certified power supplies "
     "and batteries, keep the enclosure at a safe touch temperature and ventilate the module, so that a product "
     "could later be certified."),
    ("Description. This voluntary U.S. framework",
     "Relevance to the project. The framework matches",
     "*Description and relevance.* A voluntary framework from the National Institute of Standards and Technology "
     "(NIST) for managing AI risks through four functions: Govern, Map, Measure and Manage. We map where a recognition "
     "error can harm a user, measure it, and manage it through abstention and user confirmation (Section 6.3)."),
]

PARAGRAPHS = [
    # ---------------------------------------------------------------- 3
    ("Recent research is therefore moving toward gloss-free",
     "Recent research is therefore moving toward gloss-free and self-supervised models, such as SignDino [4] and "
     "the work of Gan et al. [5], which learn sign features from video without gloss labels. A parallel trend is "
     "lightweight models that work on body and hand landmarks, extracted for example with MediaPipe [6], instead of "
     "full video frames; the winning solution of the Google – Isolated Sign Language Recognition competition on "
     "Kaggle, a one-dimensional convolutional neural network (1D-CNN) combined with a transformer, is one example "
     "[7], and pose-only models have also been applied to continuous recognition [8]."),
    ("Because gloss-free continuous translation",
     "Because continuous translation still needs large models and datasets, our project uses landmark-based "
     "isolated recognition over a limited vocabulary, which runs offline on an embedded graphics processing unit "
     "(GPU) and gives confidence scores that the device can use to abstain rather than guess."),
    ("Deaf ASL users often cannot get an interpreter",
     "Deaf ASL users often cannot get an interpreter when they need one. In a recent survey of 32 U.S. Deaf and "
     "hard-of-hearing ASL users, this happened most often in medical settings, followed by professional and "
     "educational ones, exactly where interpreting is legally mandated, so the problem is one of availability "
     "rather than law [1]. Interpreters are costly, must often be booked in advance and can take hours to arrive, "
     "especially in rural areas [1]."),
    ("Existing automated approaches also have",
     "Existing automated approaches also have three weaknesses. They output a translation even when uncertain, "
     "although a wrong translation can be worse than none; cloud-based systems need an internet connection and "
     "stream video of the user to remote servers; and most are one-way, giving the hearing person no way to reply "
     "without a second device."),
    ("Our device addresses each of these weaknesses.",
     "Our device addresses each of these weaknesses: it runs offline on an embedded GPU, so no video leaves it; a "
     "built-in microphone shows the hearing person's reply as text; and a sentence is spoken only after the user "
     "confirms it, with candidate signs shown instead of a guess when confidence is low. It is intended for "
     "situations where no interpreter is available, such as a service counter, and does not replace certified "
     "interpreters."),
    ("The objective of this project",
     "The objective of this project is to design and build a portable prototype that lets a Deaf ASL user hold a "
     "short two-way conversation with a hearing person who speaks English, Turkish or Spanish, without an internet "
     "connection. Its technical goals, summarized in Table 1, are to recognize a vocabulary of 100–250 ASL signs at "
     "no less than 75% top-1 accuracy on signers not seen during training; to speak a confirmed sentence in the "
     "selected language within 1.2 s of the user's confirmation; to show the hearing person's spoken reply as "
     "English text; and to run entirely on an embedded GPU. The device should also abstain rather than voice a "
     "translation it is not confident in, and we will report its accuracy on the sentences it does speak."),
    ("We chose the service-counter setting",
     "We chose the service-counter setting from Deaf users' own priorities (Fig. 1). “Going into a business” "
     "received the highest willingness to use automatic translation, and every participant showed at least some "
     "willingness there, while mental healthcare, education settings and formal personal events ranked lowest "
     "(Fig. 1(b)) [1]. Business settings also show a moderate unmet need for interpreters (Fig. 1(a)), and "
     "participants held their lowest accuracy expectations for kiosk-type exchanges [1]. A service counter is "
     "therefore a realistic first target for a vocabulary of a few hundred signs."),
    ("Fig. 2 shows how the device is used",
     "Fig. 2 shows the device at a service counter: a single red-green-blue (RGB) camera and the touchscreen face "
     "the Deaf user, and the speaker and microphone face the hearing staff member. MediaPipe extracts body, hand "
     "and face landmarks from each frame [6]. Because segmenting continuous signing automatically is still an open "
     "problem [9], the user signs one sign at a time and returns the hands to a rest position between signs. A "
     "lightweight landmark-based model that follows the winning Kaggle solution [7], trained and evaluated on the "
     "ASL Citizen dataset [2] and on our own test users, outputs the most likely signs with confidence scores; "
     "names and other words outside the vocabulary can be fingerspelled as a fallback."),
    ("The recognized signs are ASL glosses, not English.",
     "The recognized signs are ASL glosses, not English: ASL has its own word order, so a sequence such as STORE "
     "ME GO must become “I am going to the store.” A sentence builder does this with templates for common phrases "
     "and a small language model as a fallback, as in recent gloss-to-text work [10]. The user confirms or edits "
     "the English sentence on the touchscreen; only then is it translated into Turkish or Spanish with the No "
     "Language Left Behind (NLLB-200) model [11] and spoken by Piper, an offline neural text-to-speech system "
     "[12]. In the reverse direction, a voice-activity detector records the hearing person's reply, and the Whisper "
     "speech recognition model transcribes it and translates it into English [13]."),
    ("The device decides when to speak",
     "The recognizer's confidence decides what happens next: above a threshold the top sign is accepted, "
     "otherwise the touchscreen shows the five most likely candidates and the user picks one or signs again. This "
     "follows selective prediction, in which a model abstains on uncertain inputs to be more accurate on the "
     "answers it does give [14]; we will evaluate it with risk–coverage curves and accuracy for each test signer."),
    ("Three trends shape the field.",
     "Three trends shape the field: gloss-free and self-supervised models trained on unlabeled video [4], [5], "
     "with pretrained language models for the language side [10]; landmark-based recognizers small enough for "
     "phones and embedded boards, which make offline, privacy-preserving devices practical [6], [7]; and the view "
     "that sign language technology must be designed with Deaf communities, around real use cases [15] and under "
     "Deaf leadership [16]. Our project follows the second and third trends."),
    ("No automatic ASL translation system is yet reliable",
     "No automatic ASL translation system is yet reliable enough for general use [1]. SignAll, the best-known "
     "commercial effort, combines several cameras with natural language processing [17]. Table 2 compares the "
     "patented systems of Avodah [18], Sign-Speak [19], Bosch [20] and Hitachi [21]. Sign-Speak's is the closest to "
     "ours, since it works from one camera and can offer the three most likely translations, but its recognition "
     "runs on a remote server (Fig. 3) [19]. Our device alone combines a single camera, fully offline processing, "
     "confidence-gated output and speech in several languages, in a stand-alone form that 69% of the survey "
     "participants were comfortable with, compared with 38% for wearables [1]."),
    ("Surveys of Deaf communities also identify",
     "Surveys of Deaf communities identify the ethical risks of this technology: more than 80% of the U.S. "
     "participants feared hearing people profiting from ASL, missed grammatical features, a weaker right to "
     "interpreters and unequal performance [1], and a 2025 global survey found similar concerns (Fig. 4) [16]. We "
     "therefore present the device as an aid when no interpreter is available, state its limits plainly, report "
     "accuracy for each signer, seek Deaf input on the vocabulary and testing [15], [16], and keep all video on "
     "the device."),
    ("Economically, certified interpreters are costly",
     "Economically, interpreters are costly [1], whereas our device uses off-the-shelf parts and open-source "
     "models and has no per-use or cloud fees; Section 9 estimates its product cost, price and lifecycle. For "
     "sustainability, it runs on a low-power embedded module, and replaceable parts make it repairable."),

    # ---------------------------------------------------------------- 4
    ("This section defines the three major technical goals",
     "The project has three technical goals, each tied to one part of the system in Fig. 2 and to measurable "
     "targets that the prototype will be validated against in ECE 416. Table 3 lists the targets and how each will "
     "be verified, and Table 4 the members responsible for each goal."),
    ("The first goal is to recognize a vocabulary",
     "The first goal is to recognize a vocabulary of 100–250 service-counter ASL signs, reviewed with Deaf ASL users "
     "before training, and to know when the recognition is not reliable. MediaPipe extracts body and hand landmarks "
     "from each frame [6], the user rests the hands between signs, and a landmark-based classifier modeled on the "
     "winning Kaggle solution [7] and trained on ASL Citizen [2] gives the most likely signs with calibrated "
     "confidence scores. The target is at least 75% top-1 accuracy on signers not seen in training. We will also "
     "report the accuracy for each signer and, using risk–coverage analysis [14], the accuracy on the accepted "
     "signs together with the share accepted. Fingerspelling of names is a stretch goal outside these targets."),
    ("The second goal is to turn the recognized signs",
     "The second goal turns the recognized glosses into a spoken sentence in the selected language and carries the "
     "reply back as text. A sentence builder uses templates for frequent phrases, such as “How much is ___?”, and a "
     "small language model otherwise [10]. After the user confirms the sentence on the touchscreen, NLLB-200 "
     "translates it into Turkish or Spanish if selected [11] and Piper speaks it [12]; Whisper transcribes the "
     "hearing person's reply and translates it into English [13]. The targets are less than 1.2 s from confirmation "
     "to speech, translations rated acceptable by native speakers, and a low word error rate on recorded replies."),
    ("The third goal is to run the complete system",
     "The third goal runs the complete system offline on an NVIDIA Jetson Orin Nano in a portable enclosure with a "
     "camera, touchscreen, microphone and speaker. The main challenge is that all models share the module's 8 GB of "
     "memory and its GPU, so they will be converted to optimized runtimes such as Open Neural Network Exchange (ONNX) Runtime or TensorRT. The "
     "targets are at least 15 frames per second for recognition, all models within memory, and a full conversation "
     "with networking disabled; the measured power draw in watts will decide between battery and wall power."),
    ("Each technical goal has a responsible team member",
     "Table 4 lists the member responsible for each goal. Goal 2 has the most components and is shared by two "
     "members, and the whole team shares the schedule, reports and testing with Deaf ASL users."),

    # ---------------------------------------------------------------- 5
    ("The main beneficiaries of this project",
     "The main beneficiaries are Deaf ASL users, whose need for interpreters often goes unmet [1]. At a store, a "
     "bank or a front desk they often have to write notes or rely on a family member; the device lets them "
     "communicate in their own language, and because they confirm every sentence, they stay in control of what is "
     "said. Speech in English, Turkish or Spanish also serves multilingual communities such as those in New Jersey. "
     "Businesses and public services, which must communicate effectively with people who have communication "
     "disabilities under the Americans with Disabilities Act (ADA) [22], gain a practical tool for short, routine "
     "exchanges when no interpreter is available; for long or complex conversations a qualified interpreter "
     "remains the right solution. Finally, a low-power, offline and repairable device uses less energy than cloud "
     "processing and is upgraded rather than discarded."),
    ("We follow the IEEE Code of Ethics",
     "We follow the IEEE Code of Ethics, which asks engineers to put the safety, health and welfare of the public "
     "first, protect privacy, avoid harm, treat all persons fairly and be honest in stating claims [23]. Table 5 "
     "lists the ethical issues and our response to each."),
    ("The first issue is the risk of replacing interpreters.",
     "Four issues matter most. First, an organization could misuse the device as a cheaper substitute for a "
     "required interpreter, a concern of 88% of the U.S. survey participants [1], so it is labeled as an aid for "
     "when no interpreter is available. Second, a wrong translation can cause harm, so the device abstains when "
     "unsure, speaks only confirmed sentences and is not intended for high-stakes settings. Third, accuracy may "
     "differ between signers, so we will test with diverse signers and report accuracy for each; video and audio "
     "never leave the device, and our recordings require written consent. Fourth, Deaf communities rank Deaf "
     "involvement highest [1], [16], so we will involve the NJIT ASL community in choosing the vocabulary and "
     "testing, credit their contributions and follow NJIT's rules for research with human participants."),

    # ---------------------------------------------------------------- 6
    ("We searched the IEEE Standards Association catalog",
     "We searched the IEEE Standards Association catalog and U.S. national standards for documents that apply to "
     "an artificial intelligence (AI) based assistive device that records people, and selected the six below."),
    ("Technical constraints.",
     "**Technical constraints.** Everything must run offline on a Jetson Orin Nano whose 8 GB of memory is shared "
     "by the processor and the GPU, which limits model size and requires reduced precision. The device must meet "
     "the timing targets of Table 3 with a single RGB camera and no depth sensor, and recognition is limited to "
     "100–250 signs made one at a time, without facial grammar."),
    ("Economic constraints.",
     "**Economic constraints.** The team pays for the prototype itself, so it uses off-the-shelf parts and "
     "open-source software. Table 6 estimates its hardware cost at about $495–$665, or about $125–$165 per team "
     "member (Section 9.2 estimates the cost of a production version, and Appendix A lists all components and "
     "equipment); training uses free cloud GPU time on Kaggle and Google Colab."),
    ("Legal and regulatory constraints.",
     "**Legal and regulatory constraints.** Under the ADA a qualified interpreter is often required [22], so the "
     "device must never be presented as a replacement for one. ASL Citizen and NLLB-200 are licensed for "
     "non-commercial use only and the datasets may not be redistributed, so a product would need other models and "
     "licensed data. Recording Deaf participants requires written consent and possibly Institutional Review Board "
     "(IRB) approval. A product would also need Federal Communications Commission (FCC) Part 15 authorization, "
     "safety certification (Section 6.1) and a freedom-to-operate review of the active patents in Section 8, in "
     "particular the granted Sign-Speak patent [19]."),
    ("Ethical and social constraints.",
     "**Ethical and social constraints.** The device must speak only confirmed sentences, work fairly for "
     "different signers and state its limits honestly (Section 5), even though confirmation adds time to every "
     "sentence."),
    ("Time constraints.",
     "**Time constraints.** The device must be built and tested in ECE 416; long training runs, hardware delivery "
     "and participants' availability favor proven models and parallel work on the three goals (Section 10)."),
    ("Environmental, health and safety constraints.",
     "**Environmental, health and safety constraints.** The device should last a full session, possibly on a "
     "battery, so the Jetson power mode (15 W or 25 W) will be chosen from measurements; the enclosure must stay "
     "cool to the touch and electrically safe, and replaceable parts reduce electronic waste."),
    ("Each risk was rated",
     "Each risk was rated by likelihood and impact using the levels in Table 7. Table 8 places the main risks of "
     "each technical goal under their level, with how we will reduce them; the ratings draw on our preliminary "
     "experiments (Section 7)."),
    ("The highest risks are",
     "The highest risks are the gap between recorded test data and live use with our own camera, and landmark "
     "extraction on the Jetson. Because the device abstains when unsure and speaks only confirmed sentences, lower "
     "accuracy mainly slows the conversation rather than producing wrong speech, and both risks are tested first "
     "so that an alternative can be adopted early."),
]

DELETE = [
    "Recognition works on body and hand landmarks rather than raw video",          # merged into 4.1
    "The confidence scores are as important",                                       # merged into 4.1
    "The English sentence is shown on the touchscreen, where the user can confirm",  # merged into 4.2
    "The main target for this goal is a latency",                                   # merged into 4.2
    "Running several neural networks at the same time on an embedded module",      # merged into 4.3
    "The device also serves multilingual communities.",                             # merged into 5.1
    "Businesses and public services benefit as well.",
    "The design also has environmental benefits.",
    "The second issue is harm from wrong translations.",                            # merged into 5.2
    "The third issue is fairness.",
    "Finally, Deaf involvement is the issue",
    "This section lists the engineering standards",                                 # Section 6 opens with 6.1
    "The design is limited by six groups of constraints",
]

# (row, column, new text, start of the current text); header row = 0
TABLE3 = [
    (1, 1, "≥ 75% top-1 accuracy on unseen signers, for 100–250 signs", "≥ 75%"),
    (1, 2, "ASL Citizen signer-independent test split; our own test users", "ASL Citizen"),
    (2, 1, "Accuracy on accepted signs and share of signs accepted", "Accuracy on accepted"),
    (2, 2, "Risk–coverage curves", "Risk–coverage"),
    (3, 1, "Fingerspelling of names and other new words", "Fingerspelling"),
    (3, 2, "Letter accuracy on recorded words", "Letter accuracy"),
    (4, 1, "< 1.2 s from confirmation to speech", "< 1.2 s"),
    (4, 2, "Timestamps logged on the device", "Timestamps"),
    (5, 1, "Acceptable Turkish and Spanish output", "Turkish and Spanish"),
    (5, 2, "Fixed phrase set rated by native speakers", "A fixed test set"),
    (6, 1, "Reply shown as readable English text", "Hearing person"),
    (6, 2, "Word error rate on recorded replies", "Word error rate"),
    (7, 1, "≥ 15 frames per second for recognition", "≥ 15 frames"),
    (7, 2, "Profiling on the Jetson during live use", "Profiling"),
    (8, 1, "All models within 8 GB; full conversation offline", "All models fit"),
    (8, 2, "Memory monitoring; tests with networking disabled", "Memory monitoring"),
    (9, 1, "Power draw measured to select the supply", "Power draw"),
    (9, 2, "Power in watts, idle and in use", "Power measurement"),
]

TABLE5 = [
    (1, 1, "Used instead of a required interpreter, weakening Deaf users' rights", "Organizations could"),
    (1, 2, "Label it as an aid for when no interpreter is available", "Present and label"),
    (2, 1, "Errors in medical, legal or financial exchanges can cause harm", "A mistranslation"),
    (2, 2, "Speak only confirmed sentences; abstain when unsure; no high-stakes use", "Nothing is spoken"),
    (3, 1, "Lower accuracy for some signing styles, skin tones or lighting", "Accuracy may be lower"),
    (3, 2, "Test diverse signers; report accuracy for each", "Test with diverse"),
    (4, 1, "Camera and microphone capture personal data", "The camera captures"),
    (4, 2, "All processing on the device; nothing stored or transmitted", "All processing"),
    (5, 2, "Consent-based datasets; written consent for our recordings", "Use consent-based"),
    (6, 1, "Hearing-led projects profiting from ASL are the top concern", "Hearing-led"),
    (6, 2, "Involve Deaf ASL users in vocabulary and testing; credit them", "Involve Deaf"),
    (7, 2, "State that only individual signs are recognized, without facial grammar", "State plainly"),
    (8, 1, "English replies may be hard for some users to read", "Replies shown"),
    (8, 2, "Short sentences and an adjustable font size", "Use short"),
]

TABLE7 = [
    (1, 1, "Likely (over about 50%) or already seen in tests; would miss a target in Table 3 or force a redesign",
     "Likely to happen"),
    (1, 2, "Mitigate now; prepare a backup plan", "Mitigation starts now"),
    (2, 1, "Possible (about 20–50%); would delay a task by weeks or reduce performance", "Possible"),
    (2, 2, "Plan mitigation; review at team meetings", "Mitigation is planned"),
    (3, 1, "Unlikely (under about 20%), or a small effect", "Unlikely"),
    (3, 2, "Monitor", "Monitored"),
]

TABLE6 = [
    (2, 0, "Non-Volatile Memory Express (NVMe) solid-state drive (SSD), 256 GB", "NVMe solid-state"),
    (3, 0, "Universal Serial Bus (USB) RGB camera, 1080p", "USB RGB camera"),
]
# Table 8 in the template's format: one row per technical goal, one column per risk level (Table 7)
RISK_TABLE = dict(
    widths=[1380, 2140, 3540, 2300],
    super_header=[("Technical goal", 1), ("Risk level", 3)],
    header=["Technical goal", "Low", "Moderate", "High"],
    bold_first_col=True,
    rows=[
        ["Goal 1: Sign recognition with abstention",
         "—",
         "**Accuracy with our camera and users** may fall below 75% top-1 (v5: 86.6% on recorded data). "
         "*Response:* merge look-alike signs; fine-tune on our recordings; abstain when unsure.\n"
         "**Signer differences:** 79–89% top-1 across the 11 test signers. *Response:* test diverse Deaf "
         "signers; report accuracy for each.\n"
         "**Vocabulary selection** with Deaf users may take long. *Response:* contact the NJIT ASL community early.",
         "**Live input:** the first live test of v5 was worse than v4. *Response:* fine-tune on data from the "
         "device camera."],
        ["Goal 2: Confirmed multilingual speech and replies",
         "—",
         "**Translation:** NLLB-200 had flaws in 4 of 20 short test phrases. *Response:* use translations "
         "approved by native speakers.\n"
         "**Replies:** noise raises Whisper's word error rate (12.5% in Turkish even on clean speech). "
         "*Response:* directional microphone.",
         "—"],
        ["Goal 3: Offline embedded integration",
         "**Memory and latency:** estimated 4.4 GB of 8 GB and 0.71–0.73 s, not yet measured on the Jetson. "
         "*Response:* FP16 or INT8 precision.",
         "**Integration:** parts built by different members may not fit together. *Response:* agree on the "
         "interfaces now; test at each milestone.",
         "**Landmarks on the Jetson:** MediaPipe Holistic may run below 15 frames/s. *Response:* test it first; "
         "fall back to separate pose and hand models."],
    ],
)


def scale_figure(b, caption, factor):
    """Scale the picture in the paragraph just before the caption that starts with `caption`."""
    from docx.oxml.ns import qn
    p = b._find_para(caption).getprevious()
    while p is not None and p.find(".//" + qn("wp:extent")) is None:
        p = p.getprevious()
    if p is None:
        raise ValueError(f"no picture before {caption!r}")
    for ext in list(p.iter(qn("wp:extent"))) + list(p.iter(qn("a:ext"))):
        if ext.get("cx") is not None:
            ext.set("cx", str(round(int(ext.get("cx")) * factor)))
            ext.set("cy", str(round(int(ext.get("cy")) * factor)))
    blank = p.getprevious()  # empty spacer paragraph between the table and the picture
    if blank is not None and blank.tag == qn("w:p") and not "".join(blank.itertext()).strip() \
            and blank.find(".//" + qn("w:drawing")) is None:
        blank.getparent().remove(blank)


def order_names_alphabetically(b):
    """Cover page: team members in alphabetical order of last name (Cakici, Cakir, Hasanova, Simmons)."""
    paras = [p._p for p in b.doc.paragraphs if p.text.startswith("Name(s):")]
    def last_name(e):
        name = "".join(e.itertext()).split("ID#")[0].replace("Name(s):", "").strip()
        return name.split()[-1]
    # swap only the runs: the last paragraph's properties hold the cover page's section break
    from docx.oxml.ns import qn
    contents = [[c for c in e if c.tag != qn("w:pPr")] for e in paras]
    order = sorted(range(len(paras)), key=lambda i: last_name(paras[i]))
    for e, content in zip(paras, contents):
        for c in content:
            e.remove(c)
    for e, i in zip(paras, order):
        for c in contents[i]:
            e.append(c)
    # the page break after the last name stays at the end of the cover page
    breaks = [br for e in paras for br in e.iter(qn("w:br")) if br.get(qn("w:type")) == "page"]
    for br in breaks:
        br.getparent().remove(br)
    if breaks:
        paras[-1].findall(qn("w:r"))[-1].append(breaks[0])


def update_earlier_sections(b):
    order_names_alphabetically(b)
    # abstract: the device is for routine counter exchanges, not hospitals or schools (Sections 3.2, 5.2, 9.1)
    b.replace_text("We propose a portable", "Intended for Deaf users, hospitals, schools and public services, where "
                   "on-demand interpreters", "Intended for Deaf users at business and public-service counters, where "
                   "interpreters")
    # the patent drawing (Fig. 3) and its caption shrink so that they fit below Table 2 instead of leaving a gap
    scale_figure(b, "Fig. 3.", 0.72)
    b.replace_text("Fig. 3.", "sends data to a remote server, where features are extracted and signs are matched "
                   "against a sign and sentence base.", "sends data to a remote server, where the signs are recognized.")
    for desc, rel, text in STANDARDS:
        b.delete_paragraph(desc)
        b.set_paragraph(rel, text)
    for prefix, text in PARAGRAPHS:
        b.set_paragraph(prefix, text)
    for prefix in DELETE:
        b.delete_paragraph(prefix)
    for caption, cells in (("Table 3.", TABLE3), ("Table 5.", TABLE5), ("Table 6.", TABLE6), ("Table 7.", TABLE7)):
        tbl = b.table_after_caption(caption)
        for row, col, text, expect in cells:
            b.set_cell(tbl, row, col, text, expect=expect)
    b.replace_table("Table 8.", **RISK_TABLE)
    b.replace_text("Table 8.", "Risk and uncertainty assessment for the project tasks.",
                   "Risk table: risks of each technical goal by level, and our response.")


def build(b):
    pass
