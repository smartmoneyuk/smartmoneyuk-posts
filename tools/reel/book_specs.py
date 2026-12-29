#!/usr/bin/env python3
"""Scene plans for the owner's voiced book reels (scripts in books/video-scripts-to-record.md, audio in audio/books/BookNN.m4a).
usage: python3 tools/reel/book_specs.py NN duration  -> writes tools/reel/configs/bookNN_v2.json
Each book scene plays a clip from broll/books/<book>.webm (made from books/<book>-reel-15s.mp4, top label cropped off)."""
import json, sys

import re
def _starwords(line):  # hook lines are split on spaces, so "*a b*" must become "*a* *b*"
    return re.sub(r'\*([^*]+)\*', lambda m: ' '.join('*' + w + '*' for w in m.group(1).split()), line)
def hook(tag, lines, icon): return {"at": 0, "type": "hook", "tag": tag, "lines": [_starwords(l) for l in lines], "icon": icon}
def card(at, head, icon=None, sub=None, tag=None, side=None):
    d = {"at": at, "type": "card", "head": head}
    if tag: d["tag"] = tag
    if sub: d["sub"] = sub
    if icon: d["icon"] = icon
    if side: d["side"] = side
    return d
def lst(at, head, items, tag=None):
    d = {"at": at, "type": "list", "head": head, "items": [{"at": a, "text": t, "icon": i} for a, t, i in items]}
    if tag: d["tag"] = tag
    return d
def book(at, clip, tag, head): return {"at": at, "type": "card", "tag": tag, "head": head, "footage": f"broll/books/{clip}.webm"}
def cta(at="follow"): return {"at": at, "type": "cta", "head": "Want *more*?", "items": ["Save this", "Follow @smartmoneyuk_", "It's in my bio"]}

VB, ST, MF, SJ, VI = 'vision-board-2027', 'vision-board-for-students-2027', 'manifest-2027', 'scripting-journal', 'vision-board-images-book-2027'
LT, YB, PL, BO, NS = 'letters-to-my-future-self', 'the-year-of-becoming', '2027-planner', 'boho-monthly-planner', 'no-spend-challenge-2027'
FJ, HO, WL, KD = 'fitness-journal-for-women', 'hooponopono-journal', 'what-i-love-about-you', 'kdp-ebook'

P = {}
P[1] = dict(title="Why vision boards *fail*", cover_tag="VISION BOARD 2027", cover_sub="3 fixes before New Year", cover_icon="framed-picture",
  keywords=["drawer", "too crowded", "no feeling", "hidden away", "every morning", "no printing", "vision board 2027"],
  scenes=[hook("VISION BOARDS", ["Why vision boards", "*fail*"], "framed-picture"),
    card("one it's too crowded", "Too *crowded*", "framed-picture", "5 areas, ONE strong picture each", "REASON 1", ["house", "red-heart"]),
    card("two there's no feeling", "No *feeling*", "smiling-face-with-hearts", "Write how it will feel: calm, proud, free", "REASON 2"),
    card("three it's hidden away", "Hidden *away*", "mirror", "Put it where you look every morning", "REASON 3", ["mobile-phone"]),
    book("my vision board 2027 kit", VB, "VISION BOARD 2027", "No printing, *no magazines*"), cta()])
P[2] = dict(title="Vision board in *one evening*", cover_tag="VISION BOARD 2027", cover_sub="My 3-step method", cover_icon="scissors",
  keywords=["one evening", "five areas", "one picture", "december 2027", "vision board 2027"],
  scenes=[hook("2027 VISION BOARD", ["Your vision board", "in *one evening*"], "scissors"),
    card("first i write", "Write your *5 areas*", "memo", "Down the side of the page", "STEP 1"),
    card("then i pick", "*One* picture each", "framed-picture", "Just one, so it stays clear", "STEP 2"),
    card("then i cut", "Cut, stick, *date it*", "scissors", "December 2027", "STEP 3", ["spiral-calendar"]),
    book("in my vision board", VB, "VISION BOARD 2027", "Ready to *cut out*"), cta()])
