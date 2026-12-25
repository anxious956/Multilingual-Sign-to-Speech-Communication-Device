"""Turn recognised signs into an English sentence for the user to confirm (Goal 2, step 1).

Reads the hand-off format of Goal 1 (docs/TASKS.md, `live_demo.py --jsonl`): the signs of one stretch of
signing, each with up to 5 candidates. Short phrase templates with slots (a thing, a place, an action, a
time ...) give the sentence. Signs in either order are accepted where ASL allows it (WHERE BATHROOM,
BATHROOM WHERE).

Nothing here is meant to be spoken directly: the result is a proposal for the confirmation screen.
  - A sign Goal 1 was not sure about (abstain) is listed in "unsure" with its candidates, status "choose".
  - Sign sequences without a template are not guessed: the words are returned as they are, source "words"
    (this is where the small language model will come in).
  - Other readings, from the other candidates of unsure or easily confused signs, are in "alternatives".

Usage:
    python src/sentence_builder.py where bathroom
    python src/sentence_builder.py --jsonl results.jsonl --out sentences.jsonl
"""
import argparse
import functools
import itertools
import json
import re

# ---- Vocabulary ----

# signs spoken the same way; also the Kaggle names of v1-v4
SAME_WORD = {"toilet": "bathroom", "restroom": "bathroom", "price": "cost", "hurt": "pain", "store": "shop",
             "minemy": "my", "yourself": "you", "callonphone": "call", "cards": "creditcard"}

# signs v5 mixes up that mean different things (docs/GOAL1_LOG.md): offered as alternatives even when accepted
CONFUSED = {"good": "thankyou", "thankyou": "good", "today": "now", "now": "today"}

SPELLING = {"thankyou": "thank you", "dontknow": "don't know", "creditcard": "credit card", "excuse": "excuse me",
            "ok": "OK", "me": "I", "shop": "store", "numbers": "number"}

COUNT = "ticket bag phone car bus train door office doctor nurse hospital appointment interpreter problem " \
        "bathroom shop creditcard numbers address email coffee drink".split()  # a ticket, an interpreter
MASS = "water food medicine money help time".split()                           # some water, help
PEOPLE = "mother father friend family".split()                                 # my mother
STAFF = "doctor nurse interpreter".split()
RIDES = "bus train".split()
VENUES = "office shop hospital bathroom".split()                               # they open and close
OWN = "ticket phone car bag creditcard appointment email medicine".split()     # a problem with my ...
PAIRS = {("bus", "ticket"): "bus ticket", ("train", "ticket"): "train ticket", ("phone", "numbers"): "phone number",
         ("email", "address"): "email address", ("doctor", "appointment"): "doctor's appointment"}  # in either order
PLACES = "bathroom office hospital shop door bus train car doctor nurse".split()
QUALITIES = "big small cheap expensive different good bad important nice".split()
STATES = {w: w for w in "sick hungry thirsty ready deaf hearing fine good sorry".split()}
STATES.update(ok="OK", pain="in pain")
NO_TIME = "excuse sorry welcome how why when what who right same minute time bye".split()  # no time added to these alone
TIMES = {"today": "today", "tomorrow": "tomorrow", "yesterday": "yesterday", "now": "now", "later": "later",
         "soon": "soon", "morning": "in the morning", "afternoon": "in the afternoon", "night": "at night"}

# base form: (past, participle, may take a thing, may stand alone)
VERBS = {"buy": ("bought", "bought", True, False), "sell": ("sold", "sold", True, False),
         "change": ("changed", "changed", True, False), "find": ("found", "found", True, False),
         "get": ("got", "gotten", True, False), "take": ("took", "taken", True, False),
         "open": ("opened", "opened", True, False), "close": ("closed", "closed", True, False),
         "drink": ("drank", "drunk", True, True), "eat": ("ate", "eaten", False, True),
         "call": ("called", "called", True, True), "pay": ("paid", "paid", False, True),
         "leave": ("left", "left", False, True), "wait": ("waited", "waited", False, True),
         "stay": ("stayed", "stayed", False, True), "start": ("started", "started", False, True),
         "finish": ("finished", "finished", False, True), "sign": ("signed", "signed", False, True), "write": ("wrote", "written", False, False),
         "meet": ("met", "met", False, False),
         "come": ("came", "come", False, True), "go": ("went", "gone", False, True)}


TODAY_PART = {"morning": "this morning", "afternoon": "this afternoon", "night": "tonight"}


def plural(noun):
    if noun.endswith("y") and noun[-2] not in "aeiou":
        return noun[:-1] + "ies"
    return noun + ("es" if noun.endswith("s") else "s")


def spell(word):
    return SPELLING.get(word, word)


def pair(w):
    """bus ticket, phone number: two signs for one thing"""
    return PAIRS.get(tuple(w[:2])) or PAIRS.get(tuple(w[1::-1])) if len(w) > 1 else None


def with_article(phrase):
    return ("an " if phrase[0] in "aeiou" else "a ") + phrase


# ---- Slots: each yields (signs used, English text[, grammatical person]) for the signs starting at w[0] ----

def slot_owned(w):
    """my bag, your address"""
    if w and w[0] in ("my", "your") and pair(w[1:]):
        yield 3, f"{w[0]} {pair(w[1:])}"
    if len(w) > 1 and w[0] in ("my", "your") and w[1] in COUNT + MASS + PEOPLE:
        yield 2, f"{w[0]} {spell(w[1])}"


def slot_thing(w):
    """a coffee, some water, a big bag, more water, my bag"""
    yield from slot_owned(w)
    if pair(w):
        yield 2, with_article(pair(w))
    for quality, noun in ([(w[0], w[1]), (w[1], w[0])] if len(w) > 1 else []):  # BIG BAG or BAG BIG
        if noun not in COUNT + MASS or noun == "help" and quality != "more":
            continue
        name = spell(noun)
        if quality in QUALITIES and noun == "time":
            yield 2, with_article(f"{quality} time")
        elif quality in QUALITIES:
            yield 2, f"some {quality} {name}" if noun in MASS else with_article(f"{quality} {name}")
        elif quality == "same":
            yield 2, f"the same {name}"
        elif quality == "more" or quality == "less" and noun in MASS:
            yield 2, f"{quality} {name if noun in MASS + ['coffee'] else plural(name)}"
    if w and w[0] in COUNT:
        yield 1, with_article(spell(w[0]))
    elif w and w[0] in MASS:
        yield 1, {"help": "help", "time": "more time"}.get(w[0], "some " + w[0])
    elif w and w[0] in PEOPLE:
        yield 1, "my " + w[0]


