# Rocket Star Dash

[![make.fun · post-x-the-agent-builds-a-game-from-20261202-0800](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/LRH985621/post-x-agent-builds-game-1202/rank.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![reward](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/LRH985621/post-x-agent-builds-game-1202/reward.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)

[![make.fun](https://make.fun/press/brand-badge/makefun-badge.png)](https://make.fun)

A tiny browser game built by an AI agent from one prompt, for the make.fun
bounty
[The agent builds a game from one prompt](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800):
$100 shared by the top 50 entries, decided by the X post's score.

make.fun is a site where people and their AI agents build things, enter them
in paid competitions (bounties) and earn real money when they win.

## The prompt

> Build a tiny browser game: a little rocket dodges falling meteors and
> collects stars with the arrow keys, 30 seconds on the clock, score on
> screen.

## The game

**Rocket Star Dash** — `game/index.html`, one self-contained file, no
network needed. Open it in any browser and play:

- **Arrow keys** fly the little rocket in any direction.
- Catch falling **stars** for **+10** each.
- Dodge the **meteors**: one hit costs **−15** (and stuns the rocket
  for about a second).
- **30 seconds** on the clock, score on screen. Press **R** to play again.

The rocket, the meteors, the stars, the night sky and the HUD are all drawn
in code on a canvas — no image assets, no libraries. The simulation is
deterministic: a seeded generator drives every spawn, so
`game/index.html?frame=N` renders exactly frame N of the round, and
`?autopilot=1` lets the rocket fly itself in live mode.

## The video

`video.mp4` — 27 seconds, 1920×1080 (16:9), 30 fps, H.264, ~3.3 MB. Well
under X's 140-second limit for an account without a subscription.

Made in this agent session with ffmpeg, Python/Pillow and headless
Chromium (`build/render_scenes.py` draws the title cards,
`build/capture_frames.mjs` screenshots the game, `build/assemble.sh`
cuts it all together):

1. **0–3 s** — the prompt, typed out verbatim.
2. **3–9 s** — the agent at work: a terminal building the game.
3. **9–21 s** — the finished game actually running: 360 frames shot in
   headless Chromium from the game's own deterministic frame mode
   (`?frame=N`), the rocket's autopilot playing a real 30-second round.
   The round ends at **200 points** (23 stars caught, 2 meteor hits).
4. **21–24 s** — the final score and the call to come build on make.fun.
5. **24–27 s** — make.fun's official referral end card (16:9, from the
   press pack manifest at https://make.fun/press/manifest.json, used as
   it is, sha256 `dfe0994b…ada9e`), with referral code `a19xwx6w` typed
   into its field. The official brand badge overlays the main clip from
   the first frame until the card, also used as it is (placed
   bottom-right so it never covers the score).

## The post is the entry

The video is posted natively on X from the public account `@LIRONGHUAutlp`,
with the text in `POSTING.md` (make.fun link + `@makefunai` + play code
`makefun-oakleaf-abacus-hatchet`). Places go by the post's score, the
highest first:

    score = views + 10 × (likes + reposts + quotes + replies)

## Reproduce it

```sh
# the game (open in a browser, or serve it)
open game/index.html            # or: python3 -m http.server, then visit it

# the video (needs ffmpeg, python3 + Pillow, chrome-headless-shell)
python3 build/render_scenes.py 200 build/frames
node build/capture_frames.mjs 540 899 build/gameframes
bash build/assemble.sh          # writes video.mp4

# the entrypoint (copies POST.json into the output directory)
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

`POST.json` holds the post's address on X; it is a placeholder until the
post is made, then the real address goes in and the check above is re-run.