P[3] = dict(title="Student vision board *that works*", cover_tag="STUDENTS", cover_sub="Put it where you revise", cover_icon="graduation-cap",
  keywords=["where you revise", "straight a's", "dream uni offer", "self-care", "balance matters"],
  scenes=[hook("STUDENTS", ["Put your board", "where you *revise*"], "books"),
    card("when you see", "Goal in *front of you*", "graduation-cap", "Straight A's. Dream uni offer.", "WHY IT WORKS"),
    card("add one picture", "Friends + *self-care*", "two-hearts", "Balance matters", "BALANCE"),
    book("my student vision board", ST, "FOR STUDENTS", "*400+* cut-outs"), cta()])
P[4] = dict(title="The scripting *trick*", cover_tag="MANIFEST 2027", cover_sub="Write 2027 like it already happened", cover_icon="sparkles",
  keywords=["scripting", "past tense", "already happened", "so grateful", "every morning", "manifest 2027"],
  scenes=[hook("MANIFESTING", ["The scripting", "*trick*"], "sparkles"),
    card("write your goal", "Write it in the *past tense*", "writing-hand", "As if it already happened", "STEP 1"),
    card("start with", "\"I'm so *grateful* that…\"", "memo", "Then keep going for one page", "STEP 2"),
    card("read it back", "Read it *every morning*", "sun", None, "STEP 3"),
    book("manifest 2027 has", MF, "MANIFEST 2027", "Scripting pages + *450+* pictures"), cta()])
P[5] = dict(title="Vision board or *scripting*?", cover_tag="MANIFEST 2027", cover_sub="Why I do both", cover_icon="thought-balloon",
  keywords=["do both", "what i see", "what i feel", "keeps me going", "manifest 2027"],
  scenes=[hook("MANIFESTING", ["Vision board", "or *scripting*?"], "thought-balloon"),
    card("the board is", "Board = what I *see*", "eyes", "One picture for each dream", "SEE"),
    card("scripting is what", "Script = what I *feel*", "writing-hand", "Written as if it already happened", "FEEL"),
    card("seeing and feeling", "Together they *work*", "sparkling-heart", "That's what keeps me going", "BOTH"),
    book("that's why manifest", MF, "MANIFEST 2027", "*Both* in one book"), cta()])
P[6] = dict(title="The scripting step *most skip*", cover_tag="SCRIPTING JOURNAL", cover_sub="Record it, then listen", cover_icon="studio-microphone",
  keywords=["most people skip", "out loud", "record it", "every morning", "own voice", "feel real", "scripting journal"],
  scenes=[hook("SCRIPTING", ["The part most", "people *skip*"], "studio-microphone"),
    card("after you write", "Read it & *record it*", "studio-microphone", "Out loud, on your phone", "STEP 1", ["mobile-phone"]),
    card("then listen", "Listen *every morning*", "headphone", "Getting ready or on your commute", "STEP 2"),
    card("hearing it", "Your voice makes it *real*", "sparkles", None, "WHY"),
    book("my scripting journal", SJ, "SCRIPTING JOURNAL", "Fill-in *scripts*"), cta()])
P[7] = dict(title="New to *scripting*?", cover_tag="SCRIPTING JOURNAL", cover_sub="Start with one area", cover_icon="seedling",
  keywords=["day one", "one area", "present tense", "so grateful", "next area", "scripting journal"],
  scenes=[hook("NEW TO SCRIPTING?", ["Not your whole life", "on *day one*"], "seedling"),
    card("pick one area", "Pick *one* area", "round-pushpin", "Money, love, career, health or family", "STEP 1"),
    card("write one page", "One page, *present tense*", "writing-hand", "\"I'm so grateful that…\"", "STEP 2"),
    card("do that for", "Then the *next area*", "spiral-calendar", "After one week", "STEP 3"),
    book("my scripting journal", SJ, "SCRIPTING JOURNAL", "All *5 areas*"), cta()])
