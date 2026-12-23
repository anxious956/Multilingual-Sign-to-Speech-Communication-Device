"""Text, tables and references of proposal Section 8, Relevant Technical Background (review of articles and
patents), used by
tools/build_proposal.py. Markup as in section7_content.py.

Bibliographic data checked on 26 Oct 2026: patents on Google Patents (title, number, abstract, dates, legal status;
abstracts are quoted verbatim), articles through Crossref and DataCite (DOI, ISBN, pages).
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")

REFERENCES = {
    "sorenson": "Carlock, J., and Maxwell, C. Methods, systems, and machine-readable media for translating sign "
                "language content into word content and vice versa. *U.S. Patent* No. 12,131,586 B2, 2024.",
}

def update_earlier_sections(b):
    """Reference list: granted numbers for [19] and [20], verified pages and DOIs for [1] and [2]; Section 6.2:
    the freedom-to-operate point raised by the review of the Sign-Speak patent."""
    b.replace_text("1.\tTran", "(ASSETS ’23), New York, NY, USA, 2023.", "(ASSETS ’23), 1–7, New York, NY, USA, 2023.")
    b.replace_text("2.\tDesai", ", 36 (Datasets and Benchmarks Track), 2023. arXiv:2304.05934.",
                   ", 36 (Datasets and Benchmarks Track), 76893–76907, 2023. doi:10.52202/075280-3360.")
    b.replace_text("19.\tKelly", "U.S. Patent Application Publication", "U.S. Patent")
    b.replace_text("19.\tKelly", " No. 2022/0327961 A1, 2022.",
                   " No. 12,518,653 B2, 2026 (published as application No. 2022/0327961 A1, 2022).")
    b.replace_text("20.\tZhou", "U.S. Patent Application Publication", "U.S. Patent")
    b.replace_text("20.\tZhou", " No. 2016/0307469 A1, 2016.",
                   " No. 10,109,219 B2, 2018 (published as application No. 2016/0307469 A1, 2016).")
    b.replace_text("Legal and regulatory constraints.", "and safety certification (Section 6.1).",
                   "and safety certification (Section 6.1). It would also need a freedom-to-operate review of the "
                   "active patents in Section 8, in particular the granted Sign-Speak patent [19], whose main claim "
                   "covers pose-based sign recognition in general terms.")


def build(b):
    b.heading(1, "8. Relevant Technical Background")  # title of the ECE 414 assignment
    b.body(
        "This section reviews one research article, found with Google Scholar (https://scholar.google.com), and the "
        "four patents closest to the proposed device, found with Google Patents (https://patents.google.com), and "
        "explains how our proposal differs from each. Abstracts are quoted from Google Patents, where the legal "
        "status was checked on 26 October 2026.")

    # ---------------------------------------------------------------- 8.1 article
    b.heading(2, "8.1 Selected Article: ASL Citizen Dataset")
    b.body(
        "**Record.** \"ASL Citizen: A Community-Sourced Dataset for Advancing Isolated Sign Language Recognition\", "
        "by A. Desai, L. Berger, F. O. Minakov, V. Milan, C. Singh, K. Pumphrey, R. E. Ladner, H. Daumé III, "
        "A. X. Lu, N. Caselli and D. Bragg; *Advances in Neural Information Processing Systems* 36 (NeurIPS 2023), "
        "Datasets and Benchmarks Track, pp. 76893–76907 {ref:2}; International Standard Book Number (ISBN) 978-1-7138-9911-2; Digital Object Identifier (DOI) 10.52202/075280-3360; "
        "https://arxiv.org/abs/2304.05934.", indent=False)
    b.body(
        "**Description and difference.** The article introduces the first crowdsourced isolated-sign dataset "
        "collected with participants' consent: 83,399 webcam videos of 2,731 ASL signs from 52 Deaf and "
        "hard-of-hearing signers, split so that test signers are never seen in training. Its baselines reach 63.10% "
        "top-1 accuracy with a video model (Inflated 3D ConvNet, I3D) and 59.52% with a pose model (Spatial-Temporal Graph Convolutional Network, ST-GCN) on MediaPipe keypoints. ASL Citizen is a dataset, not a device; it is the main "
        "training and test data of our recognizer, whose v5 model reaches 86.6% top-1 accuracy on a 134-word "
        "service-counter subset for the same unseen signers (not directly comparable, since the article ranks all "
        "2,731 signs). Our proposal adds what a deployed device needs: an offline model on embedded hardware, "
        "calibrated abstention, per-signer accuracy and the path from signs to a spoken sentence.")

    # ---------------------------------------------------------------- 8.2 patents
    b.heading(2, "8.2 Patents")

    # Patent 1: Sign-Speak
    b.item_heading("Patent 1: Realtime AI Sign Language Recognition (Sign-Speak)")
    b.body(
        "**Record.** U.S. Patent No. 12,518,653 B2 {ref:19}, filed May 11, 2021 (priority May 11, 2020), granted "
        "January 6, 2026; inventor N. A. Kelly; assignee Sign-Speak Inc.; active, expected to expire in 2043; "
        "https://patents.google.com/patent/US12518653B2/en.", indent=False)
    b.body(
        "**Abstract.** \"A real time sign language recognition method that allows Deaf and Hard of Hearing "
        "individuals to sign into any apparatus with a camera to extract target information (such as a translation "
        "in a target language) is proposed.\"", indent=False)
    b.body(
        "**Description and difference.** The patent targets impromptu conversations without an interpreter and "
        "needs \"only a device with internet connection and a single lens camera\", with processing on a cloud "
        "server. Body and hand pose networks give a feature vector per frame, a one-dimensional convolutional "
        "network splits the signing, and signs are matched by nearest neighbour against pre-recorded examples; one "
        "embodiment shows the three most likely sentences for the user to confirm. It is the closest prior art, "
        "but our device runs fully offline, uses a classifier with calibrated confidence, decides for each sign "
        "whether to accept it or show candidates, confirms every sentence before speaking, and speaks three "
        "languages with a reply channel. Because claim 1 covers pose-based recognition in general terms, a "
        "commercial version would need a freedom-to-operate review (Section 6.2). The patent also shows that "
        "confirmation by the user already exists in the prior art, so our originality rests on combining it "
        "with offline processing and calibrated abstention, not on confirmation alone.")

    # Patent 2: Avodah
    b.item_heading("Patent 2: Automated Sign Language Translation Using Multiple Input and Output Modalities (Avodah)")
    b.body(
        "**Record.** U.S. Patent No. 10,489,639 B2 {ref:18}, filed January 25, 2019 (priority February 12, 2018), "
        "granted November 26, 2019; inventors M. Menefee, D. Nash and T. Chandler; assignee Avodah, Inc.; active; "
        "https://patents.google.com/patent/US10489639B2/en.", indent=False)
    b.body(
        "**Abstract.** \"Methods, apparatus and systems for recognizing sign language movements using multiple input "
        "and output modalities. One example method includes capturing a movement associated with the sign language "
        "using a set of visual sensing devices, the set of visual sensing devices comprising multiple apertures "
        "oriented with respect to the subject to receive optical signals corresponding to the movement from "
        "multiple angles, … collecting depth information corresponding to the movement …, and recognizing the "
        "movement based on the composite digital representation.\"", indent=False)
    b.body(
        "**Description and difference.** The patent describes one device between a signer and a non-signer that "
        "outputs text, speech or a signing avatar, processing \"locally, remotely or both\". Its claims require "
        "several camera apertures and a depth sensor that together build a three-dimensional representation, and "
        "dependent claims add facial grammar such as eyebrow movements and gaze. Its face-to-face layout is close to "
        "ours, but our device uses one ordinary RGB camera, which is cheaper and outside those claims; it is "
        "always offline rather than optionally; and it abstains when unsure and asks for confirmation before "
        "speaking, which Avodah does not describe. Avodah shows what extra sensors buy, namely depth and facial "
        "grammar; our design accepts a smaller vocabulary of isolated signs in exchange for one low-cost camera, "
        "a smaller enclosure and no network connection.")

    # Patent 3: Sorenson
    b.item_heading("Patent 3: Translating Sign Language Content into Word Content and Vice Versa (Sorenson)")
    b.body(
        "**Record.** U.S. Patent No. 12,131,586 B2 {cite:sorenson}, filed April 9, 2021, granted October 29, 2024; "
        "inventors J. Carlock and C. Maxwell; assignee Sorenson IP Holdings, LLC; active, expected to expire in "
        "2042; https://patents.google.com/patent/US12131586B2/en.", indent=False)
    b.body(
        "**Abstract.** \"Communication systems, methods, and non-transitory machine-readable storage media are "
        "disclosed herein. A communication system may include a communication device configured to receive a video "
        "stream including sign language content … The communication system may also include a translation engine "
        "configured to automatically translate the sign language content into word content during the real-time "
        "communication session without assistance of a human sign language interpreter. …\"", indent=False)
    b.body(
        "**Description and difference.** Sorenson runs video relay services, in which an interpreter voices a "
        "Deaf caller's signing. The patent assists or replaces that interpreter with an engine that splits the "
        "video into sign segments, matches them with stored videos linked to words and uses context such as facial "
        "expressions, on a phone or on relay servers. It shows that a major relay provider is pursuing automatic "
        "translation. Its setting is a remote call and it relies on servers, while our device is a stand-alone, "
        "offline aid for face-to-face conversations; it aims at continuous translation, more ambitious than our "
        "single-sign vocabulary, but describes no confidence threshold or confirmation step. It confirms that "
        "established interpreting providers see a market for automatic sign translation.")

    # Patent 4: Bosch
    b.item_heading("Patent 4: System and Method for Automated Sign Language Recognition (Bosch)")
    b.body(
        "**Record.** U.S. Patent No. 10,109,219 B2 {ref:20}, filed April 15, 2016 (priority April 16, 2015), granted "
        "October 23, 2018; inventors Z. Zhou, T. Menne, K. Li, K. Xu, Z. Feng and C.-H. Lee; assignee Robert Bosch "
        "GmbH; active; https://patents.google.com/patent/US10109219B2/en.", indent=False)
    b.body(
        "**Abstract.** \"A method for sign language recognition includes receiving, with an input device, an input "
        "based on a plurality of hand movements and postures of a user that correspond to a sequence of signs, "
        "extracting a plurality of features from the input …, identifying, a start of the sequence of signs in the "
        "input based on a first set of features … and a first Hidden Markov Model (HMM) stored in the memory and "
        "identifying a first sign in the input based on a second set of features … and a second HMM stored in the "
        "memory. …\"", indent=False)
    b.body(
        "**Description and difference.** The patent applies speech recognition methods to continuous signing "
        "captured mainly by digital gloves: each sign is a hidden Markov model, further models describe the "
        "movement between signs, and a language model joins them so that phrases are recognized without pauses. "
        "Our device needs nothing worn, which suits the Deaf users surveyed, of whom only 38% were comfortable with "
        "wearables {ref:1}; it uses a neural network on camera landmarks and a rest pose between signs, and unlike "
        "Bosch's one-way system it abstains, asks for confirmation and speaks several languages.")

    # ---------------------------------------------------------------- 8.3 comparison
    b.heading(2, "8.3 Originality and Comparison")
    b.body(
        "Table {tab:patcmp} compares the reviewed patents with the proposed device. Each feature of our design "
        "exists somewhere in the prior art, but no reviewed system combines them: fully offline processing with "
        "one ordinary camera, calibrated abstention, confirmation of every sentence, and multilingual speech with "
        "a reply channel in one stand-alone device.")
    nd = "No"
    b.table("Comparison of the reviewed patents with the proposed device.",
            [2060, 1460, 1460, 1460, 1460, 1460],
            ["Feature", "Sign-Speak {ref:19}", "Avodah {ref:18}", "Sorenson {cite:sorenson}", "Bosch {ref:20}",
             "Proposed device"],
            [["Input", "One camera", "Several cameras, depth sensor", "Video from one device", "Gloves",
              "One RGB camera"],
             ["Processing", "Server", "Local or remote", "Phone or servers", "Local", "On device, offline"],
             ["Method", "Pose, nearest neighbour", "Neural network, 3D", "Video matching", "Hidden Markov models",
              "Pose, neural network"],
             ["Abstains when unsure", nd, nd, nd, nd, "Yes"],
             ["Confirmation before output", "Menu of three", nd, nd, nd, "Every sentence"],
             ["Output", "Text", "Speech, text, avatar", "Voice or text", "Text or audio", "Speech in three languages"],
             ["Reply channel", nd, "Yes", "Yes", nd, "Yes"]],
            bold_first_col=True, key="patcmp")
