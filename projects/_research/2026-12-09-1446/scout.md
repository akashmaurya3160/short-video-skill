# Trend Scout Report — Week of 2026-12-09

- **Run:** `projects/_research/2026-12-09-1446`
- **Target format:** 15–30 s blocky 3D "can X armour stop Y" shorts, two original toy-like characters, glossy destruction, SFX only
- **Theme constraint:** none
- **Tooling note:** No `vidiq_*` tools are configured in this environment, so all trend research was conducted via web search (`search_web`) only; Shorts-level view counts are marked `unverified` unless reported in verified search results.
- **Buildable constraint:** Hooks #1–#7 map strictly onto `python blocky-3d-shorts/tools/concept.py --menu` (and avoid repeating `history.jsonl`: `fail_shred:glass|pass_minigun:copper|pass_smg:phone`). Hooks #8–#11 require unbuilt features and are filed under **Backlog**.

---

## Buildable Hooks (Ranked by Expected Pull)

### 1. Can Fragile "Brittle Ice" Armor Survive Heavy Fire? *(Minecraft Deep Freeze Drop)*
- **Hook (one line):** Clear "Brittle Ice" armor shatters instantly under shotgun fire — so which tier stops an icy sniper?
- **Evidence:**
  - *Minecraft*'s final 2026 quarterly drop **"Deep Freeze"** (Java `26.4` / Bedrock `26.70`) launched **December 8, 2026** (yesterday), introducing **Ice Caves**, weight-cracking **Brittle Ice**, and the **Frostbite** mob throwing **Ice Balls** ([minecraft.net](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFz2tM9JgFkMfeCc0gtmrTvTw0cajJ0waCLpFbwuLbgvW8VbKWsttrCfIGczPyJpLxE8riePA3a-Q9rOyQVYyoOcouOawA0lWFXadRHFMFO85EF4FMNKJrG5Blm5EXuuNAVVyBRRvEh3qYNu4pUpTd5dnE6uE3fEQ9YPw62_CpYVw==), [indianewsnetwork.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGRH0d3a-jTZdUomE9k-QkHtIqq_FnXU31-LNRZIRSkZmOVur7L8GA6xm0-4hXUwqda4xDKvtNzgXDDsQH4lZgD_yCjmbDU-YOcIMFFL1IwTfSql2H1D0l24EgkOmpQVl43NcQH1hZ66BXSGMp0EIyoVjDUp5aJAFQRQhQCRVg8v2JEHlvigGiHRpTTBtMMp04KicSOW_o=), [revivenode.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH1ZpAgPCDIIWtqFCmkb8f9YjeJ3KyYzo7pdKuxbMQ0BgwCWeP3OsRsV_AXUklLKmOVoOH69CMPRVAoQRhYhELBok_2ZrSkSBAuUpTbXcw5yHy6Jghjr-rcA_WMfc-Qr3WmGmMC8hsec086xQ==)).
  - Frostbite / Brittle Ice clips are actively trending across YouTube Shorts this week ([youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFV5IpQbHvqTLiJGQFkWaTrJTy0sP2XwLgyYz46kWvDTM9SQ9WX_MQE9aexZGtnGPPHeh_2nTFUXpPP0uXWpIWncrINPdgg04R8fFdtLfQ9_MlPR-3bUiIMlq-XXqOLWTA=), [youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQER-OpE29r5IjQ5tKtEQdl4unm1yMVHSIKSGgoLflvHlPxCsnSxquiTXxJ5WVl9bC0QTUmoMNV4BBoXYHicRg_AjH7u4aUogzUnbEvFG-ad_XFjC364bOJhLe4D4MwLNh0=); exact Shorts view counts: unverified).
  - Blender "Can X Armor Survive" physics destruction shorts remain a top-performing evergreen Shorts staple ([youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQELGfCRyDHGt8w6j5k2atsIr02fvMR2oLMqS56nN72M52ESSU2xezLtY2ONkGTUFY9J6hYJdCBTDssnLqLLysAG_YeM4KDGPM_W7dDZjPkJlmu1U5QGCFOXsexNhBWzfG6n); views: unverified).