P[8] = dict(title="Stop printing at *2am*", cover_tag="VISION BOARD IMAGES", cover_sub="Pick a colour mood first", cover_icon="artist-palette",
  keywords=["colour mood", "soft neutrals", "bold brights", "old-money greens", "put together"],
  scenes=[hook("VISION BOARD", ["Printing pictures", "at *2am*?"], "alarm-clock"),
    card("tip pick a colour", "Pick a *colour mood*", "artist-palette", "Soft neutrals, bold brights or old-money greens", "TIP"),
    card("when the pictures match", "Looks *put together*", "framed-picture", "When the pictures match"),
    book("my vision board images", VI, "1000+ PICTURES", "*12 themes*"), cta()])
P[9] = dict(title="Vision board in *one night*", cover_tag="VISION BOARD IMAGES", cover_sub="Theme by theme", cover_icon="sparkles",
  keywords=["one night", "theme by theme", "one picture", "one word", "done"],
  scenes=[hook("VISION BOARD", ["Done in", "*one night*"], "sparkles"),
    card("go theme by", "Theme by *theme*", "round-pushpin", "Money, love, travel, career…", "STEP 1", ["airplane", "pound-banknote"]),
    card("for each theme", "*1* picture + *1* word", "scissors", None, "STEP 2"),
    card("stick the words", "Stick & *done*", "check-mark-button", None, "STEP 3"),
    book("my vision board images", VI, "1000+ PICTURES", "*12 themes*"), cta()])
P[10] = dict(title="Goals already *slipping*?", cover_tag="FIRST WEEK OF JANUARY", cover_sub="Do this, not a restart", cover_icon="hourglass-not-done",
  keywords=["first week of january", "slipping", "one minute", "one small thing", "small steps"],
  scenes=[hook("JANUARY", ["Goals already", "*slipping*?"], "hourglass-not-done"),
    card("don't start again", "Look for *1 minute*", "eyes", "Don't start again", "STEP 1"),
    card("pick one picture", "One *small thing*", "check-mark-button", "For one picture, today", "STEP 2"),
    card("small steps", "Small steps *win*", "seedling", "over a perfect plan you never start"),
    book("vision board 2027 and", VB, "VISION BOARD + MANIFEST", "Both in *my bio*"), cta()])
P[11] = dict(title="A letter for *next NYE*", cover_tag="LETTERS TO MY FUTURE SELF", cover_sub="Your New Year's Eve ritual", cover_icon="love-letter",
  keywords=["new year's eve", "three lines", "proud of", "seal it", "how far you've come"],
  scenes=[hook("NEW YEAR'S EVE", ["Your future self", "will *thank you*"], "love-letter"),
    lst("write three lines", "Write *3 lines*", [("where you are", "Where you are now", "round-pushpin"),
        ("what you're hoping", "What you hope for", "glowing-star"), ("one thing you're proud", "One proud thing", "trophy")]),
    card("seal it", "*Seal it*", "envelope", "Write when to open it on the front", "STEP 2"),
    card("when you open", "See how *far you've come*", "sparkling-heart"),
    book("my time capsule", LT, "LETTERS TO MY FUTURE SELF", "*1, 5 & 10* years"), cta()])
P[12] = dict(title="\"Open when\" *letters*", cover_tag="GIFT IDEA", cover_sub="The sweetest gift you can write", cover_icon="love-letter",
  keywords=["open when", "sweetest gift", "seal each one", "someone you love"],
  scenes=[hook("GIFT IDEA", ["\"Open when\"", "*letters*"], "love-letter"),
    lst("write a few", "Open when…", [("you're sad", "You're sad", "pink-heart"), ("you need a laugh", "You need a laugh", "smiling-face-with-hearts"),
        ("you're proud", "You're proud of yourself", "trophy")]),
    card("seal each one", "*Seal* each one", "envelope"),
    card("you can write", "For you or *a loved one*", "two-hearts"),
    book("my letters to", LT, "LETTERS TO MY FUTURE SELF", "*Open when* letters"), cta()])
