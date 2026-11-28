# Platform Rules — how Influencer in a Box personas stay alive

This is operational guidance, not legal advice. Platform policies change;
re-check the current terms for any platform you post on.

## 1. AI labeling is always on

- The persona's bio states she is a virtual / AI-made creator. Always.
- The platform's own AI-content label is switched ON for every post where
  the platform offers one (e.g. Instagram's AI label).
- Captions built with `influencer_in_a_box/captions.py` carry a disclosure line by
  construction. Removing it is a bible violation, not a style choice.
- Disclosure is never hidden in a hashtag tail, a comment, or a Story that
  expires while the post stays up.

## 2. Disclosure requirements

- **To audiences:** virtual, AI-made, human-run — in the bio, in the profile
  settings, and on the content itself where the platform supports it.
- **To sponsors (when that gate eventually opens):** full AI disclosure in
  writing before any agreement. A sponsor who thinks they're hiring a real
  person has been deceived, and the deal is void on our side.
- **To buyers:** a digital product sold by a persona is sold *by a persona* —
  the sales page says so.
- **Never:** fabricated biography presented as fact ("I was born in…"),
  fake "candids" of real places presented as the persona's real life, or
  any denial of being AI. The claims linter (`influencer_in_a_box/claims_linter.py`)
  rejects the caption-level versions of these in code.

## 3. Why mass automation gets accounts flagged and banned

- **Velocity signals.** Platforms rate-limit and checkpoint accounts whose
  behaviour doesn't look human: bursts of posts, follows, comments, or DMs
  in minutes. On 2026-11-28, a burst of 10 posts in ~9 minutes on a real,
  weeks-old, otherwise well-behaved account triggered an Instagram
  "confirm you're human" checkpoint requiring mobile-number verification.
  That was ten posts. A farm doing 20 posts/day × hundreds of accounts is
  painting a target on every one of them.
- **Duplicate / templated content.** Hundreds of near-identical personas
  posting near-identical content is the pattern spam systems are built to
  find. One persona with a consistent, varied, human-paced feed is not.
- **Inauthentic engagement.** Comment-bait keywords, follow exchanges, and
  bot engagement pods are independently bannable behaviours on most
  platforms — the linter rejects the caption patterns, and the bible bans
  the mechanics.
- **Undisclosed AI / impersonation.** Personas presented as real people
  violate AI-disclosure and impersonation policies; when (not if) they're
  identified, the account and often the operator's other accounts go with it.
- **Unofficial automation.** Posting through unofficial APIs, scrapers, or
  credential-sharing bots violates platform terms and is the fastest route
  to a permanent ban.

## 4. Human-in-the-loop posting, official routes only

- A human approves every post — exact image + exact caption — before it
  goes up. The approval is recorded (name + timestamp) in the QC gate.
- Posting happens through the platform's official app / web UI or an
  official, platform-sanctioned API — by the human operator.
- Influencer in a Box deliberately ships **no auto-poster**. The engine ends at
  an approved, linter-clean, pacing-checked candidate. The last step is a
  person's hands, on purpose.
- One account, one persona, paced like a person: default 1 post/day,
  hard ceiling 3/day, enforced by `influencer_in_a_box/scheduler.py`.
