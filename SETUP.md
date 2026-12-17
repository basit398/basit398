# Setup

1. Create a public repo named exactly like your GitHub username (the profile README repo) and push these files to `main`.
2. Create a classic PAT with scopes `repo` and `read:user`, then add it as the repo secret `ACCESS_TOKEN`.
3. Actions tab: run "Generate profile SVG" once. It then refreshes every 12 hours.

Edit `SKILLS` and `WEIGHTS` (bounty formula) at the top of `main.py`.
Local preview without network: `python main.py --test` (sample stats).
Tune the fruit shape: `python main.py --ascii 0` prints a frame.

Fonts: Rye (Sorkin Type) and JetBrains Mono, both SIL Open Font License, subset to ASCII.