P[13] = dict(title="*12* affirmations, one year", cover_tag="THE YEAR OF BECOMING", cover_sub="One a month, every morning", cover_icon="sparkles",
  keywords=["twelve affirmations", "one affirmation", "every morning", "add up"],
  scenes=[hook("2027", ["*12* affirmations", "one year"], "sparkles"),
    card("pick just one", "*One* a month", "spiral-calendar", "One affirmation for each month", "STEP 1"),
    card("read it every", "Read it *every morning*", "sun", "Then move to the next month", "STEP 2"),
    card("small words", "Small words *add up*", "seedling"),
    book("my year of becoming", YB, "THE YEAR OF BECOMING", "New *affirmation* monthly"), cta()])
P[14] = dict(title="What makes you *happy*?", cover_tag="THE YEAR OF BECOMING", cover_sub="A tiny habit that shows you", cover_icon="red-heart",
  keywords=["tiny habit", "colour in a heart", "look back", "full of hearts", "more of that"],
  scenes=[hook("TINY HABIT", ["What makes you", "*happy*?"], "smiling-face-with-hearts"),
    card("every day that", "Colour a *heart*", "red-heart", "On every day that felt good", "STEP 1"),
    card("at the end", "*Look back* monthly", "magnifying-glass-tilted-left", "What did you do on the heart days?", "STEP 2"),
    card("then do more", "Do *more* of that", "sparkling-heart", None, "STEP 3"),
    book("2027 the year of becoming has", YB, "THE YEAR OF BECOMING", "A heart for *every day*"), cta()])
P[15] = dict(title="*10 minutes* on Sunday", cover_tag="2027 PLANNER", cover_sub="Plan your week the easy way", cover_icon="alarm-clock",
  keywords=["ten minutes", "sunday", "three", "around them", "still get done"],
  scenes=[hook("SUNDAY PLAN", ["*10 minutes*", "saves my week"], "alarm-clock"),
    card("first write your", "Your *3 must-dos*", "memo", None, "STEP 1"),
    card("then fit everything", "Fit the rest *around*", "spiral-calendar", None, "STEP 2"),
    card("if a week", "Bad week? *Still done*", "check-mark-button"),
    book("my floral hardcover", PL, "2027 PLANNER", "Monthly + *weekly* pages"), cta()])
P[16] = dict(title="*One word* each month", cover_tag="BOHO MONTHLY PLANNER", cover_sub="A slow-planning tip", cover_icon="herb",
  keywords=["one word", "calm", "brave", "rested", "just start"],
  scenes=[hook("SLOW PLANNING", ["*One word*", "each month"], "herb"),
    card("calm brave", "*Calm.* Brave. Rested.", "cherry-blossom"),
    card("plan around that", "Plan around *the word*", "memo", "Not a long to-do list"),
    book("my boho monthly", BO, "BOHO MONTHLY PLANNER", "Calm *boho* style"),
    card("start slow", "Just *start*", "seedling", "Start slow, start soft"), cta()])
P[17] = dict(title="Try a *no-spend week*", cover_tag="NO-SPEND CHALLENGE", cover_sub="Save in January without the misery", cover_icon="pound-banknote",
  keywords=["no-spend week", "allowed", "seven days", "colour it in", "streak"],
  scenes=[hook("JANUARY", ["Try a", "*no-spend week*"], "pound-banknote"),
    card("step one", "Write what's *allowed*", "memo", "Rent, bills, food shop, travel to work", "STEP 1"),
    card("step two", "The rest waits *7 days*", "hourglass-not-done", None, "STEP 2"),
    card("step three", "*Colour in* each day", "artist-palette", "The streak keeps you going", "STEP 3"),
    book("my no-spend challenge", NS, "NO-SPEND CHALLENGE 2027", "Colour-in *days*"), cta()])