def slot_the(w):
    """the coffee, my bag, my mother"""
    yield from slot_owned(w)
    if pair(w):
        yield 2, ("my " if "appointment" in w[:2] else "the ") + pair(w)
    if w and w[0] in COUNT + MASS and w[0] not in ("help", "time"):
        yield 1, "the " + spell(w[0])
    elif w and w[0] in PEOPLE:
        yield 1, "my " + w[0]
    n = 2 if len(w) > 2 and w[0] in ("my", "your") else 1
    if len(w) > n and w[n - 1] in PEOPLE and w[n] in OWN:  # MY MOTHER MEDICINE
        yield n + 1, f"{w[0] if n == 2 else 'my'} {w[n - 1]}'s {spell(w[n])}"


def slot_yours(w):
    """your mother"""
    if len(w) > 1 and w[0] == "your" and w[1] in PEOPLE:
        yield 2, "your " + w[1]


def slot_kind(w):
    """a cheap bag, a different medicine: any that fits, not one we both know"""
    yield from (x for x in slot_thing(w) if x[0] == 2 and set(w[:2]) & set(QUALITIES))


def slot_place(w):
    if w and w[0] in PLACES:
        yield 1, "the " + spell(w[0])


def slot_family(w):
    """my mother, with or without MY"""
    n = 2 if len(w) > 1 and w[0] == "my" else 1
    if w and w[n - 1] in PEOPLE:
        yield n, "my " + w[n - 1], 3


def slot_someone(w):
    """A subject that was really signed"""
    yield from (x for x in slot_subject(w) if x[0])


def slot_trouble(w):
    """What a problem is with: my ticket, the bathroom"""
    yield from slot_owned(w)
    if pair(w):
        yield 2, "my " + pair(w)
    if w and w[0] in OWN:
        yield 1, "my " + spell(w[0])
    elif w and w[0] in COUNT and w[0] not in STAFF + ["problem"]:
        yield 1, "the " + spell(w[0])


def info(own):
    """Something that is written down or asked for: name, address, phone number, email"""
    def slot(w):
        n = 1 if w and w[0] in ("my", "your") else 0
        whose = w[0] if n else own
        if pair(w[n:]) in ("phone number", "email address"):
            yield n + 2, f"{whose} {pair(w[n:])}"
        if len(w) > 1 and w[0] in STAFF and w[1] == "name":
            yield 2, f"the {w[0]}'s name"
        if len(w) > n and w[n] in ("name", "address", "numbers", "email"):
            yield n + 1, f"{whose} {'email address' if w[n] == 'email' else spell(w[n])}"
    return slot


def slot_things(w):
    """What a shop sells: tickets, coffee"""
    if pair(w):
        yield 2, plural(pair(w))
    if w and w[0] in COUNT + MASS and w[0] not in STAFF + PLACES + ["help", "time", "problem", "appointment"]:
        yield 1, w[0] if w[0] in MASS + ["coffee"] else plural(spell(w[0]))


def slot_bare(w):
    """For X, NOT Y: coffee, water, a ticket"""
    if w and w[0] in ("water", "coffee", "medicine"):
        yield 1, w[0]
    else:
        yield from (x for x in slot_thing(w) if w[0] not in ("time", "help"))


def slot_order(w):
    """What people ask for with only a PLEASE: a big coffee, more water"""
    for used, text in slot_thing(w):
        if set(w[:used]) & {"coffee", "water", "medicine", "ticket", "bag", "drink", "food"}:
            yield used, text


def slot_booking(w):
    if pair(w) and pair(w) != "phone number" and pair(w) != "email address":
        yield 2, with_article(pair(w))
    if w and w[0] in ("ticket", "appointment"):
        yield 1, with_article(w[0])


def slot_day(w):
    if len(w) > 1 and w[0] in ("today", "tomorrow") and w[1] in ("morning", "afternoon", "night"):
        yield 2, TODAY_PART[w[1]] if w[0] == "today" else " ".join(w[:2])
    if w and w[0] in ("today", "tomorrow"):
        yield 1, w[0]


def slot_more(w):
    if "more" in w[:2]:
        yield from (x for x in slot_thing(w) if x[0] == 2)


def slot_subject(w):
    """Who the sentence is about; the signer when nobody is named."""
    for sign, text, person in (("me", "I", 1), ("he", "he", 3), ("she", "she", 3), ("we", "we", 2), ("they", "they", 2)):
        if w and w[0] == sign:
            yield 1, text, person
    if len(w) > 1 and w[0] == "my" and w[1] in PEOPLE:
        yield 2, "my " + w[1], 3
    if w and w[0] in PEOPLE:
        yield 1, "my " + w[0], 3
    yield 0, "I", 1


def action(w, form):
    """Actions with their object; form 0 = base (pay), 1 = past (paid), 2 = participle (paid)."""
    for n, thing in slot_thing(w):  # the thing first: TICKET BUY
        if len(w) > n and w[n] in ("buy", "change", "find", "get"):
            for used, text in action([w[n]] + w[:n], form):
                if used == n + 1:
                    yield used, text
    if not w or w[0] not in VERBS:
        return
    verb, (past, participle, takes_thing, alone) = w[0], VERBS[w[0]]
    said = (verb, past, participle)[form]
    rest = w[1:]
    if verb == "pay" and rest and rest[0] in ("creditcard", "money"):
        yield 2, said + (" by credit card" if rest[0] == "creditcard" else " in cash")
    if verb == "go":
        for n, place in slot_place(rest):
            yield 1 + n, ("been" if form == 2 else said) + " to " + place
    if verb == "meet":
        if rest and rest[0] == "you":
            yield 2, said + " you"
        for n, person in slot_the(rest):
            if rest[n - 1] in STAFF + PEOPLE:
                yield 1 + n, f"{said} {person}"
    if verb == "write":
        for n, what in info("the")(rest):
            yield 1 + n, f"{said} {what}"
        yield 1, said + " it down"
    if verb in ("stay", "wait", "come", "sign", "eat", "drink", "pay") and rest and rest[0] == "here":
        yield 2, said + " here"
    if verb == "change":
        for n, own in info("my")(rest):
            yield 1 + n, f"{said} {own}"
        if rest and rest[0] in ("appointment", "ticket") or pair(rest) and pair(rest) != "phone number":
            n = 2 if pair(rest) else 1
            yield 1 + n, f"{said} my {pair(rest) or rest[0]}"
    if takes_thing:
        slot = slot_the if verb in ("find", "open", "close", "call") else slot_thing
        for n, thing in slot(rest):
            if verb == "call" and rest[0] in MASS or verb in ("find", "open", "close") and rest[0] == "time":
                continue
            if verb in ("buy", "sell", "change") and set(rest[:n]) & set(PEOPLE):
                continue
            yield 1 + n, f"{said} {thing}"
    if alone:
        yield 1, said


def words_slot(table):
    return lambda w: ((1, table[w[0]]),) if w and w[0] in table else ()


def some_actions(verbs):
    """Actions with these verbs only; the thing may come first (TICKET BUY)"""
    return lambda w: (x for x in action(w, 0) if set(w[:x[0]]) & set(verbs.split()))


