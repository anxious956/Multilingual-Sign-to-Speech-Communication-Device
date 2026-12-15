"""Condensed wording of proposal Sections 3-6 (from the team's base file), used by tools/build_proposal.py.

Runs last among the update_earlier_sections steps, so every rewrite keeps the edits made by the other content modules
(Table 6 total, the Section 9.2/Appendix A pointer, the freedom-to-operate sentence, top-1-only targets). Section 3
is trimmed only lightly, because the course requires at least five pages of introduction; Sections 4-6 are cut by
about a third. Headings, tables and figures are unchanged, so their numbers stay the same. Citations already numbered
are written as [N].
"""

REFERENCES = {}

# Section 6.1: each standard's "Description." paragraph is merged into its "Relevance" paragraph
STANDARDS = [
    ("Description. This standard defines a process for identifying",
     "Relevance to the project. The Deaf community's main concerns",
     "*Description and relevance.* The standard defines a process for identifying the values of the people a system "
     "affects, turning them into ethical requirements and tracing them through the design and its risk assessment. "
     "Deaf users' main concerns about sign language technology are being left out of its design, harm from wrong "
     "translations and the replacement of interpreters [1], [16]. We will collect their values during vocabulary "
     "selection, write them as requirements, such as “nothing is spoken without the user’s confirmation,” and trace "
     "each requirement to a design feature and a test, starting from Table 5."),
    ("Description. This standard specifies an engineering process",
     "Relevance to the project. The device continuously captures",
     "*Description and relevance.* The standard specifies a process for building privacy into products that use "
     "personal data, including privacy impact assessments. The device captures the user’s face, body and hands and "
     "the hearing person’s voice, so we will assess both the device and our own test recordings: all processing "
     "stays on the device, nothing is stored or transmitted in normal use, and test recordings require written "
     "consent and are kept as landmarks in the team’s private storage where possible."),
    ("Description. This standard defines verification and validation",
     "Relevance to the project. Our system combines",
     "*Description and relevance.* The standard defines verification and validation (V&V) processes for systems, "
     "software and hardware, including off-the-shelf components, with tasks scaled to the integrity level of each "
     "part. Our V&V plan links every target in Table 3 to a method, test data and a pass criterion, verifies each "
     "component on its own before the end-to-end tests on the Jetson Orin Nano, and treats the confidence threshold "
     "and the confirmation screen as the highest-integrity parts, because a wrong spoken sentence can mislead the "
     "listener."),
    ("Description. This recommended practice gives",
     "Relevance to the project. Sign recognition, translation",
     "*Description and relevance.* This recommended practice gives evaluation indicators and a process for assessing "
     "deep learning algorithms from requirements to operation. All four kinds of models in our device are deep "
     "learning models, and each will be evaluated on people never seen in training, with accuracy for each signer, "
     "calibration error and risk–coverage curves [14] rather than a single average, because accuracy already "
     "differs widely between signers (Section 6.3)."),
    ("Description. This is the U.S. national safety standard",
     "Relevance to the project. The device is used close to people",
     "*Description and relevance.* This U.S. safety standard for electronic equipment, harmonized with IEC 62368-1, "
     "classifies the electrical, thermal and fire energy sources in the equipment and specifies safeguards against "
     "them. The device contains a power supply, a module that runs hot under load and possibly a lithium-ion "
     "battery, so we will use only certified supplies and batteries, keep the enclosure at a safe touch temperature, "
     "ventilate the module and protect cables against strain and short circuits. The prototype will not be "
     "certified, but designing to the standard keeps the path to a product open."),
    ("Description. This voluntary U.S. framework",
     "Relevance to the project. The framework matches",
     "*Description and relevance.* This voluntary framework from the National Institute of Standards and Technology "
     "manages the risks of AI systems through four functions, Govern, Map, Measure and Manage, built around the "
     "characteristics of trustworthy AI. It matches the way we handle errors: we map where a recognition error can "
     "harm a user, measure it (accuracy for each signer, calibration and acceptance of signs outside the "
     "vocabulary) and manage it through abstention, user confirmation and a clear statement of what the device "
     "cannot do, as in the risk assessment of Section 6.3."),
]