P[18] = dict(title="*10-minute* subscription check", cover_tag="MONEY CHECK", cover_sub="Do it before January ends", cover_icon="magnifying-glass-tilted-left",
  keywords=["10-minute", "banking app", "every subscription", "keep or cancel", "be honest"],
  scenes=[hook("MONEY CHECK", ["The *10-minute*", "subscription audit"], "magnifying-glass-tilted-left"),
    card("open your banking", "Scroll back *1 month*", "mobile-phone", "In your banking app", "STEP 1"),
    card("write down every", "List *every* one", "memo", "TV, music, apps, boxes, gym", "STEP 2"),
    card("next to each", "*Keep* or *cancel*?", "check-mark-button", "Be honest about what you used", "STEP 3", ["cross-mark"]),
    book("my no-spend challenge", NS, "NO-SPEND CHALLENGE 2027", "Subscription *audit*"), cta()])
P[19] = dict(title="Make saving a *game*", cover_tag="SAVING", cover_sub="Monthly mini challenges", cover_icon="trophy",
  keywords=["game", "mini challenge", "no takeaways", "packed lunches", "tally", "grow"],
  scenes=[hook("SAVING", ["Make saving", "a *game*"], "trophy"),
    card("each month pick", "One *mini challenge*", "takeout-box", "No takeaways, or packed lunches only", "EACH MONTH"),
    card("every time you", "Add it to a *tally*", "coin", "Every time you skip a spend"),
    card("watching the total", "Watch it *grow*", "chart-increasing"),
    book("my no-spend challenge", NS, "NO-SPEND CHALLENGE 2027", "*Mini challenges*"), cta()])
P[20] = dict(title="Start *smaller*", cover_tag="FITNESS JOURNAL", cover_sub="3 workouts a week, 12 weeks", cover_icon="flexed-biceps",
  keywords=["stronger 2027", "smaller", "three workouts", "every sunday", "twelve weeks"],
  scenes=[hook("FITNESS", ["A stronger 2027?", "Start *smaller*"], "flexed-biceps"),
    card("three workouts", "*3 workouts* a week", "woman-lifting-weights", "That's it", "STEP 1"),
    card("tick each one", "Tick, then *look back*", "check-mark-button", "Every Sunday", "STEP 2"),
    card("twelve weeks", "*12 weeks* of ticks", "spiral-calendar", "That's how habits stick"),
    book("my fitness journal", FJ, "FITNESS JOURNAL FOR WOMEN", "*84-day* tracker"), cta()])
P[21] = dict(title="Don't break the *chain*", cover_tag="FITNESS JOURNAL", cover_sub="The trick to sticking with exercise", cover_icon="link",
  keywords=["break the chain", "mark it", "10-minute walk", "streak", "whole trick"],
  scenes=[hook("FITNESS", ["Don't break", "the *chain*"], "link"),
    card("every day you move", "*Mark* every day", "person-walking", "Even a 10-minute walk", "STEP 1"),
    card("after a week", "Protect the *streak*", "fire", None, "STEP 2"),
    card("that's the whole", "The *whole trick*", "sparkles"),
    book("my fitness journal", FJ, "FITNESS JOURNAL FOR WOMEN", "*84-day* tracker"), cta()])
P[22] = dict(title="*4 phrases* that changed me", cover_tag="HO'OPONOPONO", cover_sub="Try it for 2 minutes tonight", cover_icon="cherry-blossom",
  keywords=["four phrases", "i'm sorry", "please forgive me", "thank you", "i love you", "let go"],
  scenes=[hook("MINDSET", ["*4 phrases*", "changed my mindset"], "cherry-blossom"),
    lst("i'm sorry", "The *4* phrases", [("i'm sorry", "I'm sorry", "folded-hands"), ("please forgive", "Please forgive me", "dove"),
        ("thank you", "Thank you", "sparkles"), ("i love you", "I love you", "red-heart")]),
    card("tonight say them", "*2 minutes* tonight", "dove", "Think of one thing to let go of"),
    book("my 30-day guided", HO, "HO'OPONOPONO JOURNAL", "*30-day* practice"), cta()])
