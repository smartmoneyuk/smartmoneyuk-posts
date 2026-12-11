# Real footage (B-roll)

Upload phone clips here (any .mp4/.mov). Name them by the shot list number, e.g. `B03_christmas_lights.mp4`.
Before use, convert each clip: `tools/reel/prep_broll.sh broll/B03_christmas_lights.mp4 broll/B03_christmas_lights.webm [start] [length]`
Then add `"footage": "broll/B03_christmas_lights.webm"` to any scene in a `configs/videoNN_v2.json`.
Never show faces of strangers, car number plates, card numbers, account numbers or personal addresses.