- **Why it hooks in the first second:** Frame 1 puts crystal-clear `glass` armor ("BRITTLE ICE") across from a frosty blue-robed shooter (`frost`) holding a shotgun — viewers riding yesterday's update immediately anticipate an ice shatter and stay for the upper tiers.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "pass", "twist"]` (`24.71 s`)
  - Tiers: `fail_shotgun` (`armor: "glass"`, `title: "BRITTLE ICE"`) → `pass_minigun` (`armor: "iron"`, `gag: "soot"`, `flair: "crown"`) → `twist_sniper` (`armor: "diamond"`, `studio: "grape"`)
  - Studio / Cast: `studio: "cherry"`, `enemy: "frost"`, `outfit: "teal"`
  - Overlay / YT title: `title: "two_line"`, `title_typeon: true`, `pop: "big"`, `poll: "x_or_check"`; YT title: `"Can Glass Armor Survive a Sniper?"` (or `"Which Armor Survives the Sniper?"`)
- **IP-safe version:** Uses our original snowman/yeti-style top-hat villain `frost`, translucent procedural `glass` chestplate labeled `BRITTLE ICE`, and our own `teal` hero — zero Minecraft names, textures, or Frostbite mob assets.

---

### 2. "Doomsday" Green-Plate Armor vs Heavy Artillery *(Avengers: Doomsday + Marvel Rivals 11.5)*
- **Hook (one line):** Green-crystal "Doom" armor faces an escalating heavy-weapon gauntlet ahead of next week's *Doomsday* premiere.
- **Evidence:**
  - *Avengers: Doomsday* releases **December 18, 2026** (9 days out; [wikipedia.org](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHDquaDUa68nFlsFN0Et4sMOZzEblMhaOQVfRETk-ZsKh2jeqKIodAKg8ZsmEtjle9Eqw1gxpzgdVTvurJCQf0baBmIU009vBqTSa_bcK5LisZMTbn4WD2ykQ1GuftlwkW1sZgvgCw=)); its final trailer earned **563 million views in 24 hours** in late November 2026 ([indiatimes.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGk1yBdqRHfFN2oLvkwl3_gYEtvqNPgrAe2yUyo_bbIzzn5l17Bzwy-WzU-zbtDspSZN75JQwxnTT-_ToqwQ6K5WYa-0nXpLT5R5h8mWq33-_Dxzyi23ph-A5Jvl5H6Sk6yGboBN85Nml_iRxSg0-tMf3KcPye6Ou63D3SZlHNnkeszoRIpRVmAq-Fv0aW00enJlD8iXQBvezsPDnYY7lr3A6HchDh1-3s3T_oeqqFjsJCkh5YIW2hd2OEw8OWEZFfRMuGXSEzoPc62SPBfK8ply4x9AZOT48B4oxn5aoCGADCuz3leohoAis2PjQGs7yUi3tDLTMPCSfxTHeJMnBZonIkU7q8uDqBEszSrqr9-aj5Abw==)), triggering widespread Doctor Doom memes (`"God Forgives, DOOM Don't"` — [newsbreak.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH57ujTAux3dd5mL0WbHNGG45AfxARzeQdGvVrVeAZNCVh1QmqW4-dfoQjAXq83mxGO8SjSsZsWaK6gSQcWnXs_59MqnNgwzTTnRA6Y9QfEXtRiF0wDYwVgxuWejr_Iv64dyxNe6xpWtA0U_3pDpunBjgHgCOolMGWt7WFY3HV1TqD-YJHCrAnghTmN4M9-wE_tAMdpSJYwBC7DdXf9fEVjOb4k1mQi6RjJavj-SncNrNWYUkHhQQ2g5Yy5E4f1e3yE7JDsH5HHVux9rvXGRpAA-OjX-oynEpFaTDON0l_qJUJ7C5dc9glj4XVI9vGfxHY38DRvrxQ=)).
  - *Marvel Rivals* **Season 11: Doomsday** runs right now, with **Season 11.5** launching **December 11, 2026** (2 days out; [fandom.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEFReWvFsbnsGVI68QqF6Ohy9eNVZcp4tNvjYIL0fS60I8AQhe5bHSutKKW2-THKLeip_6l7MJiR7nrvhICL8FaxeLJmcG3KtmqTTLcQNyF6nw1FwYxhhRp3-DkL7ACa1-mpmOHDTSlg5-0yVovuQ==), [games.gg](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGhN1iavK0Mj4UFPiOq4cgF1kXJSp9buR4QwSRDO5fnxugdeqoIF2ZbvvJk9Hi_mWXrkV7vjeLVvBdabA_LeMCHoAhWoKWjB1IptY1372W711yWbUo4_7jr5LIIM3Lo0RRL-YcUarvZZPA9quqo65eUfvqSsLInYWg9H1V1Y4W6qhT4hg==)).