P[23] = dict(title="*30 days* of letting go", cover_tag="HO'OPONOPONO", cover_sub="A forgiveness practice", cover_icon="dove",
  keywords=["30 days", "forgiveness", "one thing", "four phrases", "lighter"],
  scenes=[hook("30 DAYS", ["*30 days* of", "forgiveness"], "dove"),
    card("each day pick", "*One thing* a day", "round-pushpin", "That still bothers you", "STEP 1"),
    card("write it down", "Write + *4 phrases*", "writing-hand", "I'm sorry. Please forgive me. Thank you. I love you.", "STEP 2"),
    card("by the end", "It feels *lighter*", "relieved-face"),
    book("my ho'oponopono journal", HO, "HO'OPONOPONO JOURNAL", "*30-day* healing"), cta()])
P[24] = dict(title="Romantic *and free*", cover_tag="VALENTINE'S", cover_sub="2 minutes, lands every time", cover_icon="love-letter",
  keywords=["most romantic", "free", "three small things", "smile", "two minutes"],
  scenes=[hook("VALENTINE'S", ["Romantic", "*and free*"], "love-letter"),
    card("write down three", "*3 small things*", "memo", "They did this week that made you smile", "STEP 1"),
    card("then read them", "Read them *out*", "two-hearts", None, "STEP 2"),
    card("it takes two", "*2 minutes*", "sparkling-heart", "And it lands every time"),
    book("my couples journal", WL, "WHAT I LOVE ABOUT YOU", "*14* love missions"), cta()])
P[25] = dict(title="A gift that lasts *forever*", cover_tag="VALENTINE'S", cover_sub="Better than flowers", cover_icon="rose",
  keywords=["lasts forever", "why you love them", "love coupons", "date nights", "their face"],
  scenes=[hook("VALENTINE'S", ["A gift that", "lasts *forever*"], "rose"),
    card("fill in a book", "Why you *love* them", "writing-hand", "Memories, inside jokes, things you never say"),
    card("add a few", "+ *Love coupons*", "ticket", "For date nights"),
    card("hand it over", "Watch their *face*", "smiling-face-with-hearts"),
    book("what i love about you has", WL, "WHAT I LOVE ABOUT YOU", "Prompts + *coupons*"), cta()])
P[26] = dict(title="Books that *sell*", cover_tag="AMAZON KDP", cover_sub="My 3-step research method", cover_icon="magnifying-glass-tilted-left",
  keywords=["searching for", "amazon search bar", "real search", "pinterest", "most saves", "unique design"],
  scenes=[hook("AMAZON KDP", ["Make what people", "*search for*"], "magnifying-glass-tilted-left"),
    card("one type the start", "Amazon *search bar*", "magnifying-glass-tilted-left", "Every suggestion is a real search", "STEP 1"),
    card("two search the same", "Pinterest *saves*", "pushpin", "Which pins get the most saves?", "STEP 2"),
    card("three check the top", "Check the *top 10*", "artist-palette", "All the same? A unique design can win", "STEP 3"),
    book("the full process", KD, "MY GUIDE", "Make Books, *Get Paid*"), cta()])
P[27] = dict(title="Timing beats *talent*", cover_tag="AMAZON KDP", cover_sub="When to publish", cover_icon="alarm-clock",
  keywords=["timing beats talent", "four to eight weeks", "season peaks", "too late", "launch plan"],
  scenes=[hook("AMAZON KDP", ["Timing beats", "*talent*"], "alarm-clock"),
    card("publish four to", "*4–8 weeks* early", "spiral-calendar", "Before the season peaks", "THE RULE"),
    lst("vision boards before", "Publish *before*", [("vision boards before", "Vision boards: New Year", "framed-picture"),
        ("love journals", "Love journals: Valentine's", "red-heart"), ("planners before", "Planners: January", "spiral-calendar")]),
    card("if you publish", "On the day? *Too late*", "hourglass-done"),
    book("my guide has", KD, "MY GUIDE", "*30-day* launch plan"), cta()])

def stat(at, value, label, tag, prefix="£", icon=None):
    d = {"at": at, "type": "stat", "prefix": prefix, "value": value, "dec": 2, "label": label, "tag": tag}
    if icon: d["icon"] = icon
    return d
