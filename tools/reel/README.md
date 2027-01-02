# Reel builder

## v2 (current, premium brand look: deep navy, white, emerald, gold)
1. Clean the voice: `tools/reel/clean_audio.sh audio/VideoNN.m4a /tmp/vNNc.m4a`
   (denoise, trims pauses over 0.45s to 0.25s, -14 LUFS). Always build from the cleaned file.
2. Script lines she actually read → `configs/videoNN.txt`; align: `python3 tools/reel/align.py /tmp/vNNc.m4a configs/videoNN.txt /tmp/wNN.json`
   (pip install --break-system-packages pocketsphinx). A WARNING about rough lines is OK, but check those frames.
3. Write `configs/videoNN_v2.json` (examples: video19_v2, video08_v2, video09_v2, video12_v2). Scenes are timed by spoken
   phrases ("at"), so pick 5-8 scenes that change every 3-6 seconds. Scene types: hook, card, stat (animated counter),
   list, timeline, compare, eligibility (ONLY IF ELIGIBLE / FOR EVERYONE / DEPENDS / DISCOUNT chips), source (official
   site name as text, never a logo), cta. "keywords" are highlighted gold in the captions. Real footage: any scene can
   add "footage": "broll/<clip>.webm" (see broll/README.md and broll/INDEX.md if present).
   Never use the money-bag or bank icons (they show a $ sign); use pound-banknote or coin.
4. In a build dir: `npm i @iconify-json/fluent-emoji-flat @fontsource/montserrat @fontsource/poppins`, then
   `python3 tools/reel/make_html2.py configs/videoNN_v2.json /tmp/wNN.json <build>/node_modules <build>/vNN.html <build>/cNN.html`
5. `node tools/reel/render.js <build>/vNN.html /tmp/vNNc.m4a <duration> reels/reelNN_<topic>_v2.mp4`
   Cover: screenshot cNN.html (1080x1920) → `covers/reelNN_cover.jpg` (JPEG), pass as cover_url.
6. QC before committing: look at 6+ frames (no overflowing or overlapping text, captions in sync, every figure matches the
   official source, eligibility shown honestly).

## v1 (old look) — make_html.py, configs/videoNN.json. Kept for reference only.

Recordings that differ from the script: Video 16 does say "You don't need to apply." and ends with extra words after "for more"
(left uncaptioned, unclear), V27 does say "and it covers you from
your seventy-fifth birthday" (checked 21 Dec by segment alignment). Video 18 says "pays for itself after a couple of trips"; railcard.co.uk says "a few trips", so the on-screen card says "a few". V18 was aligned in 5 chunks split at pauses (video18_words.json).
Known rough alignment lines: V16 (3-4, hand-timed from sub-segment alignment in video16_words.json), V40 (5-6), V42 (5), V44 (1-2), V46 (2-4), V48 (4, 6).
Video 12 says "or on a low income" (true for Scotland only), so its on-screen eligibility scene shows the England & Wales rules.
Book34: full alignment squashed lines 3-5; aligned line by line with cuts at 3.6, 7.65, 10.8, 13.9, 17.0s (lines 1 and 6 from the full pass).
Video 20 (Healthy Start) recording says the old rates (£4.25 / £8.50 / £4.25). Rates rose on 6 April 2026 to £4.65 / £9.30 / £4.65,
so video20_v2.json uses the new "caption_fix" option (make_html2.py) to show the current amounts in the captions, and the rates scene is tagged "NEW RATES FROM APRIL 2026".
