# Monetization rules every short must pass

Read on 2026-12-09 from YouTube's own pages (sources at the end). Policies change: re-read the sources when one of them shows a newer date, then update this file and `tools/monetize_check.py`.

## The rules that matter for us

1. **Shorts revenue needs volume (from 2027-02-01).** To earn a share of the Shorts Creator Pool in a month, the channel needs **at least 10 million qualified Shorts views in the 90 days** ending on the 15th of the month before. Below that, there is no Shorts share that month (long-form still earns). So a channel needs either steady volume or regular hits. That is why the slate posts daily and makes sequels fast.
2. **"Inauthentic content" is the biggest risk for us.** It was renamed from "repetitious" on 2025-07-15 and clarified on 2026-07-16.
   - **Not monetizable:** "generic, repetitive or template-based" content easily made "with AI, computer-generated imagery (CGI), or templates", with little variation from video to video. "Templated storylines" are named.
   - **What is OK:** a series where "each video has a distinct storyline, focus, or concept", and the same intro and outro if the bulk differs. The test is that "the substance of each video should be materially varied", and automated tools are fine if the result shows "your creative vision".
   - **It is judged per channel**, not per video: reviewers look at the main theme, the most-viewed and newest videos, and the metadata. A channel with too much of it loses monetization, and one dedicated to it leaves the Partner Program.
   - So every short needs its **own idea, hazard and payoff**, not the same template with the numbers changed. The variety gate below enforces this.
3. **"Off-putting or distressing" content is not monetizable.** This means content designed to distress or manipulate to chase views, or that "repeatedly uses disturbing themes (such as violence or loss) without building a cohesive narrative". Our violence must stay a **comic story**: a setup, a reaction, a payoff gag. Never violence for its own sake.
4. **Advertiser-friendly: playful, unrealistic violence is fine; gore as the focal point is not.**
   - Violence that is "unrealistic, playful, and generally acceptable for all ages" is suitable.
   - Content whose focal point is blood, violence or injury is not. Graphic content in the **first 7 seconds** is ineligible.
   - → **`gore` stays false** (scorch marks, dizzy stars). Never blood in the hook.
5. **Child safety: never market a violent cartoon to kids.** Cartoons with violence that are labelled as for kids in the title, description, tags or audience setting are removed, and can cost the channel.
   - → Set the audience to **"No, it's not made for kids"**.
   - → Never put "kids", "for children", "toddler", "nursery" or similar words in the title, description or tags.
   - Blocky cartoon characters already appeal to children, so the metadata must not push it further.
6. **Reused content.** Ineligible: content uploaded many times by others, compilations with no original content, and clips taken from elsewhere. Everything we make is drawn in code, so we pass, as long as we never include others' footage, sounds or music without a licence.
7. **Music.** Using music does **not** reduce a creator's share any more (creators keep 45 % either way).
   - Use only tracks we may use: YouTube's Audio Library or Shorts library, our own, or ones with a written licence.
   - Record every track in `sounds/CREDITS.csv` or `<project>/sfx/CREDITS.csv`.
   - A Short over **one minute** with claimed content cannot be monetized: ours stay at 60 s or less.
8. **AI disclosure.** Only realistic synthetic people, places or events need YouTube's "altered or synthetic" label. Our clearly animated cartoons don't. AI personas giving health, finance or legal advice cannot be monetized; we never make those.
9. **No other channel's name or brand.** Styles are free to use (a look, a format). Names, logos, characters and exact titles are not.
   - Our style notes say "Zack D. Films-type" or "Kurzgesagt-style" for **our own reference only**.
   - Never on screen, in a title, a tag or a description. The same goes for game names on screen (SKILL.md "Rules").

## The gate

`python tools/monetize_check.py <project>` (also run by `make.py check`). It fails the short (exit 1) when:
- `gore` is on and blood can appear in the first 7 s;
- the title, description or hashtags target kids;
- an on-screen title uses a game or brand name;
- the length is over 60 s;
- a real sound or music clip has no row in a `CREDITS.csv`;
- the short repeats an earlier one: the same story fingerprint, the same YouTube title, or the same format, hazard and look as one of the last 10.

It warns when:
- the same format runs three in a row;
- one format is over 60 % of the last 10;
- brand names appear in the metadata;
- gore is on at all;
- the concept has no one-line "why".

A warning is not a block, but read it.

Before upload, by hand:
- set the audience to "No, it's not made for kids";
- no altered-content label (animation);
- make sure the description says what the short is, not what other channels made.

## Sources

- YouTube Shorts monetization policies (read 2026-12-09): https://support.google.com/youtube/answer/12504220
- YouTube channel monetization policies, inauthentic and reused content (read 2026-12-09): https://support.google.com/youtube/answer/1311392
- Advertiser-friendly content guidelines: https://support.google.com/youtube/answer/6162278
- Child safety policy: https://support.google.com/youtube/answer/2801999
- Made-for-kids rules: https://support.google.com/youtube/answer/9528076
- TechCrunch, 2026-07-20, on the July 2026 clarification: https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