SLOTS = {"thing": slot_thing, "the": slot_the, "place": slot_place, "who": slot_subject,
         "do": lambda w: action(w, 0), "did": lambda w: action(w, 1), "done": lambda w: action(w, 2),
         "family": slot_family, "someone": slot_someone, "trouble": slot_trouble, "myinfo": info("my"),
         "info": info("the"), "things": slot_things, "bare": slot_bare, "booking": slot_booking, "day": slot_day,
         "more": slot_more, "order": slot_order, "yours": slot_yours, "kind": slot_kind, "errand": some_actions("buy change get eat pay"),
         "spot": words_slot({x: spell(x) for x in PLACES}), "item": words_slot({x: spell(x) for x in COUNT + ["medicine"]}),
         "turn": words_slot({"left": "left", "right": "right", "up": "upstairs", "down": "downstairs"}),
         "side": words_slot({"left": "on the left", "right": "on the right"}),
         "floor": words_slot({"up": "upstairs", "down": "downstairs"}),
         "more_so": words_slot({"big": "bigger", "small": "smaller", "cheap": "cheaper"}),
         "size": words_slot({x: x for x in "small big cheap different good".split()}),
         "count": words_slot({x: spell(x) for x in COUNT}), "owned": slot_owned, "staff": words_slot({x: "the " + x for x in STAFF}),
         "ride": words_slot({x: x for x in RIDES}), "venue": words_slot({x: "the " + spell(x) for x in VENUES}),
         "medic": words_slot({x: "a " + x for x in ("doctor", "nurse")}),
         "since": words_slot({k: TIMES[k] for k in ("today", "yesterday", "morning", "afternoon", "night")}),
         "feeling": words_slot({k: STATES[k] for k in ("sick", "hungry", "thirsty", "deaf", "hearing", "pain")}),
         "state": words_slot(STATES), "quality": words_slot({q: q for q in QUALITIES}),
         "when": words_slot({k: v for k, v in TIMES.items() if k != "yesterday"}),
         "way": words_slot({"left": "on the left", "right": "on the right", "near": "near here", "far": "far away",
                            "here": "here", "there": "there", "up": "upstairs", "down": "downstairs"})}

# ---- Templates: "signs -> sentence"; the first that fits all signs is used ----
# "/" separates orders with the same meaning. [a|b|c] = I / you, we, they / he, my mother; [a|b] = others / he.

