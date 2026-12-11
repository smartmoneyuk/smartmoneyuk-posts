# Reel builder (reel05+ look)

1. Script text (only the lines under "Script:") → `configs/videoNN.txt`
2. `pip install --break-system-packages pocketsphinx` then
   `python3 tools/reel/align.py audio/VideoNN.m4a tools/reel/configs/videoNN.txt /tmp/wNN.json`
3. Write `configs/videoNN.json` (copy video19.json): bg colours (different from the previous reel),
   one scene per script beat with its start time `t` taken from the word timings, heading/sub from the
   on-screen text, Fluent emoji names from @iconify-json/fluent-emoji-flat. `duration` = audio length + ~0.2s.
4. In a build dir: `npm i @iconify-json/fluent-emoji-flat @fontsource/montserrat @fontsource/poppins`
   `python3 tools/reel/make_html.py configs/videoNN.json /tmp/wNN.json <build>/node_modules <build>/vNN.html`
5. `node tools/reel/render.js <build>/vNN.html audio/VideoNN.m4a <duration> reels/reelNN_<topic>.mp4`
   (needs Playwright + ffmpeg; ~40s for a 30s reel). Check a few frames before committing.

Note: configs/videoNN.txt must match what she actually said. Video 16 skips "You don't need to apply." and Video 27 skips "and it covers you from your seventy-fifth birthday" in the recordings, so leave those out of on-screen text too.

If align.py prints a WARNING about rough lines, the reel is still usable: those lines are timed by length within their stretch of audio. Check a frame or two in them. Known rough lines: V16 (2-4), V40 (5-6), V42 (5), V44 (1-2), V46 (2-4), V48 (4, 6).