def vary(at="results vary"): return card(at, "Results *vary*", "balance-scale", "No income is guaranteed")
G = "Make Books, *Get Paid*"
P[28] = dict(title="3 KDP *rejections*", cover_tag="AMAZON KDP", cover_sub="And exactly how I fixed them", cover_icon="cross-mark",
  keywords=["rejected", "word for word", "barcode", "edge", "draft", "resubmit"],
  scenes=[hook("AMAZON KDP", ["Amazon *rejected*", "my books"], "cross-mark"),
    card("one my cover", "Subtitle ≠ *listing*", "books", "Fix: match them word for word", "REJECTION 1"),
    card("two there was", "No *barcode* space", "label", "Fix: plain 2 x 1.2 in area, bottom right of the back cover", "REJECTION 2"),
    card("three my text", "Too near the *edge*", "straight-ruler", "Fix: keep text 0.4 in from the trim", "REJECTION 3"),
    card("a rejection just", "Back to *draft*", "check-mark-button", "Fix the exact thing they list and resubmit"),
    book("follow", KD, "MY FULL GUIDE · IN MY BIO", G)])
P[29] = dict(title="What I earn *per book*", cover_tag="AMAZON KDP", cover_sub="Real numbers, Amazon.co.uk", cover_icon="coin",
  keywords=["per book", "60 percent", "printing", "i keep", "royalty column", "results vary"],
  scenes=[hook("AMAZON KDP", ["What I *earn*", "per book"], "coin"),
    stat("one of my vision", 14.99, "Price on Amazon.co.uk", "THE PRICE"),
    stat("kdp pays 60", 8.99, "KDP pays 60% (most paperbacks)", "KDP PAYS"),
    stat("printing 80", 3.01, "Printing, 80 colour pages", "MINUS PRINTING", "−£"),
    stat("so i keep", 5.98, "What I keep, per copy", "I KEEP"),
    card("lower prices", "Check the *royalty column*", "magnifying-glass-tilted-left", "Lower prices can get a lower rate"),
    book("follow", KD, "MY GUIDE · IN MY BIO", G), vary()])
P[30] = dict(title="My *pricing* mistake", cover_tag="AMAZON KDP", cover_sub="Hardcover pricing, real numbers", cover_icon="light-bulb",
  keywords=["pricing mistake", "hardcover", "printing", "three times", "premium gifts", "royalty column", "results vary"],
  scenes=[hook("AMAZON KDP", ["My pricing", "*mistake*"], "light-bulb"),
    stat("i was going", 16.99, "6x9 hardcover journal: my first price", "PLAN A"),
    stat("but printing", 0.91, "My royalty, after £9.28 printing", "AT £16.99"),
    stat("at £19 99", 2.71, "Royalty at £19.99: almost 3x more", "AT £19.99"),
    card("price colour", "Price like a *premium gift*", "wrapped-gift", "Always check the royalty column"),
    book("follow", KD, "MY GUIDE · IN MY BIO", G), vary()])
P[31] = dict(title="Why my books look *different*", cover_tag="AMAZON KDP", cover_sub="3 design rules", cover_icon="artist-palette",
  keywords=["competed", "art style", "no other book", "thumbnail test", "simplify"],
  scenes=[hook("AMAZON KDP", ["Why my books", "look *different*"], "artist-palette"),
    card("so now every", "Own *art style*", "artist-palette", "Photo, watercolour, collage or line art", "RULE 1"),
    card("every book gets colours", "*New* colours", "framed-picture", "And images no other book of mine uses", "RULE 2"),
    card("then i do", "*Thumbnail* test", "mobile-phone", "Shrink the cover to 2 cm. Still readable?", "RULE 3"),
    book("my guide covers", KD, "MY GUIDE", G), cta()])