PARAGRAPHS = [
    # ---------------------------------------------------------------- 3 (light trims only)
    ("Our device addresses each of these weaknesses.",
     "Our device addresses each of these weaknesses. All processing runs locally on an embedded GPU, so the device "
     "works without a network connection and no video leaves it. A built-in microphone converts the hearing "
     "person's speech to on-screen text, so a single device supports a two-way conversation. The device speaks a "
     "sentence only after the user confirms it on screen, and when its confidence is low it shows a list of "
     "candidate signs instead of guessing. It is intended for situations where no interpreter is available, such "
     "as a service counter or a front desk, and it is not a replacement for certified interpreters."),
    ("The objective of this project",
     "The objective of this project is to design and build a portable prototype that lets a Deaf ASL user hold a "
     "short two-way conversation with a hearing person who speaks English, Turkish or Spanish, without an internet "
     "connection. The prototype is scoped to structured, everyday exchanges such as those at a service counter or "
     "front desk. Its technical goals, summarized in Table 1, are to recognize a vocabulary of 100–250 ASL signs "
     "at no less than 75% top-1 accuracy on signers not seen during training; to speak a confirmed sentence in the "
     "selected language within 1.2 s of the user's confirmation; to show the hearing person's spoken reply as "
     "English text; and to run entirely on an embedded GPU. The project also has a reliability objective: the "
     "device should abstain rather than voice a translation it is not confident in, and we will report its "
     "accuracy on the sentences it does speak, not only its overall accuracy."),
    ("Three trends shape the field.",
     "Three trends shape the field. First, research is moving from gloss-based pipelines toward gloss-free and "
     "self-supervised models that learn from large amounts of unlabeled video [4], [5], and pretrained language "
     "models are increasingly used for the language side of translation [10]. Second, models are moving onto "
     "consumer and embedded hardware: landmark-based recognizers are small enough to run in real time on phones "
     "and single-board computers, which makes offline, privacy-preserving devices practical [6], [7]. Third, the "
     "field increasingly recognizes that sign language technology must be designed with Deaf communities rather "
     "than for them. Researchers have called for systems built around specific, real-world use cases with input "
     "from Deaf culture and linguistics experts [15], and Deaf and hard-of-hearing participants in recent studies "
     "emphasize Deaf-led design and warn of harm when they are excluded from decisions [16]. Our project follows "
     "the second and third trends directly."),

    # ---------------------------------------------------------------- 4
    ("This section defines the three major technical goals",
     "This section defines the three technical goals of the project. Each corresponds to one part of the system in "
     "Fig. 2 and has measurable targets, so that the prototype can be validated objectively in ECE 416: Goal 1 "
     "recognizes the signs, Goal 2 turns them into a confirmed spoken sentence and carries the reply back, and "
     "Goal 3 runs the complete system on portable hardware without a network connection. Table 3 summarizes the "
     "targets and how each will be verified, and Table 4 lists the members responsible for each goal."),
    ("The first goal is to recognize a vocabulary",
     "The first goal is to recognize a vocabulary of 100–250 ASL signs and to know when the recognition is not "
     "reliable. The vocabulary covers service-counter greetings, requests, questions about prices and directions, "
     "numbers and basic responses, and it will be reviewed with Deaf ASL users before training. MediaPipe extracts "
     "body and hand landmarks from each frame [6], the user returns the hands to a rest position between signs, and "
     "a lightweight landmark-based classifier that follows the winning Kaggle solution [7], trained on the ASL "
     "Citizen dataset [2], outputs the five most likely signs with a confidence score for each."),
    ("The confidence scores are as important",
     "The confidence scores decide whether a sign is accepted or the user is asked, so they will be calibrated: "
     "signs reported with 90% confidence should be correct about 90% of the time. The target is at least 75% top-1 "
     "accuracy on signers not seen during training, measured on the ASL Citizen signer-independent test split and "
     "on recordings from our own test users. We will also report the accuracy on the accepted signs together with "
     "the share of signs accepted, using risk–coverage analysis [14], and the accuracy for each test signer, so "
     "that a signer for whom the system performs poorly is not hidden in an average. Fingerspelling of words "
     "outside the vocabulary, such as names, is a stretch goal and not part of the accuracy targets."),
    ("The second goal is to turn the recognized signs",
     "The second goal is to turn the recognized signs into a correct spoken sentence in the language the user "
     "selects, and to carry the hearing person's reply back as text. A sentence builder turns the ASL glosses into "
     "English with templates for frequent service-counter phrases, such as “How much is ___?”, and a small "
     "language model for other sign sequences [10]. The user confirms or edits the sentence on the touchscreen; "
     "only then is it translated into Turkish or Spanish with NLLB-200 [11], if one of them is selected, and spoken "
     "by Piper [12]. For the reply, a voice-activity detector starts recording when the hearing person speaks, the "
     "microphone is muted while the device speaks, and Whisper transcribes the reply and translates it into "
     "English [13]."),
    ("The main target for this goal is a latency",
     "The main target for this goal is less than 1.2 s from the user's confirmation to the start of speech. Native "
     "speakers will rate the Turkish and Spanish output on a fixed test set of service-counter phrases, and the "
     "reply channel will be measured by the word error rate on recorded test replies."),
    ("The third goal is to run the complete system",
     "The third goal is to run the complete system offline on an NVIDIA Jetson Orin Nano in a portable enclosure "
     "with a camera, touchscreen, microphone and speaker; working without a network protects users' privacy and "
     "allows use in places without internet access. Running all models at once is the main engineering challenge: "
     "the landmark extractor, recognizer, sentence builder, translation, text-to-speech and speech recognition "
     "share the module's 8 GB of memory and its graphics processor, so the models will be converted to optimized "
     "runtimes such as ONNX Runtime or TensorRT, using the smallest model that meets the targets. The targets are "
     "at least 15 frames per second for landmark extraction and recognition, all models within the available "
     "memory, and a complete conversation with networking disabled; the power draw in watts will also be measured "
     "to choose between battery and wall power."),
    ("Each technical goal has a responsible team member",
     "Table 4 lists the member responsible for each technical goal. Goal 2 has the most separate components and is "
     "shared by two members. The schedule, reports, presentations and testing with Deaf ASL users are shared by "
     "the whole team, and members support each other at the interfaces between the goals."),

    # ---------------------------------------------------------------- 5
    ("The main beneficiaries of this project",
     "The main beneficiaries of this project are Deaf ASL users, whose need for interpreters often goes unmet [1]. "
     "At a store, a bank or a front desk, a Deaf person today often has to write notes, rely on a family member to "
     "interpret, or leave without the information they needed. The device lets them communicate in their own "
     "language and on their own, and because they confirm every sentence before it is spoken, they stay in control "
     "of what is said on their behalf."),
    ("The device also serves multilingual communities.",
     "The device also serves multilingual communities: because the spoken output can be in English, Turkish or "
     "Spanish, a Deaf customer can communicate directly with people who are more comfortable in Turkish or Spanish, "
     "which matters in diverse regions such as New Jersey."),
    ("Businesses and public services benefit as well.",
     "Businesses and public services benefit as well. Under the Americans with Disabilities Act (ADA), businesses "
     "and nonprofits that serve the public must communicate effectively with people who have communication "
     "disabilities [22]. For long or complex conversations a qualified interpreter remains the right solution, "
     "and the device does not replace one; for short, routine exchanges, where an interpreter is rarely available "
     "at short notice, it gives staff a practical way to communicate, also in places without reliable internet "
     "access."),
    ("The design also has environmental benefits.",
     "The design also has environmental benefits: a low-power embedded module uses less energy than cloud servers "
     "and avoids the continuous upload of video, and off-the-shelf, replaceable parts let the device be repaired "
     "and upgraded rather than discarded."),
    ("We follow the IEEE Code of Ethics",
     "We follow the IEEE Code of Ethics, which asks engineers to hold paramount the safety, health and welfare of "
     "the public, to protect the privacy of others, to avoid harm, to treat all persons fairly, and to be honest "
     "and realistic in stating claims [23]. Table 5 summarizes the ethical issues and our response to each; the "
     "most important are discussed below."),
    ("The first issue is the risk of replacing interpreters.",
     "The first issue is the risk of replacing interpreters. In the U.S. survey, 28 of the 32 participants (88%) "
     "were concerned that automatic translation could weaken their right to accommodations such as interpreters "
     "[1], and an organization could misuse the device as a cheaper substitute. We will therefore label it, in its "
     "documentation and on its start screen, as an aid for situations where no interpreter is available."),
    ("The second issue is harm from wrong translations.",
     "The second issue is harm from wrong translations, which can be serious in medical, legal or financial "
     "situations. The device abstains and shows candidate signs when it is unsure, nothing is spoken until the user "
     "has confirmed the English sentence, and high-stakes settings are outside the intended use of the prototype."),
    ("The third issue is fairness.",
     "The third issue is fairness and privacy. Recognition can work less well for some people because of signing "
     "style, handedness, skin tone or lighting, so we will test with signers who differ in these respects and "
     "report accuracy for each signer. All processing stays on the device, no video or audio is stored or "
     "transmitted, the training data are consent-based, such as ASL Citizen [2], and our own recordings will be "
     "made with written consent."),
    ("Finally, Deaf involvement is the issue",
     "Finally, Deaf involvement is the issue that Deaf communities themselves rank highest: both surveys cited in "
     "Section 3 show strong concern about hearing people profiting from ASL and about technology built without Deaf "
     "input [1], [16]. We will contact the ASL community at NJIT before choosing the vocabulary, invite Deaf signers "
     "to test the prototype, credit their contributions and follow NJIT's requirements for research involving human "
     "participants."),

    # ---------------------------------------------------------------- 6
    ("This section lists the engineering standards",
     "This section covers the engineering standards that guide the design and testing of the device, the "
     "constraints that limit the design, and the main risks to the project with the steps taken to reduce them."),
    ("We searched the IEEE Standards Association catalog",
     "We searched the IEEE Standards Association catalog and U.S. national standards for documents that apply to an "
     "artificial intelligence (AI) based assistive device that records people with a camera and a microphone, and "
     "selected six: four IEEE standards on ethical design, data privacy, verification and model evaluation, and two "
     "national documents on equipment safety and AI risk management."),
    ("The design is limited by six groups of constraints",
     "The design is limited by six groups of constraints, explained below."),
    ("Technical constraints.",
     "**Technical constraints.** The complete system must run on an NVIDIA Jetson Orin Nano, whose 8 GB of memory "
     "is shared by the processor and the graphics processing unit (GPU). All models must fit in this memory, which "
     "limits their size and requires reduced numerical precision and loading some models only when needed. The "
     "device must meet the timing targets of Table 3, at least 15 frames per second and less than 1.2 s from "
     "confirmation to speech, with a single RGB camera, no depth sensor and no cloud services. Recognition is "
     "limited to a fixed vocabulary of 100–250 signs made one at a time or a few in a row, and facial grammar is "
     "not modeled."),
    ("Economic constraints.",
     "**Economic constraints.** The prototype has no outside funding: the four team members split its cost, so it "
     "uses off-the-shelf parts and open-source software with no license fees. Table 6 gives the estimated hardware "
     "cost of one prototype, about $495–$665, or about $125–$165 per team member (Section 9.2 estimates the cost of "
     "a production version, and Appendix A lists all components and equipment). Training uses free or low-cost "
     "cloud GPU time (Kaggle and Google Colab), and the device must cost far less than repeated interpreter "
     "services [1]."),
    ("Legal and regulatory constraints.",
     "**Legal and regulatory constraints.** Under the ADA, businesses and public services must communicate "
     "effectively with Deaf people, which often means providing a qualified interpreter [22], so the device must "
     "never be presented as a replacement for one. ASL Citizen may be used only for non-commercial research and "
     "may not be redistributed, nor may the Kaggle competition data; the NLLB-200 models are licensed for "
     "non-commercial use only, and each Piper voice has its own license. A commercial version would therefore need "
     "a different translation model and newly licensed training data. Recordings of Deaf participants require "
     "written consent, and we must check with NJIT whether Institutional Review Board (IRB) approval is needed. A "
     "product would also need Federal Communications Commission (FCC) equipment authorization under Part 15, "
     "safety certification (Section 6.1), and a freedom-to-operate review of the active patents in Section 8, in "
     "particular the granted Sign-Speak patent [19], whose main claim covers pose-based sign recognition in general "
     "terms."),
    ("Ethical and social constraints.",
     "**Ethical and social constraints.** As discussed in Section 5, the device must not speak a sentence the user "
     "has not confirmed, must work fairly for different signers, must state its limits honestly, and must be "
     "designed with Deaf ASL users rather than for them [16]. The confirmation step adds time to every sentence, "
     "but it cannot be removed to meet the latency target."),
    ("Time constraints.",
     "**Time constraints.** The proposal must be completed in one semester (ECE 414), and the device built and "
     "tested in ECE 416. Training runs take hours, hardware delivery takes time, and work with Deaf participants "
     "depends on their availability and on any IRB review. These limits favor proven models and require the three "
     "goals to be developed in parallel (Section 10)."),
    ("Environmental, health and safety constraints.",
     "**Environmental, health and safety constraints.** The device should run for a full working session, possibly "
     "on a battery, so the Jetson power mode, such as 15 W or 25 W, will be chosen from measurements. Heat must be "
     "removed without making the enclosure hot to touch, the device must be electrically safe (Section 6.1), and "
     "standard, replaceable parts let it be repaired instead of becoming electronic waste."),
    ("Each risk was rated",
     "Each risk was rated by how likely it is and how much it would affect the project. Table 7 defines the high, "
     "moderate and low levels, and Table 8 lists the main risks for each task with the steps we will take to reduce "
     "them. Where possible, the ratings are based on our preliminary experiments with the Google Isolated Sign "
     "Language Recognition (Kaggle) and ASL Citizen data, the laptop prototype of the recognizer and the first "
     "measurements of the language and speech models (Section 7.5)."),
    ("The highest risks are",
     "The highest risks are the gap between recorded test data and live use with our own camera, and landmark "
     "extraction on the Jetson. On recorded unseen signers the recognizer already meets its target (Section 7.5), "
     "and because the device abstains when it is unsure and speaks only after the user confirms, lower accuracy "
     "mainly slows the conversation rather than producing wrong speech. The camera gap is being investigated now, "
     "and landmark extraction will be tested first when the hardware arrives, so that an alternative can be "
     "adopted early if needed."),
]