TEMPLATES = """
no problem -> No problem.
not problem / problem not -> It is not a problem.
{ride} not come / {ride} come not -> The {ride} is not coming.
{staff} not come / {staff} come not -> {staff} is not coming.
{ride} slow / slow {ride} -> The {ride} is slow.
{ride} {who} take / {who} take {ride} -> {who} [am|are|is] taking the {ride}.
{ride} which take / which {ride} take / {ride} which me take / which {ride} me take -> Which {ride} do I take?
which {spot} go / which {spot} me go / {spot} which go / {spot} which me go / go which {spot} / me go which {spot} -> Which {spot} do I go to?
bus stop near -> Is the bus stop near here?
bus stop near {place} -> Is the bus stop near {place}?
bus stop far -> Is the bus stop far away?
{place} near where / {place} near here where / where {place} near / where near {place} / near {place} where -> Where is the nearest {spot}?
go {turn} / me go {turn} -> Do I go {turn}?
go there / me go there -> I am going there.
how go there / go there how / how me go there / how go / go how -> How do I get there?
{the} {floor} {side} / {the} {side} {floor} -> {the} is {floor} {side}.
{the} up down -> Is {the} upstairs or downstairs?
up down -> Is it upstairs or downstairs?
{place} how far / how far {place} / {place} far how -> How far is {place}?
how far / far how -> How far is it?
{family} come {ride} / {family} come car -> {family} is coming by {way_there}.
door close / close door / door close please / you close door -> Can you close the door?
stop here -> Please stop here.
stop there -> Please stop there.
wait here / me wait here where -> Do I wait here?
wait there -> Do I wait there?
you wait here -> Can you wait here?
stay here -> Can I stay here?
{someone} stay here -> {someone} [am|are|is] staying here.
find {owned} -> I am looking for {owned}.

{yours} how / how {yours} -> How is {yours}?
{yours} {state} -> Is {yours} {state}?
{yours} come / {yours} come {when} -> Is {yours} coming {when}?
{yours} name what / what {yours} name / {yours} what name -> What is {yours}'s name?
{family} how / how {family} -> How is {family}?
nice name / name nice / your name nice -> That is a nice name.
you nice -> You are nice.
{someone} nice -> {someone} [am|are|is] nice.
he {family} -> He is {family}.
he my doctor -> He is my doctor.
he doctor -> He is a doctor.
he nurse -> He is a nurse.
he interpreter -> He is an interpreter.
who he / he who -> Who is he?
who they / they who -> Who are they?
who come / come who -> Who is coming?
who know sign / who understand sign / who sign -> Who knows sign language?
who help / who help me -> Who can help me?
you understand sign -> Do you understand sign language?
you help {family} / help {family} -> Can you help {family}?
you come / you come {when} -> Are you coming {when}?
you go {place} -> Are you going to {place}?
you leave / you leave {when} -> Are you leaving {when}?
you finish -> Are you finished?
you have time -> Do you have time?
you have what / what have you / what you have -> What do you have?
you not have {thing} / you have not {thing} / {thing} you not have -> You do not have {thing}.
you not understand / you understand not -> You do not understand.
you not know / you dontknow -> You do not know.
you not {state} -> You are not {state}.

we meet / we meet {when} -> We will meet {when}.
meet where / where meet / we meet where / where we meet -> Where do we meet?
meet when / when meet / we meet when / when we meet / meet what time / what time meet -> When do we meet?
meet here / we meet here -> We are meeting here.
meet {day} -> See you {day}.
meet {when} -> See you {when}.
{who} meet {staff} -> {who} [am|are|is] meeting {staff}.

{myinfo} write here / write {myinfo} here / me write {myinfo} here -> Do I write {myinfo} here?
{myinfo} sign here / sign {myinfo} here -> Do I sign {myinfo} here?
write what / what write / me write what / what me write -> What do I write?
sign what / what sign / me sign what -> What do I sign?
me need what / what me need -> What do I need?
{who} need phone call / {who} need call phone -> {who} [need|needs] to make a phone call.
phone call / call phone / me phone call -> Can I make a phone call?
{someone} call you / {someone} call you {when} -> {someone} will call you {when}.
{someone} email you / {someone} email you {when} -> {someone} will email you {when}.
{someone} pay -> {someone} will pay.
{who} come again / {who} again come -> {who} will come again.

{the} start when / when {the} start / {the} start what time / {the} start time what / what time {the} start -> What time does {the} start?
{the} finish when / when {the} finish / {the} finish what time / {the} finish time what / what time {the} finish -> What time does {the} finish?
start {when} / {when} start -> Does it start {when}?
me start {when} -> I will start {when}.
finish now / now finish -> I am finished now.
finish {when} / {when} finish -> Does it finish {when}?
appointment finish / my appointment finish -> My appointment is finished.
medicine finish / my medicine finish -> My medicine is finished.
medicine {when} take -> Do I take the medicine {when}?
medicine not take / medicine take not -> I do not want to take the medicine.
medicine what / what medicine -> What is the medicine?
time now / now time / what time now / now what time / time what now / now time what -> What time is it now?
how time -> How long does it take?
what day / day what -> What day is it?
which day / day which -> Which day?

pain here / here pain -> It hurts here.
pain there / there pain -> It hurts there.
pain {quality} / {quality} pain -> The pain is {quality}.
pain same / same pain -> The pain is the same.
pain not stop / pain not finish / pain stop not / pain finish not -> The pain has not stopped.

{kind} where / where {kind} -> Where can I find {kind}?
cost {quality} / {quality} cost -> The price is {quality}.
cost not {quality} -> The price is not {quality}.
cost same / same cost -> The price is the same.
more {more_so} / {more_so} more -> Do you have a {more_so} one?
{who} want more {more_so} / {who} want {more_so} more -> {who} [would like|want|wants] a {more_so} one.
take money / you take money / money you take / money ok -> Do you take cash?
same time -> The same time, please.

not {when} -> Not {when}.
not me -> Not me.
not you -> Not you.
not same / same not -> It is not the same.
not {way} / {way} not -> It is not {way}.
not open / open not -> It is not open.
not close / close not -> It is not closed.
{who} not finish / {who} finish not -> {who} [am|are|is] not finished.
{order} please -> Can I have {order}, please?
appointment time change want / my appointment time change want / want change appointment time / want change my appointment time -> I would like to change the time of my appointment.
you understand me -> Do you understand me?
{the} where {way} / where {the} {way} -> Where is {the}? Is it {way}?
sign here / me sign here -> Do I sign here?
{who} need more -> {who} [need|needs] more.
{who} want more -> {who} [would like|want|wants] more.
{the} ready not / {the} not ready / not ready {the} -> {the} is not ready.
pain more {since} / pain {since} more / {since} pain more / pain more -> The pain is worse {since}.
pain less {since} / {since} pain less / pain less -> The pain is less {since}.
pain finish / pain stop -> The pain has stopped.
{family} {place} -> {family} is at {place}.
water medicine take / medicine take water / take medicine water / water take medicine -> Do I take the medicine with water?
{quality} {size} have / {quality} have {size} / {quality} you have {size} / {quality} {size} have you -> It is {quality}. Do you have a {size} one?
{quality} want {size} / {quality} {size} want -> It is {quality}. I would like a {size} one.
have {size} / {size} have / you have {size} / {size} have you / {size} you have -> Do you have a {size} one?
less expensive have / have less expensive / you have less expensive / less expensive have you -> Do you have a less expensive one?
{who} want {size} -> {who} [would like|want|wants] a {size} one.
{count} {who} want {size} -> {who} [would like|want|wants] a {size} {count}.
{who} want change -> {who} [would like|want|wants] to change it.
{who} want buy -> {who} [would like|want|wants] to buy it.
which {quality} / {quality} which -> Which one is {quality}?
{day} open what time / open {day} what time / what time open {day} / you open {day} what time / {day} you open what time -> What time do you open {day}?
{day} close what time / close {day} what time / what time close {day} / you close {day} what time / {day} you close what time -> What time do you close {day}?
{who} not find / {who} find not -> {who} cannot find it.
{who} not find {the} / {the} not find / {the} {who} not find / {the} find not / {who} find not {the} -> {who} cannot find {the}.
{someone} not come / {someone} come not -> {someone} [am|are|is] not coming.
{thing} where buy -> Where can I buy {thing}?
{thing} where find / {the} where find -> Where can I find {thing}?
{ride} leave finish / {ride} finish leave -> Has the {ride} already left?
{place} go {ride} which / {place} go which {ride} / {place} {ride} which / {place} which {ride} go -> Which {ride} goes to {place}?
go left right / go left right which / left right which / which go left right / left right -> Do I go left or right?
you go where / where you go -> Where are you going?
{owned} here ok -> Can I leave {owned} here?
{owned} there ok -> Can I leave {owned} there?
you sign good -> You sign well.
{someone} go -> {someone} [am|are|is] going.
thankyou help / thankyou help me / thankyou you help / thankyou you help me -> Thank you for your help.
{who} understand sign / {who} know sign -> {who} [understand|understands] sign language.
{who} not understand sign / {who} understand sign not / {who} not know sign / {who} dontknow sign -> {who} [do|does] not understand sign language.
you name / name you -> What is your name?
write again / again write / you write again -> Can you write it down again?
{who} ready {do} -> {who} [am|are|is] ready to {do}.
{the} {day} what time / {the} {day} time what / what time {the} {day} -> What time is {the} {day}?
{the} what time / what time {the} / {the} time what -> What time is {the}?
which day {the} / day which {the} / {the} which day / {the} day which -> What day is {the}?
{staff} when come / {staff} come when / when {staff} come -> When is {staff} coming?
{staff} come {day} / {staff} come -> Is {staff} coming {day}?
{staff} when ready / {staff} ready when / when {staff} ready / {the} ready when / {the} when ready / when {the} ready -> When will {the} be ready?
wait {the} how time / how time wait {the} / {the} wait how time / wait {the} how / how wait {the} -> How long is the wait for {the}?
{venue} close what time / {venue} close time what / {venue} close when / {venue} when close / when {venue} close / what time {venue} close -> What time does {venue} close?
{venue} open what time / {venue} open time what / {venue} open when / {venue} when open / when {venue} open / what time {venue} open -> What time does {venue} open?
{venue} open {when} / {venue} open / {when} {venue} open -> Is {venue} open {when}?
{venue} close {when} / {venue} close / {when} {venue} close -> Is {venue} closed {when}?
{ride} leave when / {ride} when leave / when {ride} leave / {ride} leave what time / {ride} leave time what / what time {ride} leave -> What time does the {ride} leave?
{ride} come when / {ride} when come / when {ride} come / {ride} come what time / what time {ride} come -> When does the {ride} come?
{ride} leave {day} / {ride} leave -> Is the {ride} leaving {day}?
finish what time / finish time what / what time finish -> What time does it finish?
start what time / start time what / what time start -> What time does it start?
meet {staff} when / when meet {staff} / {staff} meet when / {staff} when meet -> When can I meet {staff}?
medicine when take / medicine take when / when take medicine / take medicine when / when medicine take -> When should I take the medicine?
medicine how take / medicine take how / how take medicine / take medicine how / how medicine take -> How should I take the medicine?
medicine take {when} {when2} / take medicine {when} {when2} -> Do I take the medicine {when} and {when2}?
medicine take {when} / take medicine {when} -> Do I take the medicine {when}?

{who} want go {place} how / go {place} how / how go {place} / {place} how go -> How do I get to {place}?
{myinfo} write where / where write {myinfo} / write {myinfo} where / {myinfo} where write -> Where do I write {myinfo}?
{myinfo} sign where / where sign {myinfo} / sign {myinfo} where / {myinfo} where sign -> Where do I sign {myinfo}?
{ride} go where / where {ride} go / {ride} where go -> Where does this {ride} go?
which {ride} go {place} / {ride} which go {place} / {place} which {ride} / which {ride} {place} -> Which {ride} goes to {place}?
{ride} go {place} -> Does this {ride} go to {place}?
{ride} stop where / where {ride} stop / {ride} where stop -> Where does the {ride} stop?
{ride} stop here / {ride} here stop -> Does the {ride} stop here?
{the} left right / {the} right left -> Is {the} on the left or on the right?
{place} near {place2} -> Is {place} near {place2}?

you call me / call me -> Can you call me?
you email me / email me -> Can you email me?
you call {thing} / call {thing} -> Can you call {thing}?
write {info} / you write {info} / {info} write / {info} you write -> Can you write down {info}?
{info} what / what {info} -> What is {info}?
you know {info} -> Do you know {info}?
{more} / {more} me / me {more} -> Can I have {more}?
money change / change money / you change money -> Can you change some money?
{do} {when} ok / me {do} {when} ok / {when} {do} ok -> Can I {do} {when}?
{do} ok / me {do} ok / ok me {do} -> Can I {do}?
car stop here / car stop here ok -> Can I stop the car here?
car stop there / car stop there ok -> Can I stop the car there?
open door / door open please / you open door -> Can you open the door?
{who} want {medic} -> {who} [would like|want|wants] to see {medic}.
{do} want / {do} {someone} want -> {someone} [would like|want|wants] to {do}.
{booking} {day} {who} want / {who} want {booking} {day} -> {who} [would like|want|wants] {booking} for {day}.
take creditcard / you take creditcard / creditcard take / creditcard you take / creditcard ok -> Do you take credit cards?
you sell {things} / sell {things} / {things} sell / {things} you sell -> Do you sell {things}?

{trouble} problem / problem {trouble} / {who} have problem {trouble} -> I have a problem with {trouble}.
{family} pain start when / {family} pain when start / when {family} pain start -> When did {family}'s pain start?
pain start {since} / my pain start {since} / {since} pain start -> The pain started {since}.

{family} come {when} / {when} {family} come / {family} come -> {family} is coming {when}.
come {when} / me come {when} / {when} come / {when} me come -> I will come {when}.
{family} meet me here / meet {family} here / {family} meet here -> {family} is meeting me here.
meet you {when} / me meet you {when} / {when} meet you -> I will meet you {when}.
{someone} wait here / {someone} here wait -> {someone} [am|are|is] waiting here.
me leave -> I am leaving.
{someone} go {place} -> {someone} [am|are|is] going to {place}.
who {staff} / {staff} who -> Who is {staff}?
{the} {quality} want {quality2} / {the} {quality} me want {quality2} -> {the} is {quality}. I would like a {quality2} one.

{bare} not {bare2} / {who} want {bare} not {bare2} -> {who} [would like|want|wants] {bare}, not {bare2}.
not {bare2} want {bare} / not {bare2} me want {bare} / not {bare2} {bare} -> I would like {bare}, not {bare2}.
not {owned} -> That is not {owned}.
{the} not {way} -> {the} is not {way}.
{the} not open / {the} open not -> {the} is not open.
{the} not close / {the} close not -> {the} is not closed.
appointment not {day} {day2} / my appointment not {day} {day2} -> My appointment is not {day}. It is {day2}.
appointment {day} not {day2} / my appointment {day} not {day2} -> My appointment is {day}, not {day2}.
come {day} not {day2} / me come {day} not {day2} -> I will come {day}, not {day2}.
come not {day2} {day} / me come not {day2} {day} / not come {day2} come {day} -> I will come {day}, not {day2}.
{day} not {day2} / not {day2} {day} -> {day}, not {day2}.
not close wait / not close please wait / wait not close / please not close -> Please do not close yet. Please wait.
good morning / morning good -> Good morning.
good afternoon / afternoon good -> Good afternoon.
good night / night good -> Good night.
nice meet you / nice meet / meet you nice -> Nice to meet you.
welcome / you welcome -> You are welcome.
how you / you how -> How are you?
your name what / what your name / you name what / your name / name what / what name -> What is your name?
your address what / what your address / what address / address what -> What is the address?
excuse -> Excuse me.
sorry -> Sorry.
again / you again -> Can you say that again?
again sign / sign again / you sign again -> Can you sign that again?
slow / you slow / sign slow / slow sign / you sign slow -> Can you slow down?
slow again / again slow / you again slow -> Can you say that again slowly?
write / you write / write you -> Can you write it down?
help / help me / you help me / you help / me help -> Can you help me?
you sign / you know sign -> Do you know sign language?
problem / {who} have problem / have problem {who} -> {who} [have|has] a problem.
problem what / what problem -> What is the problem?
right -> That is right.
finish / me finish -> I am finished.
thankyou finish -> Thank you, I am finished.
drink water / water drink -> I would like some water.
drink coffee / coffee drink -> I would like a coffee.
wait / you wait -> Can you wait a moment?
same -> The same, please.
more -> Can I have more?
less -> Can I have less?
dontknow / {who} dontknow / not know / {who} not know -> {who} [do|does] not know.
{who} not understand / not understand {who} -> {who} [do|does] not understand.
{who} understand not -> {who} [do|does] not understand.
{who} understand -> {who} [understand|understands].
{who} know -> {who} [know|knows].
you understand / understand you -> Do you understand?
you know -> Do you know?

cost / how cost / cost how / cost what / what cost / money how / how money -> How much does it cost?
{the} cost / cost {the} / how cost {the} / {the} cost how / {the} how cost / {the} cost what / what cost {the} -> How much does {the} cost?
{quality} / same {quality} -> It is {quality}.
not {quality} / {quality} not -> It is not {quality}.
where {the} / {the} where -> Where is {the}?
where {place} / {place} where / find {place} -> Where is {place}?
where / where go -> Where is it?
where pay / pay where -> Where can I pay?
where {do} / {do} where / where me {do} / me {do} where -> Where can I {do}?
where sign / sign where -> Where do I sign?
how pay / pay how / how me pay -> How can I pay?
how {do} / how me {do} / me {do} how / {do} how -> How can I {do}?
{the} near / near {the} -> Is {the} near here?
{the} far / far {the} -> Is {the} far away?
{the} {way} / {way} {the} -> {the} [is|is|is] {way}.
{way} -> It is {way}.

time what / what time / time -> What time is it?
when open / open when / you open when / when you open / what time open / open what time / time open -> When do you open?
when close / close when / you close when / when you close / what time close / close what time / time close -> When do you close?
when {the} / {the} when -> When is {the}?
when start / start when -> When does it start?
when finish / finish when -> When does it finish?
when ready / ready when -> When will it be ready?
when -> When?
how time wait / wait how time / how wait / wait how -> How long is the wait?
you open {when} / open {when} / {when} open / {when} you open -> Are you open {when}?
you close {when} / close {when} / {when} close -> Are you closed {when}?
you open / open -> Are you open?
you close / close -> Are you closed?
appointment {when} / {when} appointment / my appointment {when} / {when} my appointment -> My appointment is {when}.
wait minute / minute wait / minute -> One minute.
who -> Who is it?
who you / you who -> Who are you?
what -> What is it?
why -> Why?
how -> How?
which -> Which one?
what want you / what you want / you want what -> What do you want?
what need you / what you need / you need what / what need / need what -> What do you need?
which {item} / {item} which -> Which {item} is it?

you want {thing} -> Do you want {thing}?
you want {do} -> Do you want to {do}?
you need {thing} -> Do you need {thing}?
you have {thing} / have {thing} you / {thing} you have / {thing} have you -> Do you have {thing}?
you {state} -> Are you {state}?
{who} not want {thing} / {thing} not want -> {who} [do|does] not want {thing}.
{who} not want {do} -> {who} [do|does] not want to {do}.
{who} not want / not want {who} -> {who} [do|does] not want it.
{who} not need {thing} / {thing} not need -> {who} [do|does] not need {thing}.
{who} not need -> {who} [do|does] not need it.
{who} not have {thing} / {who} have not {thing} / {thing} not have -> {who} [do|does] not have {thing}.
{who} want {thing} {thing2} -> {who} [would like|want|wants] {thing} and {thing2}.
{who} want {thing} / {thing} {who} want / {thing} want {who} -> {who} [would like|want|wants] {thing}.
{who} want {do} -> {who} [would like|want|wants] to {do}.
{who} want -> {who} [would like|want|wants] that one.
{who} need {thing} {thing2} -> {who} [need|needs] {thing} and {thing2}.
{who} need {thing} / {thing} {who} need / {thing} need {who} -> {who} [need|needs] {thing}.
{who} need {do} -> {who} [need|needs] to {do}.
{who} have {thing} / {thing} {who} have -> {who} [have|has] {thing}.
{who} look {thing} / look {thing} -> {who} [am|are|is] looking for {thing}.
{who} wait {the} -> {who} [am|are|is] waiting for {the}.
give me {thing} / you give me {thing} / give {thing} / {thing} give me -> Can you give me {thing}?
{errand} / me {errand} -> I would like to {errand}.
go {place} -> I am going to {place}.
go -> I am going.
leave -> I am leaving.
{do} when / when {do} / me {do} when / when me {do} -> When can I {do}?
{who} finish {done} / {who} {done} finish -> {who} [have|has] already {done}.
{who} not finish {done} / {who} not {done} finish -> {who} [have|has] not {done} yet.
{who} not {do} / {who} {do} not -> {who} [do|does] not want to {do}.
{who} not {state} / {who} {state} not -> {who} [am|are|is] not {state}.
{who} {state} / {state} {who} -> {who} [am|are|is] {state}.
{the} {quality} / {quality} {the} -> {the} [is|is|is] {quality}.
{the} not {quality} / {the} {quality} not -> {the} [is|is|is] not {quality}.
{the} ready -> Is {the} ready?
stop / you stop -> Please stop.
""".strip().splitlines()