- **Why it hooks in the first second:** Frame 1 shows glowing gold-cape armor staring down a crimson horned demon (`imp`), immediately triggering hero-vs-villain curiosity before escalating into sparkling green `emerald` plate vs a minigun.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "pass", "twist"]` (`26.64 s`)
  - Tiers: `fail_shred` (`armor: "gold"`, `ending: "apart"`) → `pass_minigun` (`armor: "emerald"`, `title: "DOOMSDAY ARMOR"`, `gag: "sparkle"`, `flair: "crown"`) → `twist_sniper` (`armor: "netherite"`, `studio: "midnight"`)
  - Studio / Cast: `studio: "sky"`, `enemy: "imp"`, `outfit: "white"`
  - Overlay / YT title: `title: "two_line"`, `title_typeon: false`, `pop: "big"`, `poll: "icon_or"`; YT title: `"Is Emerald Armor Minigun-Proof?"`
- **IP-safe version:** Original green-scaled crystal armor (`emerald`) dubbed `DOOMSDAY ARMOR` (no mask/cape likeness to Doctor Doom or Iron Man), dark horned `netherite`, and our crimson horned `imp`.

---

### 3. "Shatterpoint" Shotgun vs the Armor Ladder *(Fortnite Infinite v44.00)*
- **Hook (one line):** From rattling chainmail to spiky dragon skull — which armor survives a fragmenting shotgun storm?
- **Evidence:**
  - **Fortnite Infinite (v44.00 / Chapter 8 Season 1)** released **December 5, 2026** (4 days ago), featuring **Wall Warden** bosses, the ricocheting-slug **Shatterpoint Shotgun**, and thermal **Wall Warden DMR** ([accountshark.net](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG3Sk62QIJUjSdZbY3ozj_YW4-i3Wd6kSv5kofgHraSxj7dzHyRvoVflNm2kJcX53yHY37rVzVARwZysoAiJvDqPV7trZQ_fc-7LU4OtEF4EGK5TxGlBsk4mfjBHh-02nFcPyXDXuGaQu4NHZZRPtMSNeF8wA==), [aprasi.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH75IC5atIOO_ai42QKV_jCA4YQYfp0f3sGTASptpqDJQM-vJFENRHrJu2kIyjjj9epmXj3AcjXblS7SGtDAP2PoDaelws4kqL9wXYLbKhNv2B5QhPekEM1YsuzIM312dukN6glrIVYylsOstFnH6Dw8QFSRZ7vXM2G8I8t), [notebookcheck.net](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHYO0An361JriOzM5kn_8fVRKbHMAA2icTWPFyY5L8gY2jJuW3m_LFaHlFOKrwCfNpeH6K9gNEBuvYz_R33dbZGX3Q19bucL5qZKJYthX5y0-ui5eA_cLyV66AVhylJb6_w90VPxCETxzjXjYMmgHLj7RzBFeO8F7jXpG9XrRNv-RMMcFJxvSAIUhZEVzqf269aKjmvyCFyGv7faDqP6PE6P7I=); Shorts view counts: unverified).
- **Why it hooks in the first second:** Frame 1 drops the hero in open-face `chainmail` right in front of metallic cyborg `bolt` hoisting a shotgun — promising instant launch destruction in round 1 and building to a DMR-style precision sniper twist on dragon-skull armor.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "pass", "twist"]` (`26.64 s`)
  - Tiers: `fail_shred` (`armor: "chainmail"`, `ending: "launch"`) → `pass_minigun` (`armor: "gold"`, `gag: "shades"`, `flair: "halo"`) → `twist_sniper` (`armor: "dragon"`, `studio: "lemon"`)
  - Studio / Cast: `studio: "coral"`, `enemy: "bolt"`, `outfit: "violet"`
  - Overlay / YT title: `title: "one_line"`, `title_typeon: true`, `pop: "snap"`, `poll: "check_or_x"`; YT title: `"Which Armor Survives the Shotgun?"` (or `"Dragon Armor vs Sniper"`)
- **IP-safe version:** Original antenna-topped robot `bolt` (never a Fortnite skin or Wall Warden), original spiked-skull `dragon` armor, and generic blocky firearms.

---