P[32] = dict(title="My *pre-upload* checklist", cover_tag="AMAZON KDP", cover_sub="3 checks before every upload", cover_icon="clipboard",
  keywords=["three things", "word for word", "barcode", "edge", "rejections"],
  scenes=[hook("AMAZON KDP", ["My *pre-upload*", "checklist"], "clipboard"),
    lst("one the title", "Before you *upload*", [("one the title", "Cover title = KDP title", "check-mark-button"),
        ("two there's", "2 x 1.2 in barcode space", "check-mark-button"), ("three all text", "Text 0.4 in from the edge", "check-mark-button")]),
    card("these three checks", "*Save* this", "pushpin", "These checks saved me from rejections"),
    book("follow", KD, "MY FULL GUIDE · IN MY BIO", G)])
P[33] = dict(title="How I make books *with AI*", cover_tag="AMAZON KDP", cover_sub="What it actually looks like", cover_icon="robot",
  keywords=["with the help of ai", "research", "ai prompts", "look different", "check everything", "results vary"],
  scenes=[hook("AMAZON KDP", ["Books with *AI*", "for real"], "robot"),
    card("i research what", "*Research* first", "magnifying-glass-tilted-left", "AI can't guess what people search for", "STEP 1"),
    card("then i use", "AI prompts + *my design*", "robot", "Every book looks different", "STEP 2"),
    card("then i check", "Check *everything*", "check-mark-button", "Before I upload", "STEP 3"),
    book("my 18-page", KD, "MY 18-PAGE GUIDE", "*AI prompts* + launch plan"), cta(), vary()])
P[34] = dict(title="What's in *my guide*", cover_tag="MAKE BOOKS, GET PAID", cover_sub="How I make books on Amazon", cover_icon="books",
  keywords=["one guide", "royalty numbers", "rejections", "launch plan", "ai prompts", "results vary"],
  scenes=[hook("AMAZON KDP", ["How I make books", "*one guide*"], "books"),
    lst("it has real", "Inside the *guide*", [("it has real", "Real royalty numbers", "pound-banknote"),
        ("it has the", "My rejections + fixes", "check-mark-button"), ("it has a", "30-day launch plan", "spiral-calendar"),
        ("copy-paste", "Copy-paste AI prompts", "robot")]),
    book("it's 18", KD, "18 PAGES", G), cta(), vary()])
P[35] = dict(title="3 things I *wish I knew*", cover_tag="AMAZON KDP", cover_sub="Before my first book", cover_icon="light-bulb",
  keywords=["wish i knew", "four to eight weeks", "word for word", "barcode", "make books get paid"],
  scenes=[hook("AMAZON KDP", ["*3 things* I wish", "I knew"], "light-bulb"),
    card("one publish", "*4–8 weeks* early", "spiral-calendar", "Before the season peaks", "1"),
    card("two the title", "Cover = *KDP title*", "books", "Word for word", "2"),
    card("three leave", "*Barcode* space", "label", "A clear 2 x 1.2 in on the back cover", "3"),
    book("the rest is", KD, "MY GUIDE", G), cta()])
P[36] = dict(title="Your first *book idea*", cover_tag="AMAZON KDP", cover_sub="Find it in 5 minutes", cover_icon="light-bulb",
  keywords=["try this tonight", "season", "search bar", "suggestions", "shortlist", "first upload"],
  scenes=[hook("AMAZON KDP", ["Your first *book idea*", "in 5 minutes"], "light-bulb"),
    card("pick a season", "Pick a *season*", "spiral-calendar", "Coming up in the next 2 months", "STEP 1"),
    card("type it into", "Amazon *search bar*", "magnifying-glass-tilted-left", "Add \"journal\" or \"planner\", read the suggestions", "STEP 2"),
    card("write down the", "Your *shortlist*", "memo", "The 3 you'd love to make", "STEP 3"),
    book("my guide takes", KD, "MY GUIDE", "To your *first upload*"), cta()])

if __name__ == '__main__':
    n, dur = int(sys.argv[1]), float(sys.argv[2])
    cfg = dict(P[n]); cfg['accent'] = 'gold' if n % 2 else 'emerald'; cfg['duration'] = dur
    json.dump(cfg, open(f'tools/reel/configs/book{n:02d}_v2.json', 'w'), indent=1, ensure_ascii=False)