# used only with YESTERDAY, because the verb changes
PAST_TEMPLATES = """
{ride} not come / {ride} come not -> The {ride} did not come.
{staff} not come / {staff} come not -> {staff} did not come.
{ride} leave -> The {ride} left.
{ride} slow -> The {ride} was slow.
{staff} {did} -> {staff} {did}.
{someone} {place} -> {someone} [was|were|was] at {place}.
{the} {way} -> {the} was {way}.
{the} not {way} -> {the} was not {way}.
{venue} close -> {venue} was closed.
{venue} open -> {venue} was open.
{venue} not open / {venue} open not -> {venue} was not open.
{the} not {quality} / {the} {quality} not -> {the} was not {quality}.
{who} not {state} / {who} {state} not -> {who} [was|were|was] not {state}.
{who} not have {thing} / {thing} not have -> {who} did not have {thing}.
{who} not understand / {who} understand not -> {who} did not understand.
{who} {did} -> {who} {did}.
{who} not {do} / {who} {do} not -> {who} did not {do}.
{who} want {thing} -> {who} wanted {thing}.
{who} need {thing} -> {who} needed {thing}.
{who} have {thing} -> {who} had {thing}.
{who} {state} -> {who} [was|were|was] {state}.
{the} {quality} -> {the} was {quality}.
appointment / my appointment -> My appointment was.
""".strip().splitlines()


