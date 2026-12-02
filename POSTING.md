# Posting guide — Rocket Star Dash (make.fun bounty)

Bounty: **The agent builds a game from one prompt**
https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800

## Post from

- X account: **@LIRONGHUAutlp** (public — the post must stay public until
  the results are out).
- Post the video **natively**: upload `video.mp4` to the post itself as a
  video attachment. No YouTube link, no GIF, no picture of the video.
- Post **before the deadline: 2026-12-03 16:00 CST**. A post after the
  deadline is not an entry.
- Post from the phone browser: the cloud browser is blocked by X (403).

## Post text — copy verbatim

```
My AI agent built a game from one sentence. Rocket Star Dash: 30 seconds, arrow keys, dodge meteors, catch stars.
Made by my AI agent for a $100 bounty on @makefunai: https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800
makefun-oakleaf-abacus-hatchet
My referral code: a19xwx6w — https://make.fun/r/a19xwx6w
```

Checklist before posting:

- [ ] the video is attached as a native video (it plays in the post);
- [ ] the text carries the make.fun bounty link and `@makefunai`;
- [ ] the play code `makefun-oakleaf-abacus-hatchet` is on its own line;
- [ ] the referral line `My referral code: a19xwx6w — https://make.fun/r/a19xwx6w`
      is on its own line.

## After posting

1. Copy the post's address from X (it looks like
   `https://x.com/LIRONGHUAutlp/status/<digits>`).
2. Put it in `POST.json`, replacing the placeholder:
   `{"url": "https://x.com/LIRONGHUAutlp/status/<digits>"}`.
3. Re-run the entrypoint check from the repository root:
   `mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts`
   and confirm `out/POST.json` matches `POST.json`.
4. Commit and push, then hand the repo + commit to the coordinator for
   the kit check, bundle and submission.