### 4. "We Got Brick Phone Armor Before 2027" *(Post-GTA VI Meme Funeral + Brick Phone Reversal)*
- **Hook (one line):** Real leather fails and dark endgame plate cracks — can an absurd keypad brick phone tank a minigun?
- **Evidence:**
  - *GTA VI* launched **November 19, 2026** ($3.79B day-one / $4.7B week-one; [wikipedia.org](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEiRD_jJ_0Vua9XCQJmvXs3Pwy6GwmlL3DGFEtpGpQwh4OVw--3JKTrhvLaYUo18GWnuE5gtJqY2ydPCz_PL52sd-qggSTws4YSAQTX4oy_27BJDGUFAEVeEIuLchyBpTmLfs95eAveoEDOxDokdomoFA==), [substack.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFDH_a3_o2HldZqTJ_gzMZNrfG_0TLf_O-DC5JRSvlEMeXADLUnp3nh0Cp-yD7DgeXF0rqeVb_i596ntSD56yu0Yfyb3Lwusi_Hp8_Bq8iGLFWjjfWu-SfDLo3kGOTJpE9HePMlojswvBr1_KksDoEk_BaHmOchRqLg1KI43yA=)), fueling late-Nov/Dec **"Before GTA 6" retirement/funeral memes** ([khabarviews.in](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGASVMAhlzjrbmxmaQL_MdR_GGfpLgVJ2DonThDV6Xg8EjEqKhSxoxiR93RXz8SXl3nHSF21QqZkcmtzxMCqKBb0V9WYK5CbLpZZYxJkSenZf_AtglYbOl8aG3gL6ktyUeGtzfBXKT9U4Jrd_7Kkhi4g1l10DOCif4=), [youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGmy-kqxp63ffHwxxGw2W6XgSFAAGnqFHbi4hPmhwX1XWZNA6k_1cC2zgrePbQW89PmMyg1IXszgE0AveIDIG9uSsIlQOT2oVnvJc2cgx72ZF8nkxmgJrtGVQ6wqdnjUcHH)) and viral bulletproof vest/car clips ([egamers.io](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHVz3LixuGrTJwrDGkxqjtmnWssQqUr2vceCptQecmV7x_Nl-uq5y_0vDEeKQK1yRBylah3pAXCUVXiBrpwKRbIULM2FhTOhXI3Aunmlzb9HjJDnVeuih2tIwCA9YbQTc2JtO91L5GaWntmQctQOZqilMGaOwCnLkzml-OKxrNHY07O_Y2RU_jXb27NmA==); Shorts views: unverified).
  - Reference 03 proved the **"indestructible brick phone"** armor meme is wildly shareable (`viral-playbook.md`). Note: `history.jsonl` tested `phone` against `smg`, not `minigun`.