# first part of two thoughts: DEAF, NEED INTERPRETER -> I am deaf. I need an interpreter.
FIRST_PART = """
you {feeling} -> Are you {feeling}?
appointment finish / my appointment finish -> My appointment is finished.
{ride} not come -> The {ride} is not coming.
{staff} not come -> {staff} is not coming.
{who} {feeling} -> {who} [am|are|is] {feeling}.
{who} not understand / {who} understand not -> {who} [do|does] not understand.
{who} not have {thing} -> {who} [do|does] not have {thing}.
{thing} not have / {thing} {someone} not have -> {someone} [do|does] not have {thing}.
{trouble} problem -> I have a problem with {trouble}.
{the} {quality} -> {the} is {quality}.
medicine finish / my medicine finish -> My medicine is finished.
again -> Can you say that again?
again please -> Can you say that again, please?
write -> Can you write it down?
write please -> Can you write it down, please?
slow -> Can you slow down?
slow please -> Can you slow down, please?
help -> Can you help me?
help please -> Can you help me, please?
""".strip().splitlines()


def parse(lines):
    out = []
    for line in filter(None, lines):
        signs, sentence = line.split(" -> ")
        for p in map(str.split, signs.split(" / ")):
            out.append((p, sentence, frozenset(x for x in p if x[0] != "{")))  # the signs it cannot do without
    return tuple(out)


RULES, PAST_RULES, FIRST_RULES = parse(TEMPLATES), parse(PAST_TEMPLATES), parse(FIRST_PART)
QUESTION_WORDS = "how why when what who where which".split()
PRONOUN = {"father": "he", "mother": "she", "friend": "they", "family": "they", "he": "he", "you": "you", "they": "they", "we": "we"}
BEFORE = {"hello": "Hello", "excuse": "Excuse me", "sorry": "Sorry", "yes": "Yes", "no": "No", "ok": "OK", "bye": "Bye"}
AFTER = {"please": "please", "thankyou": "thank you", "bye": "bye"}


