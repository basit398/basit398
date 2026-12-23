# Setup

1. Create a public repo named exactly like your GitHub username (the profile README repo) and push these files to `main`.
2. Create a classic PAT with scopes `repo` and `read:user`, then add it as the repo secret `ACCESS_TOKEN`.
3. Actions tab: run "Generate profile SVG" once. It then refreshes every 12 hours.

Edit `SKILLS` and `WEIGHTS` (bounty formula) at the top of `main.py`.
Local preview without network: `python main.py --test` (sample stats).

- `template.svg`: layout, colours and text.
- `sea.py`: the waves. `LAYERS` sets the height, number, speed and colour of each row.
- `assets/paper.webp`: the aged paper texture behind the poster.
- `story.py`: the opening story (about 12 seconds). `T` at the top sets the beats. The hero's frames are in `assets/hero.json`, rendered in `studio/`; the ship is drawn in `ship.py`. It replays on every page load, and is skipped for people who turn animations off.
- `fruit.py`: the devil fruit, Kumi Kumi no Mi (Weave-Weave Fruit). Its three strands are front end, back end and databases. Only rerun it to change the fruit: `pip install numpy pillow`, then `python fruit.py` (takes a few minutes, writes `assets/fruit.json`).

Fonts: Ultra (Apache License 2.0) and Zilla Slab (SIL Open Font License), subset to basic Latin.
The hero is based on a VRoid Studio sample model, released as CC0.