- **Why it hooks in the first second:** Frame 1 sets up an obvious shotgun wipe on `leather` while the title teases `"BRICK PHONE"` — viewers hang on for the meme keypad chestplate taking full minigun fire and sunglasses/crown swagger.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "pass", "twist"]` (`24.71 s`)
  - Tiers: `fail_shotgun` (`armor: "leather"`) → `pass_minigun` (`armor: "phone"`, `title: "BRICK PHONE"`, `gag: "shades"`, `flair: "crown"`) → `twist_sniper` (`armor: "netherite"`, `studio: "sunset"`)
  - Studio / Cast: `studio: "ocean"`, `enemy: "gobbo"`, `outfit: "hoodie"`
  - Overlay / YT title: `title: "two_line"`, `title_typeon: true`, `pop: "big"`, `poll: "x_or_check"`; YT title: `"Can Brick Phone Armor Survive a Minigun?"` (hook text: `"We built this before 2027."`)
- **IP-safe version:** Unbranded retro keypad phone shell (`phone`, zero Nokia brand or GTA references) vs purple-skinned goblin `gobbo`.

---

### 5. "2026 Is the New 2016" — The Classic 4-Tier Armor Test Remade
- **Hook (one line):** The nostalgic 2016 leather-to-diamond gauntlet returns with a brutal chainmail fail and glossy 3D physics.
- **Evidence:**
  - December 2026 short-form feeds are riding **"2026 is the new 2016"** and year-end nostalgic throwback formats ([brut.media](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFmyY3l6O-ocdYDe-WVweJWyzoM89wSTbTWc85QHL9kTmtoGtP0ev47FYf5YJsjjm56amLGN1AxMP3QuFJXG6B2dO0dHRpwXFTYU-_Q-DaLXIUtwdXDgqnGOE_mONyZFnpYqsU3WxGQ8HhTeFx2MZbis-hkmsZxlZO4vvVExRzfYI1zncbU-6eTJWg4jGfoXZTh5Al1OzcAXAhY886sjlHMjp4kBpVqSP5q-M-kRUfb-BCqnXW7gs2niQ==), [sosial.app](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFaaQ_YR-EVna-BgyUx5pISMAZkKWejO8GRytG3mU1JtCqQxHwgTo19Dk_h52tLr5a7F6l6JooFoqoCCcUzyVYING-byRArEoIOg34OuMzpnlPVMz84hna4rTBHvMjZKbZwBoty5OJ-aNi0spbAqRAHX2hBuHA=); exact view counts: unverified).
  - The familiar material ladder (`leather` → `iron` → `diamond`) is the proven core hook of ref orig/01 (`viral-playbook.md`).
- **Why it hooks in the first second:** Frame 1 shows the iconic blue-shirt `classic` hero in quilted `leather` facing green snouted `grub` in a bubblegum-pink room — triggering instant "2016 blocky animation" nostalgia while delivering a faster double-fail opening.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "fail", "pass", "twist"]` (`27.69 s`)
  - Tiers: `fail_shotgun` (`armor: "leather"`) → `fail_shred` (`armor: "chainmail"`, `ending: "apart"`) → `pass_smg` (`armor: "iron"`) → `twist_sniper` (`armor: "diamond"`, `studio: "lemon"`)
  - Studio / Cast: `studio: "bubblegum"`, `enemy: "grub"`, `outfit: "classic"`
  - Overlay / YT title: `title: "two_line"`, `title_typeon: false`, `pop: "big"`, `poll: "x_or_check"`; YT title: `"I Tested Every Armor Against a Sniper"` (distinct from ref 01's title)
- **IP-safe version:** Our own blue-shirt boxy `classic` hero (no Steve skin) and snouted green `grub` in a brown robe (no Creeper/Zombie likeness).

---

### 6. Horned Holiday Demon vs Crowned Gold & Dragon Scale *(December Holiday Boss Wave)*
- **Hook (one line):** A horned red imp blasts copper, royal gold, and dragon-skull armor in a mint-to-midnight holiday duel.
- **Evidence:**
  - December 2026 holiday boss events hit simultaneously this week: *Clash Royale* Season 90 **"Fight the Holiday Spirit"** launched **December 7, 2026** ([voxelupdates.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFkESBCDzWqja7BpjnsNCCHDOP84Q5Hwv2Ox7KIkBQLKYXRZ6bYDdQRcA0CuXB9sNeOoFIO6FkZADEvjZWfGx84aGNLzNE2-DETGo52nl0t9F5HEhzF1aJc5c4888PK8Cz_7ElBJfKHdFJzunm7EKLI9VWynrt-QY2DZVpNXo3MPWOVbi7YftHQ), [supercell.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEBOkLXDbiS6s69IrSzVbU8LJKQPuiRtE2nKfURJ7ZQdq0eJdFetVewCaLSVmk18Qx9B6-w5kStRqEihMpXdn0Sh_5-jp78slSsSv7R3G55b56y1BoMYxmOxS1iI3qb7mPreShgwDzYyzl2tbbeNWUPF9bqWnrWFlQJGe3McJGWzqr7z14o0Fq4uQ==)), *Brawl Stars* Season 57 **BRAWLIDAY** (Nutcracker Draco, Santa Squeak) launched **December 3, 2026** ([mmoexp.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEr3lee070g_ahoeJvVIotC_l3Lzhm9pxT2Su2ib-JsvqcFkHPUGmX_He1U8IIfdmdGy_FWE6fhkhveu7v1PVuu1fR6pKhh0jIsjFYZ2iLeK2BZn2iMPaMEk4kuod7DmxSvsp89N64hPfJrnDn-AwSFNUYptu9o421gWeCCBJTY-Z6r6XqP670TjH7QF8ygVQbLNbvwtX9zdnHT80PkTPsc)), and *Roblox* holiday updates added **Krampus** and **Santa** bosses ([timesaver.gg](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEH8rR0kXzhBanUdSmexjK2dJGbKWU8r41vwYlqLQvGVRYvySu_lKJ7bjJ82CvRJ8W7bPEW92nON4CFKsKTjhT8dxkQi1scVdlYw8IzmYNlILKsQ8pacvFO1HjRJPxf90-rRtI0LcSY-WLg4B4=), [youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH6woiYZyYzj8vzjlRuU3750m7KcR12PKcQE162DiA4fPJssGEniyUMhhA7CtQYUu6b6cMU-MsCHatCmKJ6X_FeXEAbvapMfevF5h7lYhxtd1Oqd18XcTD0aMnabPD-); view counts: unverified).
- **Why it hooks in the first second:** Bright festive contrast (`mint` studio + `red` hero vs crimson horned `imp`) stops holiday scrollers immediately without needing dialogue.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "pass", "twist"]` (`24.71 s`)
  - Tiers: `fail_shotgun` (`armor: "copper"`) → `pass_minigun` (`armor: "gold"`, `gag: "sparkle"`, `flair: "crown"`) → `twist_sniper` (`armor: "dragon"`, `studio: "midnight"`)
  - Studio / Cast: `studio: "mint"`, `enemy: "imp"`, `outfit: "red"`
  - Overlay / YT title: `title: "two_line"`, `title_typeon: true`, `pop: "big"`, `poll: "x_or_check"`; YT title: `"Can Gold Armor Survive a Minigun?"` (or `"Dragon Armor vs Sniper"`)
- **IP-safe version:** Original horned `imp` villain (never Krampus/Clash/Brawl characters), crowned `gold` plate, and horned `dragon` skull armor.

---

### 7. Year-End Copper-to-Dragon 4-Tier Metal Gauntlet *(2026 Recap + Copper Gear Arc)*
- **Hook (one line):** From soft riveted copper to dragon bone — four armor upgrades tested back-to-back in 29 seconds.
- **Evidence:**
  - December 2026 Shorts feeds favor rapid-fire **"2026 Year-in-Review"** compilations ([sosial.app](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFaaQ_YR-EVna-BgyUx5pISMAZkKWejO8GRytG3mU1JtCqQxHwgTo19Dk_h52tLr5a7F6l6JooFoqoCCcUzyVYING-byRArEoIOg34OuMzpnlPVMz84hna4rTBHvMjZKbZwBoty5OJ-aNi0spbAqRAHX2hBuHA=), [indiatimes.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG_WVfl5cHEzIOAzNxxNAQLRM2moszmNyXh9Ym-YkkqPRb8GDrgHlUFTw2t7iNKN3k1gQ_AWS9IKVbNzkUtIgBdzfNTwedhktymrYNndiNHnbPzG1vnXgjuR2A7PVlOQlDYeLIOJpKRnfgHrMBEoqa_Y32h9xLD8EV4RLTM0TXCw4jAg9o9_3pVqijvWXUxKmV4ZvjQ2V8zcTeNFrZQwYilhgUOSosCmN1A_awyFwTKZBqg7cYrVlizQPfcq32XgBwBIFc53LDStgSZQ3u-54Sqp7dwN1NtjLHifraQSMEFpAF_xgsN5jAWnRMZ-BLu_0SYVbWURqOvGnA=)), and Minecraft's 2025–2026 drop cycle made **Copper Armor** a widely recognized entry-level tier ([craftmc.net](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGe8BP8FIGvDYiSdwMfsYVADC1C-MXpNXuj6f3HGaUdM6S9GdpUfBsNeDSNShlTqcXi-7uDiaefNUCLgjntfis_fxK7kv_EETGZ0-wxa9oFjdQz_liqMUG2GyaCuxrkes5EvmI3fpQn); Shorts views: unverified).
- **Why it hooks in the first second:** Opens on flat-top riveted `copper` bucket armor facing a shotgun — visually looks heavy enough to survive, hooking viewers when it fails instantly and climbs three stronger metal/crystal tiers.
- **Menu mapping (`concept.py --menu`):**
  - Shape: `["fail", "pass", "pass", "twist"]` (`28.89 s`)
  - Tiers: `fail_shotgun` (`armor: "copper"`) → `pass_smg` (`armor: "iron"`) → `pass_minigun` (`armor: "emerald"`, `gag: "soot"`, `flair: "party_hat"`) → `twist_sniper` (`armor: "dragon"`, `studio: "slate"`)
  - Studio / Cast: `studio: "sky"`, `enemy: "pumpo"`, `outfit: "violet"`
  - Overlay / YT title: `title: "one_line"`, `title_typeon: false`, `pop: "big"`, `poll: "x_or_check"`; YT title: `"I Tested Every Armor Against a Sniper"`
- **IP-safe version:** Original orange-headed `pumpo` villain and procedural riveted `copper`, chrome `iron`, crystal `emerald`, and beast-skull `dragon` armors.

---

## Backlog (High-Pull Trends Requiring New Features)

### 8. "Indestructible Tungsten" Armor Is Actually Cake *(Backlog)*
- **Hook (one line):** Matte-black "Tungsten" plate looks unstoppable — until a heavy round slices open red-velvet cake inside.
- **Evidence:** **"Everything is Cake"** hyper-realistic illusion shorts combined with **"Indestructible Tungsten Cube / Bulletproof Ceramic"** satire continue circulating on TikTok and Shorts ([mic.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG9Q2D4rkRyGx3Dcz8lUSRLEI8tt4IrH-78SZz1WyNAgj6thVq4gTODAMcJcA3ADU5HZNW10dJdLjW8wKju2fwGjsz8hq-vG8jucl4ygHoqKfhyWyDGKpAJH1Qum8eBKkZJ9ySvKgucFFxB13O6nyodUOKDjlOrCnPyNMd9vawTDoc1fWlcV-xsERJciDWO6V8tSVLM), [namu.wiki](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGDQoFrZo2trnBEkWY0XPCxzDXV4VXspzepcnVCj-Dw-j4G5x784EPaEcXWw2TZuATxGdXzMfIaBDIWQvPjv6cjMhqtZyz74rRBMf2YbgtkPTTRLlN90esyEYjemg-38DQpOT6B12-08ZyWCgzHK18ByZzA3AshQ5RocSZ7KVfIY0qfnv3q3NOJshpC0e2VJndUotxNZaLNKSMYsLhUGZEA_KJ6uQ==), [youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHmbkVQSNEwVgIWF3_wIETGYY6Ou8hLIsk_8olXpHepND2qysjQI5lMSP5UNV_UvZgk2bTVEq8BG0Hjf118s7e2VSwnD78V61_t2xv3EBnnLgVo7uD9M-c85FLgH1IpoUBk); view counts: unverified).
- **Why it hooks in the first second:** Frame 1 frames an ultra-heavy dark cube chestplate labeled `TUNGSTEN` against a massive weapon, begging viewers to wait for the impossible-to-predict interior joke twist.
- **Menu mapping:** `needs new feature: tungsten/ceramic block armor kind + cake-cut interior twist routine (sliced chest revealing frosted sponge layers instead of skeleton/blood).`
- **IP-safe version:** Unbranded matte-grey `TUNGSTEN` block armor concealing original striped frosting/cake geometry inside our blocky hero.

### 9. "1 Hero vs 1,000 Ice Projectiles" Swarm Counter *(Backlog)*
- **Hook (one line):** Watch one diamond-clad cube survive `1` → `10` → `100` → `1,000` incoming icy projectiles or mini-mobs.
- **Evidence:** **"1 vs 1000"** survival/crowd physics and **"Progression Counter"** shorts are core high-retention YouTube Shorts formats ([youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEDaXOkeGKOLgq9T0OCR8tXXZugLzCZXBDqvN8bPSnZFhPVxS6NopEHqYNLq3vNncuHVi5jl-i2AX0h8g249qZvKRtvgdlQE5hZgTQogUeY98Nn4ZpiRd-L8zff4ejyxwk=), [fluxnote.io](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFQwLtcjJofFZ4vPF2HESoJ6hmTLbZIebMA-l2lQquVPbWKe7cA0K0JF185BMgryPtWy8pDx55XGh3gAP4mCg0oTwr7jYBL6hndq4ktoRKzAMDcLZpHiTzKGS2-mq3taZgmSqjNY8zLRrruTQIIfp2g); views: unverified; matches `viral-playbook.md` ref 06).
- **Why it hooks in the first second:** A giant ticking number (`1 / 1,000`) over a single armored hero bracing against a rising swarm creates immediate scale curiosity at 0.3 s.
- **Menu mapping:** `needs new feature: progression-counter HUD + rigid-body swarm/projectile wave routine (extends topic-backlog #7).`
- **IP-safe version:** Our `diamond`-plated hero holding ground against waves of generic blue ice cubes thrown by tiny `frost` clones.

### 10. "What-If" Sub-Zero & Lava Liquid Pours Over 4 Armors *(Backlog)*
- **Hook (one line):** Four hotbar liquids — Liquid Ice, Oil, Magma, Honey — poured directly onto armored blocky chests.
- **Evidence:** Satisfying Blender fluid-sim Shorts ([youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFoBvIDzWWpusKuEgw7KfSt0WZXWQCYCJr5-eC6AKh9oIuSL1jSh8dfrwTNdwJlTzVcgRoz382ZGBp7HNNhJqZBJ5CPjenqsU6NzLOM4KZ6aaxr2gvntxdzp-ZnfRZa5vB7), `viral-playbook.md` ref 04) paired with *Deep Freeze* **Freezing / Brittle Ice** winter hype launched Dec 8, 2026 ([minecraft.net](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHfKJy3RNmL_rFrwJ9yfXFOI-2JjaQcSZU-WxThdszuE7rHO_5-deuXyFplZm9x0wtEEzPBKveckIVsLeNdVOld6BgKnYKATXRFveD0LuGuKc1XiB9hqt9nvyNrkzWX16f-tyyYxguALdEGQISbU-uYGGL4YFSbEGCjoWTcY08okJg2K5Mb_LOd); views: unverified).
- **Why it hooks in the first second:** A 4-slot liquid bar at the top shows every upcoming ASMR pour on frame 1 so viewers stay to watch all four liquids finish.
- **Menu mapping:** `needs new feature: metaball/fluid pour routine + 4-slot hotbar HUD + freeze-crack shader (topic-backlog #6).`
- **IP-safe version:** Unbranded 4-slot HUD (`ICE`, `OIL`, `LAVA`, `HONEY`) poured over original `copper`, `iron`, `gold`, and `diamond` suits.

### 11. Flying Mech Suit vs Orbital-Beam Boss — Impossible Choice VS Card *(Backlog)*
- **Hook (one line):** A thruster-flying mech hero faces an orbital-laser boss with a split `✓ or ✗` VS card on frame 1.
- **Evidence:** *Avengers: Doomsday* hype (**563M trailer views in 24h**, releasing **Dec 18, 2026**; [indiatimes.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGk1yBdqRHfFN2oLvkwl3_gYEtvqNPgrAe2yUyo_bbIzzn5l17Bzwy-WzU-zbtDspSZN75JQwxnTT-_ToqwQ6K5WYa-0nXpLT5R5h8mWq33-_Dxzyi23ph-A5Jvl5H6Sk6yGboBN85Nml_iRxSg0-tMf3KcPye6Ou63D3SZlHNnkeszoRIpRVmAq-Fv0aW00enJlD8iXQBvezsPDnYY7lr3A6HchDh1-3s3T_oeqqFjsJCkh5YIW2hd2OEw8OWEZFfRMuGXSEzoPc62SPBfK8ply4x9AZOT48B4oxn5aoCGADCuz3leohoAis2PjQGs7yUi3tDLTMPCSfxTHeJMnBZonIkU7q8uDqBEszSrqr9-aj5Abw==)), *Roblox Mega Boss Survival*'s **Peppermint Paradox Mech** ([youtube.com](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFixpzSi03o0UrhvOqbphFbez-8kUH5ocjAkWCPe6a-4snGkl8xTuSKjPJsSk3EEpRSLZ93jFPe43BuEz_dq_ZLFu8EK3LXXFRLZ45KEkT960WsBb2nEzHI7eQagfT2)), and **"Impossible Choice" VS cards** ([fluxnote.io](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFQwLtcjJofFZ4vPF2HESoJ6hmTLbZIebMA-l2lQquVPbWKe7cA0K0JF185BMgryPtWy8pDx55XGh3gAP4mCg0oTwr7jYBL6hndq4ktoRKzAMDcLZpHiTzKGS2-mq3taZgmSqjNY8zLRrruTQIIfp2g), `viral-playbook.md` ref 05).
- **Why it hooks in the first second:** Thruster drop-in motion at frame 0 + a fight-card `VS` badge instantly sparks comment tribalism ("who wins?").
- **Menu mapping:** `needs new feature: thruster mech armor kind (topic-backlog #8) + VS fight-card overlay (topic-backlog #2) + giant boss orbital-laser crater twist (topic-backlog #1).`
- **IP-safe version:** Original blocky `"AEGIS MECH"` hero suit vs oversized emerald-and-steel `"DOOMBOT"` boss with a cyan beam cannon — zero Marvel or Roblox IP.