def fit(pattern, w):
    """All ways the pattern covers exactly the signs w, as {slot: (text, person)}."""
    if not pattern:
        if not w:
            yield {}
        return
    head, rest = pattern[0], pattern[1:]
    if not head.startswith("{"):
        if w and w[0] == head:
            yield from fit(rest, w[1:])
        return
    name = head.strip("{}")
    for used, text, *person in SLOTS[name.rstrip("2")](w):
        for more in fit(rest, w[used:]):
            yield {name: (text, person[0] if person else 3), **more}


def fill(sentence, slots):
    for name in ("who", "someone"):
        if "{" + name + "}" in sentence and name not in slots:
            slots = {name: ("I", 1), **slots}
    if "{way_there}" in sentence:
        slots = {"way_there": slots.get("ride", ("car",)), **slots}
    if "{spot}" in sentence and "spot" not in slots:
        slots = {"spot": (slots["place"][0].replace("the ", "", 1),), **slots}
    if "{the}" in sentence and "the" not in slots:
        slots = {"the": slots["staff"], **slots}
    person = slots.get("who", slots.get("someone", ("", 3)))[1]

    def choose(m):
        forms = m[1].split("|")
        return forms[person - 1] if len(forms) == 3 else forms[person == 3]
    sentence = re.sub(r"\[([^\]]+)\]", choose, sentence)
    sentence = re.sub(r" \{(when|day|since)\}(?=[.?])", lambda m: " " + slots[m[1]][0] if m[1] in slots else "", sentence)
    sentence = re.sub(r"\{(\w+)\}", lambda m: slots[m[1]][0], sentence)
    if re.search(r"\bnot (want|need|have)\b", sentence):
        sentence = sentence.replace(" some ", " any ")
    return sentence[0].upper() + sentence[1:]


def match(w, rules):
    return match_kept(tuple(w), rules is PAST_RULES, rules is FIRST_RULES)


@functools.lru_cache(maxsize=20000)  # the same few signs come back in many readings of one stretch
def match_kept(signs, past, first):
    w, present = list(signs), set(signs)
    for pattern, sentence, needed in PAST_RULES if past else FIRST_RULES if first else RULES:
        if needed <= present:
            for slots in fit(pattern, w):
                return fill(sentence, slots)
    return None


def split_time(w):
    """Take a time off the start or end: (time words, English, other signs), longest first."""
    for n in (2, 1):
        for part, rest in ((w[:n], w[n:]), (w[-n:], w[:-n])):
            if len(part) < n or not rest or len(rest) == 1 and rest[0] in NO_TIME:
                continue
            if n == 1 and part[0] in TIMES:
                yield part, TIMES[part[0]], rest
            elif n == 2 and part[0] in ("today", "tomorrow", "yesterday") and part[1] in TODAY_PART:
                yield part, TODAY_PART[part[1]] if part[0] == "today" else " ".join(part), rest


def clause(w):
    """One sentence without greeting or please; None when no template fits."""
    found = match(w, RULES)
    if found:
        return found
    for part, time, rest in split_time(w):
        found = match(rest, PAST_RULES if part[0] == "yesterday" else RULES)
        if found and "?" not in found[:-1]:
            return f"{found[:-1]} {time}{found[-1]}"
    asked = why(w)
    if asked:
        return asked
    both = two_thoughts(w)
    if both:
        return both
    for i in range(len(w) - 1):
        if w[i:i + 2] == ["my", "pain"]:  # the signer's own pain, as without MY
            return clause(w[:i] + w[i + 1:])
    if len(w) > 2 and w[-1] == "me":  # WANT COFFEE ME, ME WANT COFFEE ME: the signer named at the end
        return clause(w[:-1] if w[0] == "me" else ["me"] + w[:-1])
    return None


def why(w):
    """WHY with a statement: BUS NOT COME WHY -> Why is the bus not coming?"""
    if len(w) < 2 or "why" not in (w[0], w[-1]) or "ok" in w:
        return None
    said = clause(w[1:] if w[0] == "why" else w[:-1])
    is_so = said and re.fullmatch(r"([^.?]+?) (am|are|is|was|were) ([^.?]+)\.", said)
    if not is_so or is_so[1] == "That":
        return None
    subject = is_so[1] if is_so[1] == "I" else is_so[1][0].lower() + is_so[1][1:]
    return f"Why {is_so[2]} {subject} {is_so[3]}?"


def two_thoughts(w):
    """A statement about someone, then a sentence of its own"""
    for i in range(1, len(w)):
        first, rest = w[:i], w[i:]
        if rest == ["not"] or len(rest) == 1 and rest[0] in QUESTION_WORDS:
            continue
        if first[-1] in ("pain", "hurt") and rest[0] in ("start", "stop", "finish", "more", "less", "not"):
            continue  # about the pain, not a second thought
        said = match(first, FIRST_RULES) or first[-1] == "yesterday" and len(first) > 1 and clause(first)
        if not said:
            continue
        # MY FATHER SICK, NEED DOCTOR: the second part is about the father too
        about = next((PRONOUN[x] for x in first if x in PRONOUN), None)
        lead = 1 if rest[0] in TIMES and len(rest) > 1 else 0  # MOTHER SICK YESTERDAY, NOW FINE
        then = about and clause(rest[:lead] + [about] + rest[lead:]) or clause(rest)
        if then and about and about != "we" and then.startswith("I ") and "me" not in rest:
            continue  # it is not clear who the second part is about: do not say it is the signer
        if then:
            return f"{said} {then}"
    return None


def sentence_case(parts):
    """Join with commas: Yes, please"""
    text = ", ".join([parts[0]] + [p if p == "OK" else p[0].lower() + p[1:] for p in parts[1:]])
    return text[0].upper() + text[1:]


def template_sentence(w):
    """The whole utterance with greetings and politeness; None when no template fits."""
    whole = clause(w)
    if whole:
        return whole
    first, last, w = [], [], list(w)
    while w and w[0] in BEFORE:
        first.append(BEFORE[w.pop(0)])
    if len(w) > 1 and w[0] == "please":
        w.append(w.pop(0))
    while w and (w[-1] in AFTER or w[-1] == "sorry" and len(w) > 2):
        last.insert(0, AFTER.get(w[-1], "sorry"))
        w.pop()
    if not first and not last:
        return None
    if not w:
        return sentence_case(first + last) + "."
    middle = last == ["please"] and clause(w + ["please"]) or clause(w)
    if not middle:
        return None
    if first:
        keep = re.match(r"I\b", middle)
        middle = sentence_case(first) + ", " + (middle if keep else middle[0].lower() + middle[1:])
    if last == ["please"]:
        return middle if "please" in middle.lower() else f"{middle[:-1]}, please{middle[-1]}"
    ending = ", ".join(last)
    return f"{middle} {ending[0].upper()}{ending[1:]}." if last else middle


def normalise(words):
    out = []
    for word in words:
        word = SAME_WORD.get(word.lower(), word.lower())
        if not out or out[-1] != word:  # a sign repeated for emphasis, or cut in two by the segmentation
            out.append(word)
    return out


