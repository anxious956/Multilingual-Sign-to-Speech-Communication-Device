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

REC_W = [2150, 7210]  # bibliographic record tables: field | details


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


def record(b, caption, rows):
    b.table(caption, REC_W, ["Item", "Details"], rows, bold_first_col=True)


def build(b):
    b.heading(1, "8. Relevant Technical Background")  # title of the ECE 414 assignment
    b.body(
        "This section reviews in detail one research article and the four patents closest to the proposed device, "
        "and explains for each how our proposal differs from it. The article was found with Google Scholar "
        "(https://scholar.google.com) and the patents with Google Patents (https://patents.google.com), using the "
        "terms sign language recognition, sign language translation, isolated sign, pose, camera, speech and "
        "confidence. The patents represent the main approaches: a single camera with cloud processing (Sign-Speak), "
        "multiple cameras with a depth sensor (Avodah), translation inside a video relay service (Sorenson) and "
        "sensor gloves (Bosch). Abstracts are quoted from Google Patents, where the legal status was checked on 26 "
        "October 2026; the article's identifiers were confirmed with the publisher's records. Section 8.3 compares "
        "all of them with the proposed device.")

    # ---------------------------------------------------------------- 8.1 article
    b.heading(2, "8.1 Selected Article: ASL Citizen Dataset")
    record(b, "Bibliographic record of the selected article.", [
        ["Title", "ASL Citizen: A Community-Sourced Dataset for Advancing Isolated Sign Language Recognition"],
        ["Authors", "Aashaka Desai, Lauren Berger, Fyodor O. Minakov, Vanessa Milan, Chinmay Singh, Kriston "
                    "Pumphrey, Richard E. Ladner, Hal Daumé III, Alex X. Lu, Naomi Caselli, Danielle Bragg"],
        ["Published in", "Advances in Neural Information Processing Systems 36 (NeurIPS 2023), Datasets and "
                         "Benchmarks Track, pp. 76893–76907, 2023 {ref:2}"],
        ["ISBN / ISSN", "ISBN 978-1-7138-9911-2 (proceedings volume 36); ISSN 1049-5258"],
        ["DOI", "10.52202/075280-3360 (proceedings); 10.48550/arXiv.2304.05934 (preprint)"],
        ["Links", "https://doi.org/10.52202/075280-3360; https://arxiv.org/abs/2304.05934; dataset: "
                  "https://www.microsoft.com/en-us/research/project/asl-citizen/"],
    ])
    b.body(
        "**Description.** The article introduces ASL Citizen, the first crowdsourced isolated sign language "
        "recognition dataset collected with the consent of its participants. It contains 83,399 videos of 2,731 "
        "ASL signs, recorded by 52 Deaf and hard-of-hearing signers with their own webcams, about 30 videos per "
        "sign; recruitment and consent materials were presented in ASL first, and participants were compensated. "
        "The signers are divided into fixed training, validation and test sets, so test signers are never seen in "
        "training. Two baselines are trained: an appearance model, I3D, a three-dimensional convolutional network "
        "on the video frames, reaches 63.10% top-1 accuracy on the unseen test signers, and a pose model, ST-GCN, "
        "on MediaPipe Holistic keypoints, reaches 59.52%. The authors also show that the source of the training "
        "data matters: on the signs shared with the older WLASL dataset, a model trained on ASL Citizen reaches "
        "74.16% against 8.49% for the same model trained on WLASL. The data may be used for non-commercial "
        "research only.")
    b.body(
        "**Difference from our proposal and how we use it.** ASL Citizen is a dataset and benchmark, not a device. "
        "It is the main training and test data of our recognizer (Section 7.5): our v5 model, fine-tuned on a "
        "134-word service-counter subset, reaches 86.6% top-1 accuracy on the same unseen test signers. The results "
        "are not directly comparable, because the article ranks all 2,731 signs while our device chooses among 134 "
        "words. Our proposal adds what a deployed device needs and the article does not address: a small pose-based "
        "model that runs offline on embedded hardware, calibrated confidence with abstention, accuracy reported for "
        "each signer, and the path from recognized signs to a spoken sentence. Its use case, dictionary look-up, "
        "also differs from ours, a conversation at a service counter.")

    # ---------------------------------------------------------------- 8.2 patents
    b.heading(2, "8.2 Patents")
    b.body(
        "Four patents are reviewed below, from the closest to our design to the most distant. Fig. 11 reproduces "
        "one drawing from each of the three closest.")
    b.figure(os.path.join(FIG, "fig_patent_drawings.png"), 6.2,
             "Drawings reproduced from the reviewed patents. (a) Sign-Speak, FIG. 7: after the user signs, the three "
             "most likely sentences are shown for confirmation {ref:19}. (b) Avodah, FIG. 4: one device between two "
             "people, with sensors, two displays and a speaker {ref:18}. (c) Sorenson, FIG. 3: a video relay "
             "service in which artificial intelligence (AI) servers turn ASL video into voice and voice into "
             "text, with a training station {cite:sorenson}.")

    # Patent 1: Sign-Speak
    b.item_heading("Patent 1: Realtime AI Sign Language Recognition (Sign-Speak)")
    record(b, "Record of Patent 1.", [
        ["Title", "Realtime AI sign language recognition"],
        ["Number", "U.S. Patent No. 12,518,653 B2, granted January 6, 2026 {ref:19}; published as application "
                   "US 2022/0327961 A1 on October 13, 2022"],
        ["Inventor / assignee", "Nikolas Anthony Kelly / Sign-Speak Inc."],
        ["Dates", "Priority May 11, 2020; filed May 11, 2021"],
        ["Legal status", "Active; Google Patents gives January 23, 2043 as the expected expiration"],
        ["Link", "https://patents.google.com/patent/US12518653B2/en"],
    ])
    b.body(
        "**Abstract.** \"A real time sign language recognition method that allows Deaf and Hard of Hearing "
        "individuals to sign into any apparatus with a camera to extract target information (such as a translation "
        "in a target language) is proposed.\"")
    b.body(
        "**Description.** The patent addresses conversations between Deaf signers and non-signers in impromptu "
        "settings where no interpreter is available, and requires \"only a device with internet connection and a "
        "single lens camera\"; at least part of the processing runs on a cloud server. A convolutional pose machine "
        "estimates the body pose and a second pose network the hand keypoints; these are merged into one feature "
        "vector per frame, normalized to the head and shoulders, and a one-dimensional convolutional network splits "
        "the sequence into sign, transition and non-signing regions. Signed passages are matched by nearest "
        "neighbour with dynamic time warping against pre-recorded sentences and, failing that, single signs, with "
        "fingerspelling handled separately; the glosses are translated into English text. One embodiment shows an "
        "\"ASL menu\" of the three most likely sentences for the user to confirm (Fig. 11(a)). The granted claim 1 "
        "is broader than the application: it covers body and hand pose networks, a flattened per-frame feature "
        "vector, a feature queue and its conversion into a target-language output, without requiring a server.")
    b.body(
        "**Difference from our proposal.** Sign-Speak is the closest prior art: both use one ordinary camera, body "
        "and hand pose features, sign splitting and candidates that the user confirms. Our device, however, runs "
        "fully offline and no video leaves it; it uses a trained classifier with calibrated confidence instead of "
        "nearest-neighbour matching; it decides for each sign whether to accept it or show candidates and confirms "
        "every sentence before speaking; and it speaks English, Turkish or Spanish and shows the hearing person's "
        "reply. Because claim 1 describes pose-based recognition in general terms, a pipeline like ours may still "
        "fall within its scope, so a commercial version would need a freedom-to-operate review (Section 6.2).")

    # Patent 2: Avodah
    b.item_heading("Patent 2: Automated Sign Language Translation Using Multiple Input and Output Modalities (Avodah)")
    record(b, "Record of Patent 2.", [
        ["Title", "Automated sign language translation and communication using multiple input and output modalities"],
        ["Number", "U.S. Patent No. 10,489,639 B2, granted November 26, 2019 {ref:18}; continuations include "
                   "US 10,956,725 B2 and US 12,183,123 B2"],
        ["Inventors / assignee", "Michael Menefee, Dallas Nash, Trevor Chandler / Avodah, Inc. (originally Avodah "
                                 "Labs, Inc.)"],
        ["Dates", "Priority February 12, 2018; filed January 25, 2019"],
        ["Legal status", "Active; the four-year maintenance fee was paid in 2023"],
        ["Link", "https://patents.google.com/patent/US10489639B2/en"],
    ])
    b.body(
        "**Abstract.** \"Methods, apparatus and systems for recognizing sign language movements using multiple input "
        "and output modalities. One example method includes capturing a movement associated with the sign language "
        "using a set of visual sensing devices, the set of visual sensing devices comprising multiple apertures "
        "oriented with respect to the subject to receive optical signals corresponding to the movement from "
        "multiple angles, generating digital information corresponding to the movement based on the optical signals "
        "from the multiple angles, collecting depth information corresponding to the movement in one or more planes "
        "perpendicular to an image plane captured by the set of visual sensing devices, producing a reduced set of "
        "digital information by removing at least some of the digital information based on the depth information, "
        "generating a composite digital representation by aligning at least a portion of the reduced set of digital "
        "information, and recognizing the movement based on the composite digital representation.\"")
    b.body(
        "**Description.** The patent describes a device for two-way communication between a signer and a "
        "non-signer. It identifies each person's language and outputs the translation as text, speech or a signing "
        "avatar, face to face (Fig. 11(b): sensors facing each person, two displays and a speaker) or over a "
        "network, with processing \"locally, remotely or both\". The claims focus on capture: several visual "
        "sensors with multiple apertures view the signer from different angles, a depth sensor measures depth to "
        "remove the background, and the aligned views form a three-dimensional representation from which a neural "
        "network recognizes the movement. Dependent claims add eyebrow movements, gaze and blinks, which carry "
        "grammatical information.")
    b.body(
        "**Difference from our proposal.** Avodah's face-to-face layout is close to ours (compare Fig. 11(b) with "
        "Fig. 2), but every independent claim requires multiple camera apertures and a depth sensor, while our "
        "device uses one ordinary RGB camera, which is cheaper and keeps it outside those claims. Avodah also "
        "captures facial grammar and outputs avatars, while we recognize single ASL signs and speak three spoken "
        "languages. Offline operation is optional in Avodah's design and mandatory in ours, and Avodah does not "
        "describe abstaining or confirming before output.")

    # Patent 3: Sorenson
    b.item_heading("Patent 3: Translating Sign Language Content into Word Content and Vice Versa (Sorenson)")
    record(b, "Record of Patent 3.", [
        ["Title", "Methods, systems, and machine-readable media for translating sign language content into word "
                  "content and vice versa"],
        ["Number", "U.S. Patent No. 12,131,586 B2, granted October 29, 2024 {cite:sorenson}"],
        ["Inventors / assignee", "John Carlock, Conrad Maxwell / Sorenson IP Holdings, LLC"],
        ["Dates", "Priority and filing April 9, 2021"],
        ["Legal status", "Active; Google Patents gives February 12, 2042 as the expected expiration"],
        ["Link", "https://patents.google.com/patent/US12131586B2/en"],
    ])
    b.body(
        "**Abstract.** \"Communication systems, methods, and non-transitory machine-readable storage media are "
        "disclosed herein. A communication system may include a communication device configured to receive a video "
        "stream including sign language content and any content indicators associated with the video stream during "
        "a real-time communication session within a single communication device or between a plurality of "
        "communication devices. The communication system may also include a translation engine configured to "
        "automatically translate the sign language content into word content during the real-time communication "
        "session without assistance of a human sign language interpreter. Further, the communication system may be "
        "configured to output the word content translation to a communication device during the real-time "
        "communication session.\"")
    b.body(
        "**Description.** Sorenson provides video relay services, in which a Deaf person signs over video to an "
        "interpreter who voices the call. The patent replaces or assists that interpreter with a translation "
        "engine that divides the video into sign segments, matches each with stored videos linked to words, and "
        "uses context: the words already translated and \"content indicators\" such as facial expressions and body "
        "language. It works on a single phone, between networked devices, or in a relay service whose servers turn "
        "ASL video into voice and voice into text (Fig. 11(c)), with a training station that monitors sessions and "
        "updates the engine.")
    b.body(
        "**Difference from our proposal.** The patent shows that a major relay provider is pursuing automatic "
        "translation, which confirms the commercial interest in the field. Its setting is a remote relay call, "
        "while ours is a face-to-face conversation at a counter; it aims at continuous translation with context, "
        "which is more ambitious than our single-sign vocabulary, and relies on servers, while our device works "
        "alone and offline. It describes no confidence threshold or confirmation step; in our device the Deaf user "
        "confirms every sentence before it is spoken.")

    # Patent 4: Bosch
    b.item_heading("Patent 4: System and Method for Automated Sign Language Recognition (Bosch)")
    record(b, "Record of Patent 4.", [
        ["Title", "System and method for automated sign language recognition"],
        ["Number", "U.S. Patent No. 10,109,219 B2, granted October 23, 2018 {ref:20}; published as application "
                   "US 2016/0307469 A1; related EP 3284019 B1, CN 107690651 B, WO 2016/168591 A1"],
        ["Inventors / assignee", "Zhengyu Zhou, Tobias Menne, Kehuang Li, Kui Xu, Zhe Feng, Chin-Hui Lee / Robert "
                                 "Bosch GmbH"],
        ["Dates", "Priority April 16, 2015; filed April 15, 2016"],
        ["Legal status", "Active; the eight-year maintenance fee was paid in April 2026"],
        ["Link", "https://patents.google.com/patent/US10109219B2/en"],
    ])
    b.body(
        "**Abstract.** \"A method for sign language recognition includes receiving, with an input device, an input "
        "based on a plurality of hand movements and postures of a user that correspond to a sequence of signs, "
        "extracting a plurality of features from the input corresponding to the plurality of hand movements and "
        "postures, identifying, a start of the sequence of signs in the input based on a first set of features in "
        "the plurality of features and a first Hidden Markov Model (HMM) stored in the memory and identifying a first "
        "sign in the input based on a second set of features in the plurality of features and a second HMM stored "
        "in the memory. The method also includes generating an output corresponding to the first sign from the "
        "input.\"")
    b.body(
        "**Description.** The patent applies speech recognition methods to continuous sign language, mainly from "
        "digital gloves that measure the movements and angles of both hands. Each sign is modeled by a hidden "
        "Markov model, and separate models describe the movement before, between and after signs; together with a "
        "language model they form a decoding network, so a whole phrase can be recognized without pauses. The "
        "dominant and non-dominant hands are treated separately, which allows a simpler glove on the non-dominant "
        "hand. The granted claim 1 requires separate inputs for the two hands, a model that detects the start of a "
        "sign sequence and a second one that identifies the first sign.")
    b.body(
        "**Difference from our proposal.** Bosch relies on wearable sensors, while our device needs nothing worn, "
        "which matches the Deaf users surveyed, of whom only 38% were comfortable with wearables {ref:1}. Bosch uses "
        "hidden Markov models, while we use a neural network on body and hand landmarks; its transition models "
        "address signing without pauses, which we handle with a rest pose and candidate cuts scored by the "
        "recognizer (Section 7.3). Its system is one-way and does not describe abstention, confirmation or "
        "multilingual speech.")
    b.body(
        "**Expired patent.** Hitachi's U.S. Patent No. 5,887,069 {ref:21}, granted in 1999, recognizes sign "
        "language from data gloves or a camera by pattern matching and adds the signer's emotion to synthesized "
        "speech; it is expired and free to use, and our device differs in using learned models, one ordinary "
        "camera, abstention, confirmation and several output languages.")

    # ---------------------------------------------------------------- 8.3 comparison
    b.heading(2, "8.3 Originality and Comparison")
    b.body(
        "Table 22 compares the reviewed patents with the proposed device. Each feature of our design exists "
        "somewhere in the prior art: a single camera in Sign-Speak and Sorenson, a two-way device in Avodah, user "
        "confirmation in Sign-Speak, and several output languages in Avodah. No reviewed system combines them, and "
        "none decides from a calibrated confidence when to abstain. The originality of our proposal lies in this "
        "combination, fully offline processing with one ordinary camera, calibrated abstention with confirmation of "
        "every sentence, and multilingual speech with a reply channel in one stand-alone device, and in an "
        "evaluation that reports accuracy for each signer. Pose-based recognition itself is claimed by the granted "
        "Sign-Speak patent, which is reflected in the legal constraints of Section 6.2.")
    nd = "Not described"
    b.table("Comparison of the reviewed patents with the proposed device.",
            [1590, 1300, 1300, 1300, 1290, 1290, 1290],
            ["Feature", "Sign-Speak {ref:19}", "Avodah {ref:18}", "Sorenson {cite:sorenson}", "Bosch {ref:20}",
             "Hitachi {ref:21}", "Proposed device"],
            [["Input", "One camera", "Several cameras and a depth sensor", "Video from one device",
              "Gloves (camera possible)", "Data gloves or camera", "One RGB camera"],
             ["Where processing runs", "Server required", "Local, remote or both", "Phone or relay servers",
              "Local processor", "Local computer", "On the device, fully offline"],
             ["Recognition method", "Pose keypoints, nearest neighbour with time warping",
              "Neural network on a 3D composite", "Matching to stored videos with context",
              "Hidden Markov models", "Pattern matching", "Pose landmarks, neural network"],
             ["Calibrated confidence, abstains when unsure", nd, nd, nd, nd, nd, "Yes"],
             ["User confirms before output", "Yes, menu of three sentences", nd, nd, nd, nd,
              "Yes, every sentence"],
             ["Output", "Text", "Speech, text or avatar", "Voice or text", "Text or audio",
              "Text or speech with emotion", "Speech in EN, TR, ES"],
             ["Reply from the hearing person", nd, "Yes", "Yes, voice to text", nd, nd, "Yes, speech to text"],
             ["Legal status (Oct. 2026)", "Active to 2043", "Active", "Active to 2042", "Active", "Expired", "—"]],
            bold_first_col=True, shade_rows=())