DELETE = [
    "Recognition works on body and hand landmarks rather than raw video",          # merged into 4.1
    "The English sentence is shown on the touchscreen, where the user can confirm",  # merged into 4.2
    "Running several neural networks at the same time on an embedded module",      # merged into 4.3
]

# Table 8 (risk assessment): (row, column, new text, start of the current text)
RISK_CELLS = [
    (1, 1, "Accuracy with our own camera and users may stay below the ≥ 75% top-1 target; on recorded data v5 "
           "reaches 86.6% on 11 unseen ASL Citizen signers (134 words)", "Accuracy with our own"),
    (1, 3, "Fine-tuning on ASL Citizen (done, v5); merge signs that are spoken the same, such as HURT and PAIN; "
           "fine-tune on recordings from our own camera; abstain when unsure", "Fine-tuning on ASL"),
    (2, 1, "Top-1 accuracy ranges from 79% to 89% across the 11 v5 test signers; at the chosen threshold the "
           "weakest signer gets 12.9% error", "Accuracy differs"),
    (2, 3, "Test with diverse Deaf signers and report accuracy for each; set the threshold on many signers "
           "recorded with our own camera", "Test with diverse"),
    (5, 1, "The first live test of v5 with a laptop webcam was worse than v4; the live pipeline (camera, lighting, "
           "frame rate) differs from the training videos", "The first live test"),
    (5, 3, "Compare the models on saved recordings to find the cause; record a test set with the device camera and "
           "fine-tune on it", "Compare the models"),
    (7, 1, "Recruiting participants and any IRB review may take longer than planned; some words, such as RECEIPT, "
           "are in neither training dataset", "Recruiting participants"),
    (7, 3, "Contact the NJIT ASL community early; start from the draft list of 134 words; record missing signs or "
           "replace them", "Contact the NJIT"),
    (11, 1, "Background noise raises Whisper's word error rate, and larger models may be too slow; on clean speech, "
            "Whisper small had 12.5% error in Turkish (0% English, 2.4% Spanish)", "Background noise"),
    (11, 3, "Directional microphone; voice-activity detection tuned on noisy recordings; model size chosen from the "
            "measured error rate and speed", "Directional microphone"),
    (12, 3, "Test it in the first week after purchase; alternatives are separate pose and hand models run with "
            "TensorRT, or a lower camera resolution", "Test it in the first"),
    (13, 1, "All models may not fit in 8 GB, or the 1.2 s target may be missed; the estimates (about 4.4 GB; "
            "0.71–0.73 s on a 4-core CPU) are favorable but not yet measured on the Jetson", "All models may not"),
    (13, 3, "Reduced precision (FP16 or INT8); load Whisper only while the hearing person speaks; store translations "
            "and audio of template phrases", "Reduced precision"),
]


def update_earlier_sections(b):
    for desc, rel, text in STANDARDS:
        b.delete_paragraph(desc)
        b.set_paragraph(rel, text)
    for prefix, text in PARAGRAPHS:
        b.set_paragraph(prefix, text)
    for prefix in DELETE:
        b.delete_paragraph(prefix)
    t8 = b.table_after_caption("Table 8.")
    for row, col, text, expect in RISK_CELLS:
        b.set_cell(t8, row, col, text, expect=expect)


def build(b):
    pass