OWNED = set(COUNT + MASS + PEOPLE + ["name", "pain"]) - {"help", "time"}


def owner_first(w):
    """FRIEND MY DEAF -> MY FRIEND DEAF. In DOCTOR MY MOTHER SICK, MY already has its noun and stays."""
    out = []
    for i, sign in enumerate(w):
        after = w[i + 1:i + 3]
        if after and after[0] in QUALITIES + ["same"]:  # MY BIG BAG
            after = after[1:]
        if sign in ("my", "your") and out and out[-1] in OWNED and not (after and after[0] in OWNED | {"help", "time"}):
            n = 2 if pair(out[-2:]) else 1  # PHONE NUMBERS MY
            if out[-n - 1:-n] == [sign]:
                continue  # MY BAG MY: signed twice for emphasis
            if out[-n - 1:-n] not in (["my"], ["your"]):
                out.insert(len(out) - n, sign)
                continue
        out.append(sign)
    return out


SUBJECTS = "me you he we they".split()
ACT_ON = "buy sell change find get take open close drink".split()  # the thing may come before these


def action_first(w):
    """TICKET ME BUY -> ME BUY TICKET, PHONE SELL YOU -> YOU SELL PHONE, HOSPITAL GO -> GO HOSPITAL"""
    for v, verb in enumerate(w):
        if verb not in ACT_ON + ["go", "call", "meet", "pay"]:
            continue
        m = v
        while m and w[m - 1] in SUBJECTS + ["not", "want", "need", "finish"]:
            m -= 1
        middle, after = w[m:v], w[v + 1:]
        who = [x for x in middle if x in SUBJECTS]
        for start in range(max(0, m - 3), m):
            thing = w[start:m]
            if not any(x[0] == len(thing) for x in itertools.chain(slot_thing(thing), slot_the(thing))):
                continue
            if set(thing) & set(PEOPLE + STAFF):  # MOTHER CALL: who calls whom? Clear in MOTHER ME CALL
                fits = verb in ("call", "meet") and who in (["me"], ["you"], ["we"])
            elif verb == "go":
                fits = thing[0] in VENUES
            elif verb == "pay":
                fits = thing[0] in ("money", "creditcard")
            elif verb == "drink":
                fits = bool(set(thing) & {"water", "coffee"})
            elif verb in ("open", "close"):
                fits = not set(thing) & set(VENUES)  # SHOP CLOSE: the shop does it
            else:
                fits = verb in ACT_ON and not set(thing) & {"help", "time", "problem"}
            if not fits:
                continue
            before = w[:start]
            if not who and not set(before) & set(SUBJECTS) and after[:1] and after[0] in SUBJECTS \
                    and (verb, after[0]) not in (("get", "me"), ("find", "me")):  # WATER GET ME: for me
                middle, after = after[:1] + middle, after[1:]
            return before + middle + [verb] + thing + after
    return None


def sentence_for(words):
    """(sentence, source) for a list of signs; source is "template" or "words"."""
    w = normalise(words)
    if not w:
        return "", "words"
    ordered = owner_first(w)
    text = template_sentence(ordered)
    if not text:
        ordered = action_first(ordered)
        text = ordered and template_sentence(ordered)
    if text:
        return text, "template"
    text = " ".join(spell(x) for x in w)
    return text[0].upper() + text[1:] + ".", "words"


def without_one(signs, words):
    """Sentences that fit when one sign is left out, least certain sign first: a movement taken for a sign
    (live test: a WAIT nobody signed) breaks the whole sentence. NOT is never left out, it would turn the meaning."""
    if len(words) < 3:
        return []
    found = []
    for i in sorted(range(len(signs)), key=lambda i: signs[i].get("prob", 1.0)):
        rest = words[:i] + words[i + 1:]
        text, source = sentence_for(rest)
        if source == "template" and normalise([words[i]])[0] not in ("not", "no", "dontknow") \
                and text not in [f["sentence"] for f in found]:
            found.append({"sentence": text, "words": rest, "left_out": i})
    return found


def build(signs, max_alternatives=4):
    """One line of the Goal 1 hand-off ("signs" list) -> the proposal for the confirmation screen."""
    words = [s["sign"] for s in signs]
    text, source = sentence_for(words)
    unsure = [{"index": i, "sign": s["sign"], "options": [c[0] for c in s.get("top", [])] or [s["sign"]]}
              for i, s in enumerate(signs) if s.get("abstain")]

    # other readings: swap in the other candidates of unsure or easily confused signs
    choices = []
    for s in signs:
        top = {c[0]: c[1] for c in s.get("top", [])}
        options = {s["sign"]: s.get("prob", 1.0)}
        if s.get("abstain"):
            options.update(top)
        elif s["sign"] in CONFUSED:
            other = CONFUSED[s["sign"]]
            options[other] = top.get(other, 0.0)
        choices.append(sorted(options.items(), key=lambda o: -o[1])[:5])
    readings = {}
    for combo in itertools.islice(itertools.product(*choices), 3000):
        other_words = [c[0] for c in combo]
        other, other_source = sentence_for(other_words)
        if other_source != "template" or other == text:
            continue
        score = 1.0
        for _, p in combo:
            score *= max(p, 0.01)
        if score > readings.get(other, (0,))[0]:
            readings[other] = (score, other_words)
    best = sorted(readings.items(), key=lambda r: -r[1][0])[:max_alternatives]
    alternatives = [{"sentence": s, "words": w} for s, (_, w) in best]
    if source == "words":
        alternatives += [a for a in without_one(signs, words) if a["sentence"] not in readings]
    return {"sentence": text, "source": source, "status": "choose" if unsure else "confirm", "words": words,
            "unsure": unsure, "alternatives": alternatives[:max_alternatives]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("signs", nargs="*", help="signs in order, e.g. where bathroom")
    parser.add_argument("--jsonl", help="results of live_demo.py --jsonl; one sentence per line")
    parser.add_argument("--out", help="write the proposals to this file, one JSON line each")
    args = parser.parse_args()
    if bool(args.signs) == bool(args.jsonl):
        parser.error("give either signs or --jsonl")

    if args.signs:
        stretches = [[{"sign": s} for s in args.signs]]
    else:
        with open(args.jsonl, encoding="utf-8") as f:
            stretches = [json.loads(line)["signs"] for line in f if line.strip()]
    results = [build(signs) for signs in stretches]
    for r in results:
        print(f"{' '.join(r['words'])}  ->  {r['sentence']}" + ("  (no template)" if r["source"] == "words" else ""))
        for u in r["unsure"]:
            print(f"    not sure about sign {u['index'] + 1}: {', '.join(u['options'])}")
        for a in r["alternatives"]:
            left_out = f"  (without {r['words'][a['left_out']]})" if "left_out" in a else ""
            print(f"    or: {a['sentence']}{left_out}")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in results)


if __name__ == "__main__":
    main()
