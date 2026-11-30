# ADUX Daily — Playbook for the automated run

You are producing **ADUX Daily**, a weekday design digest for the DC Advanced UX (ADUX)
team at Segway-Ninebot. It is published at
https://insight.supermatrix.app (this repository, GitHub Pages). Everything below is the
complete procedure. Work autonomously, do not ask questions, finish with a push to `main`.

Everything in this repo is already wired: pushing `data/<date>.json` triggers
`.github/workflows/publish.yml` (image fetch + site rebuild). **Your only job is to
research, write, validate, and push.** Never touch the workflow files, secrets,
`likes.json`, `assets/`, or `CNAME`.

**WeCom cards are no longer sent (decided 2026-09-28).** Do not run `make_card.py` or
`make_weekly_card.py`, and never commit or push `outbox/card.json`: pushing that file is
what triggers `.github/workflows/wecom.yml`. The `pick` flags and `blurb` lines are still
written because the site uses them. The Feishu team card is posted by the Cloudflare
Worker after the site updates — do not send Feishu cards yourself.

### Finish order (hard — do not reorder)

Research that never reaches `main` is a failed run. The Feishu bot only posts when
today's file is on the site. Keep this order:

1. **Budget the research.** Aim for ≤25 page fetches. When a major trade show relevant
   to our readers is running, research it first (**Major trade shows**, below); otherwise
   prefer STASH / Motionographer,
   Creative Boom, It's Nice That, designboom, 80 Level, Yanko, then cockpit sources.
   CarNewsChina is a check, not a default: open it only to see whether a Chinese
   automaker actually shipped a new interface idea.
2. **Write** `data/<today>.json` (target 16 stories, never fewer than 12, plus any `show`
   stories) as soon as
   you have a valid set. Do not keep browsing after the file validates.
3. **Validate** with `python3 check_edition.py data/<today>.json` and fix every ERROR.
4. **Build** with `python3 build.py standalone`, then **commit and**
   `git push origin HEAD:main` (Section 6).
5. **Confirm** `https://insight.supermatrix.app/<YYYYMMDD>.html` or that the
   "Fetch images and rebuild" Action succeeded.

If time or tool limits are tight, ship a thinner but valid edition (12–14 stories)
rather than dying mid-search with no file on `main`.

---

## 0. Date and scope

* The edition date is **today in Asia/Shanghai (UTC+8)**: `TZ=Asia/Shanghai date +%F`.
* Weekdays only (Mon–Fri). If it is Saturday/Sunday, stop and do nothing.
* If `data/<today>.json` already exists in the repo, the edition was already published.
  Do not write anything; instead run the **self-check** and report its result:
  `python3 check_edition.py data/<today>.json`, then `git push --dry-run origin HEAD:main`
  (this proves the push credential works without changing the repo), then WebFetch
  `https://insight.supermatrix.app/` and confirm it shows today's edition, and finally
  WebFetch `https://www.carscoops.com/`, `https://www.creativeboom.com/` and
  `https://www.yankodesign.com/` and report whether the news sources are reachable
  (if they are not, say so loudly: the environment's network access must be set to Full).
* If a weekday since the last edition was skipped (e.g. an outage), do **not** backfill
  a separate file; just include the strongest stories from those days in today's edition.
* On **Monday**, also produce the weekly summary (Section 7) after the daily edition.

## 1. Editorial brief (what the readers want)

Readers are the **DC Advanced UX team** at Segway-Ninebot. They ship vehicle HMI in the end,
but they are the *advanced* team: they are hired for taste and for what is coming next, so the
edition is weighted toward **graphic design, motion, UI and GUI** — screens, type, identity,
title sequences, game interfaces — and only then toward cabin hardware. Routine industry news
(a launch date, a range, a price) is not a story. When two stories are equally relevant, pick
the one a designer would screenshot and send without being asked.

**The picture everyone already saw (hard).** Before filling quotas, name the visual from the
last few days that people were already talking about: a car that flies, a UI filmed in one
take, a typeface or title sequence that flooded timelines. That story **leads**, even when the
spec sheet is thin, the price is missing, or it looks like a stunt. Find the interface inside
it (yoke, steer-by-wire, how the demo was driven, the motion, the graphic). Skipping it because
it is "not a proper cabin story" is a failed edition. The miss to remember: Tesla's Roadster
demo on 15–16 Oct 2026 — upside down on a ramp, then a cold-gas flip — was the image of the
week and did not make the 16th or the 19th.

**Major trade shows (e.g. EICMA Milan, CES, Auto Shanghai/Beijing, IAA, Eurobike).**
While a show relevant to our readers is running (and ~2 days after), actively research
it first. Do not fill a quota. Include only the show's highlights that are relevant to
our design work: two-wheeler/scooter/e-bike and car clusters, TFT dashboards, HMI and
rider interface, connectivity/app UI, lighting signatures, CMF, and notable new product
ID or concepts that the press widely covers. Skip generic spec/price launches with no
design angle. Prefer sources that cover the show live (rideapart, cycleworld,
motorcycle.com, electrek, designboom, brand newsrooms); this may use part of the normal
fetch budget. Name the show in the title so readers see they are from the show, and
keep `tag` as one of the beats below.

**Trade-show special section (permanent).** During any major motor or mobility
trade show — Auto Guangzhou, Auto Shanghai, Auto Beijing, IAA, EICMA, CES,
Geneva and other motor shows, Eurobike, and the same kind of fair — research it
first, as the paragraph above says. When the day is rich, aim for 4–6 show
stories (fewer only when there are not that many relevant HMI / cockpit /
interior / UX / design launches). On each of those stories set `show` to
`"<Show name> <year>"` (for example `"Auto Guangzhou 2026"`). The edition page
lifts every story with `show` into a highlighted section under the lead, grouped
by that name, and does not repeat them in the regular list. `tag` stays one of
the normal beats. To localize the section header, `show` may instead be
`{"en":"Auto Guangzhou 2026","zh":"2026广州车展","ko":"2026 광저우 모터쇼"}`;
stories that share the same `en` name share one section. Show stories are extra:
they do not replace the 16-story mix and they do not count toward the quota.
Keep the show name in the title as well.

**Temporary: Auto Guangzhou 2026 (through 2026-12-10 Asia/Shanghai, then ignore this block).**
The 24th Guangzhou International Auto Show (广州车展 / Auto Guangzhou) runs **27 Nov–6 Dec
2026** at the Canton Fair Complex (media day 27 Nov; professional days 28–29 Nov; public
30 Nov–6 Dec). If today in Asia/Shanghai is **on or before 10 Dec 2026**, treat it as a
major trade show and **research it FIRST**, before STASH / Motionographer / Yanko / the
usual graphic sources. If today is **after 10 Dec 2026**, ignore this entire block, go
back to the normal source order, and do not keep the extra sources below as defaults.

Search keywords, in addition to the usual HMI terms: `广州车展`, `广州国际汽车展览会`,
`Auto Guangzhou`, `Guangzhou Auto Show`.

Temporary sources — fetch these **in addition to** the existing list; do not drop any
current source: CarNewsChina (promote from "a check, not a default" to a default listing
page in this window), CnEVPost (`cnevpost.com`), 懂车帝 (`dongchedi.com`, original
articles only), 汽车之家 (`autohome.com.cn` original news rooms such as `/news/` — never
`chejiahao` dealer/user posts or forums), 42号车库 (`42how.com`), brand newsrooms,
designboom, carscoops, electrek, cardesignnews, and the official show site
`autoguangzhou.org.cn`.

Aim for several show stories per edition in this window (target 4–6 when the day is rich;
never fewer than 3 on a weekday if relevant HMI / cockpit / interior / UX / design
launches exist). Name `广州车展` or `Auto Guangzhou` in the title so readers can see they
are from the show. Keep `tag` as one of the normal beats. Set `show` (the permanent
rule above) so they land in the special section. Skip generic price/range
launches with no design or interface angle.

During this window only, a Chinese automaker story may lead or be a Feishu pick when it
has a genuinely new control, graphic, or cabin idea from the show — not another bigger
screen, HUD size, or range figure. After 10 Dec 2026 the normal "Chinese automakers are
not the lead" rule applies again.

**Core beats, in priority order**

1. **Car / motorcycle / scooter HMI and cockpit** — clusters, center screens, HUDs,
   physical vs touch controls, steering-wheel switchgear, voice, OS/UI updates, interior
   design, lighting, seats. Tag `Cockpit` (cabin/hardware/interior) or `Interaction`
   (UI, software, controls, OS, gestures, voice).
2. **Micromobility** — e-scooters, e-bikes, motorcycles, helmets and rider gear, their
   displays/apps. Tag `Micromobility`. Segway-Ninebot competitors (Xiaomi, NIU, Yadea,
   Ather, Ola, Gogoro, Bird/Lime) are especially relevant.
3. **Graphics, typography and art direction** — branding/identity, typography, type releases,
   posters, packaging, editorial design, exhibition graphics, artists and illustrators whose
   work a UI designer would steal from. Tag `Visual`. The team loves typography and branding
   deep-dives (e.g. PRINT type reports, Japanese type guides, branding dictionaries) and
   anything genuinely beautiful.
4. **AI in design tools / products** — Figma, Adobe, generative UI, on-device assistants,
   AI-in-car agents, design-tool releases. Tag `AI`.
5. **Product / industrial design & architecture-as-design-thinking** — gadgets, furniture,
   exhibitions, concept objects. Tag `Industrial` (products) or `Design` (vehicles' exterior
   design, design studios, exhibitions, design news in general).
6. **Motion design** — title sequences, brand films and idents, motion identity systems,
   UI/HMI animation reels, kinetic type, 3D/motion studio work, car launch films worth
   studying for their motion language. Tag `Motion`. **At least 2 per edition, aim for 3**
   (they count inside the Visual quota). Every Motion story must carry a `video` link (Vimeo, YouTube,
   or the studio's own player) so readers can press play.
7. **Real-time / game graphics and new technology** — game art direction and UI (HUDs,
   menus, diegetic interfaces), engine and rendering news (Unreal, Unity, Godot, WebGPU,
   Three.js), shaders and technical art, virtual production, real-time VFX, creative coding
   and generative art, XR / spatial interfaces, and new display, projection, haptics or
   sensing technology shown as a working demo. Tag `Realtime`. **Aim for 2 per edition.**
   Judge these as a designer would: what does it look like, and what does it make possible
   for an interface? Add a `video` link whenever there is a reel or demo to watch. Game
   *business* news (sales, studio layoffs, release dates) is not a story; the art, the tech
   and the interface are.

**Always exclude:** paywalled articles; pure business news (earnings, funding, sales
figures, executive moves); pricing-only or regulation/policy-only stories; recalls; press
releases with no design substance; anything older than ~3 days unless it is an evergreen
deep-dive feature; stories already covered in a previous edition (Section 3).

**Balance per edition (16 stories) — set by the team's reactions.** Stories with
`show` are extra and do not count toward this mix. Readers can heart a story
or mark it "not for me" (eye icon). Before researching, run

```
python3 feedback.py --fetch --brief      # (--fetch needs the Worker; if it fails, run without it)
```

and follow what it prints. **Base mix (set 2026-10-19, after the team said the edition
felt like a newsletter):** HMI = Cockpit+Interaction (4, and each one must be a screen, a
control or a GUI — not a launch), Micromobility (1), AI (2, design tools and interfaces),
Visual = Visual+Motion (6, with at least 2 Motion), Realtime (2, game UI, shaders, a frame
worth stealing), Product = Design+Industrial (1). Hearts and skips still move a group by ±1,
always totalling 16. Also follow
the **sources to favour / deprioritise** and the lists of what the team hearted and skipped —
read those lists for the *kind* of story (subject, depth, angle) to find more of / avoid.
±1 per group is fine when the day is thin, but never fewer than 3 HMI stories or 3 Visual
stories. The rules are printed in `feedback.py`'s docstring; do not invent others.

**Ordering:** item 1 is the lead — the picture everyone would tap. Prefer a GUI, a motion
piece, or a cockpit idea with a new control. Fall back to the strongest story of any beat.

**Chinese automakers are not the lead** (BYD, Denza, Yangwang, Geely, Zeekr, Galaxy,
Chery, Jetour, NIO, Xpeng, Li Auto, Xiaomi EV, Aito, Luxeed, Avatr, Deepal, Changan,
Hongqi, GAC, Aion, Leapmotor, and the same kind of flagship). Another wide screen, another
HUD size, another range figure stays off item 1 and off the five Feishu picks. It may
still run lower in the edition when there is a real interface detail. It becomes the lead
or a pick only when the idea is actually new — a control or a graphic that is not the
usual Chinese flagship stack.

Then order by what you would open, and make sure the strongest Cockpit/Interaction, the
strongest AI, and the strongest Visual/Motion/Realtime story all appear within the first
~6 items.

## 2. Sources

Only link to the **original publisher** on these domains (the `url` field). Never link
aggregators, syndications, Google News, MSN, Yahoo, guideautoweb, newsbreak, etc.

| Beat | Sources (fetch their front/category pages) |
| --- | --- |
| Car HMI / cockpit / design | carscoops.com, carnewschina.com, insideevs.com, motor1.com, cardesignnews.com, automotiveinteriorsworld.com, wardsauto.com, autoblog.com, electrek.co, autodesignmagazine.com, brand newsrooms (media.*.com, press.*.com) |
| Motorcycle / micromobility | motorcycle.com, cycleworld.com, rideapart.com, electrek.co (e-bike/scooter), electricscooterguide.com, brand newsrooms |
| Graphic / branding / type | creativeboom.com, printmag.com, itsnicethat.com, designboom.com (design/art), dezeen.com (design), brandnew (underconsideration.com/brandnew — only if not paywalled that day) |
| Product / industrial | yankodesign.com, designboom.com (technology/design), dezeen.com, core77.com |
| AI / tools | figma.com/blog, figma release notes (releasebot.io/updates/figma), adobe.com/blog, theverge.com (design/AI tool stories only), yankodesign.com tech |
| Real-time / game / new tech | 80.lv, gamedeveloper.com, artofthetitle.com (game titles), unrealengine.com/news, unity.com/blog, developer.nvidia.com/blog, godotengine.org/news, webkit.org & chrome developers (WebGPU), threejs.org, shadertoy (notable works), siggraph.org, ArtStation blog, Digital Foundry (tech analysis, not reviews), studio sites (Territory Studio, Ash Thorp, Perception, Sarofsky) |
| Motion / video | motionographer.com, stashmedia.tv, artofthetitle.com, itsnicethat.com (animation), creativeboom.com (motion), vimeo.com (Staff Picks — link the Vimeo page), studio sites (buck.co, ordinaryfolk.co, giantant.ca, manvsmachine.com, tendril.ca, dia.tv), brand films on the brand's own YouTube/newsroom |

**How to read the web from the cloud session:** use the `WebFetch` tool (and `WebSearch`
for discovery). Plain `curl`/`python requests` to news sites is blocked by the sandbox
network policy — do not fight it, use WebFetch. GitHub is reachable normally for git.

Fetch tips learned the hard way:

* `designboom.com` often fails in WebFetch with "Too many redirects". Keep the designboom
  URL as `url`, but read the text from a syndication (search the title; freeyork.org and
  similar mirror it) or from designboom's RSS `https://www.designboom.com/feed/`.
* `carscoops.com`, `motorcycle.com`, `wardsauto.com` are bot-walled for the image fetcher.
  For those, ask WebFetch for the article's `og:image` / main image URL and pin it in
  `img_url` (see schema). For motorcycle.com use the *actual* body `<img src>` including
  its query string (e.g. `...jpg?size=720x845&nocrop=1`); guessed URLs 404.
* Category pages worth a first pass: `carscoops.com/category/news/`, `carnewschina.com`,
  `motorcycle.com/news`, `creativeboom.com/inspiration/` and `/news/`, `printmag.com`,
  `yankodesign.com`, `designboom.com/design/`, `designboom.com/technology/`,
  `itsnicethat.com/news`, `dezeen.com/design/`, `cardesignnews.com`.
* WebSearch is good for "past 24 hours" sweeps: e.g. `site:carscoops.com interior screen`,
  `"cluster" OR "infotainment" 2026`, `rebrand identity typeface new`, `e-scooter display`.

Aim to skim 12+ listing pages and open ~30 candidate articles to end up with 16 good ones.

## 3. Deduplication

Before choosing stories, load the URLs and titles of the last 15 editions:

```
python3 check_edition.py --recent
```

Skip any candidate whose URL is already used, and any story that is the *same news* as a
past item even from another outlet (e.g. the same concept car covered by two sites).
Follow-ups are fine only if there is substantive new information (a production version
after a concept, hands-on after a reveal) — say so in the summary.

## 4. Writing

Each story has an English title and a summary in three languages: **EN → 中文 (简体) →
한국어**. Write like someone forwarding a picture in chat, not like a newsletter. The Feishu card
is a title plus one line; if it reads as "X unveils Y with a Z-inch screen", nobody taps.
First sentence is what you see. Specs come after (screen inches, resolution, materials,
typeface names). No "announced", "unveiled", "the company said" in `t` or `blurb`.
No hype adjectives, no "revolutionary". Do not moralise. Never mention "our team".

* `t` — English title, 25–58 characters, headline style, usually `Subject: hook`
  (e.g. `Nissan Pixo: a Twingo in a boxier suit`, `Form hides two logos inside one typeface`).
* `en` — 2–4 sentences, 280–520 characters. Facts first, then a one-clause design read.
* `blurb` — **one-line EN takeaway, 60–95 characters**, one clause or sentence, no trailing
  period: the single fact a designer should remember (e.g. `No centre screen: a phone clips to a
  rail, an e-paper strip shows climate`). It is what the chat card shows under the title, so
  make it stand on its own.
* `zh` — natural Simplified Chinese, 90–200 characters, same facts (not a word-for-word
  translation; write it as a Chinese editor would). Use full-width punctuation.
* `ko` — natural Korean in 문어체 (‑다/‑했다 endings), 120–260 characters, same facts.
  Use standard Korean spellings of brand names (닛산, 아우디, 샤오미, 리오토 …).
* `src` — publisher display name (`Carscoops`, `CarNewsChina`, `Creative Boom`,
  `designboom`, `Yanko Design`, `PRINT Magazine`, `Motorcycle.com`, `Car Design News`…).
* Keep numbers, model names, typeface names identical across languages.

## 5. Data file schema — `data/YYYY-MM-DD.json`

A JSON array of story objects in publication order, `ensure_ascii=False`, indent 1.
Target 16 regular stories (never fewer than 12). Stories with `show` are additional:

```json
[
 {
  "tag": "Cockpit",
  "t": "Nissan Pixo: a Twingo in a boxier suit",
  "en": "Nissan has confirmed the Pixo, an A-segment electric city car ...",
  "blurb": "Twingo E-Tech underneath, squared-off lights and a 10-inch screen for about €19,500",
  "pick": true,
  "zh": "日产确认Pixo——面向欧洲的A级纯电城市小车 ...",
  "ko": "닛산이 유럽용 A세그먼트 전기 시티카 Pixo를 확인했다. ...",
  "src": "Carscoops",
  "url": "https://www.carscoops.com/2026/09/nissan-pixo-ev/",
  "img_url": "https://www.carscoops.com/wp-content/uploads/2026/09/Nissan-Pixo-1024x578.jpg"
 }
]
```

* `tag` ∈ `Cockpit | Interaction | AI | Design | Visual | Motion | Realtime | Industrial | Micromobility`
  (exact spelling, capitalised).
* `show` (optional) — set on a story from a major motor or mobility trade show.
  A string `"<Show name> <year>"`, or `{"en","zh","ko"}` with `en` required.
  Those stories render in the special section under the lead and are not repeated
  in the regular list. Same `en` name = one section. They are extra on top of the 16.
* `pick` — set `"pick": true` on **exactly five** stories: the ones with the most visual and
  brand appeal, the kind the team screenshots and forwards — beautiful UI or graphic work,
  game art and real-time demos, famous brands and studios (Apple, Porsche, Pentagram, Nike,
  Xiaomi, Unreal …), striking cockpit or identity reveals. Not "important" — *desirable to look at*. These five are the **Feishu chat card**;
  spread them across at least three tags. Everything else has no `pick` key.
  **Concept / auto-show days:** when Peugeot, Stellantis, or another non-routine show
  concept ships a clear new control or display idea (steer-by-wire wheels, disappearing
  centre screens, a cluster that actually changes shape), put **at least one** of those
  Cockpit/Interaction stories in the five picks. A Chinese automaker's bigger screen does
  not qualify. The team is ADUX; the card is for an interface worth stealing, not a spec.
* `video` (optional, **required for `Motion`**, expected for `Realtime` when a reel exists) — direct link to the playable video (a Vimeo or
  YouTube page, or the studio's own player page). The site shows a play badge and a ▶ Watch
  link; the chat card links it too.
* `img_url` (optional) — **this is how a thumbnail is chosen.** If it is set, the fetcher
  downloads that URL and ignores the page. If it is omitted, the GitHub Action takes the
  page's `og:image`, which is often a logo, a bad crop, or the wrong frame. There is no
  upload: the value has to be a direct `https` image URL the action can fetch, usually
  another still from the same story (the UI, the flying car, the poster). Pin one whenever
  the default crop would make someone scroll past. Required for carscoops.com,
  motorcycle.com, wardsauto.com. `img_from` (optional) — a different page to pull the
  image from if the original page has none.
* Do **not** add `img` / `img_src`; the GitHub Action fills those in and commits them.
* Only today's file is new. Never rewrite or reformat older data files.

## 6. Build, validate, push (daily)

From the repository root:

```bash
TODAY=$(TZ=Asia/Shanghai date +%F)
python3 feedback.py --fetch --brief            # (already done in step 1 — quotas and source notes)
python3 check_edition.py data/$TODAY.json     # schema, tags, lengths, domains, dedupe
python3 build.py standalone                   # regenerates index.html, YYYYMMDD.html, my.html, weekly.html, items.json
git add data/$TODAY.json likes.json index.html $(echo $TODAY | tr -d -).html my.html weekly.html items.json
git -c user.name=kinomes-ar -c user.email=kinomeartemis@gmail.com commit -m "ADUX Daily $TODAY"
git push origin HEAD:main
```

* `feedback.py --fetch` rewrites `likes.json`; commit it together with the edition (add
  `likes.json` to the `git add` line) so the site's weekly stats stay current.
* Fix every problem `check_edition.py` reports before continuing (it exits non-zero).
  Its `card:` size line is informational only now that no card is sent.
* Push **directly to `main`** (all history is authored by kinomes-ar, so the push check
  allows it). Do not create a `claude/...` branch or a pull request unless the push to
  main is refused; in that case push the branch, open a PR titled `ADUX Daily <date>`,
  and say so clearly in your final message.
* After the push, wait ~3 minutes and confirm with WebFetch that
  `https://insight.supermatrix.app/<YYYYMMDD>.html` exists (the Action rebuilds the site).
  If that host is unreachable from the sandbox, confirm instead via the GitHub API
  (`https://api.github.com/repos/kinomes-ar/hmi-daily/actions/runs?per_page=3`) that the
  "Fetch images and rebuild" run succeeded. No "Push card to WeCom" run should appear.
* Never run `cp data/*.json` style bulk copies, never force-push, never amend published
  commits.

## 7. Monday: weekly summary (`weekly/<ISO week>.json`)

On Mondays, after the daily edition is pushed, summarise **last week** (Mon–Fri of the
previous ISO week) from the five `data/` files of that week.

1. Week id = ISO week of last Friday, e.g. `2026-W37`; `from`/`to` = that Monday/Friday.
2. Run `python3 feedback.py --fetch --week <week>` — it prints JSON with the week's reaction
   stats per category and source, `top` (most hearted), `skipped` (most "not for me"),
   `next_quotas` and `quota_notes` (what the rule decided for next week), `favour` /
   `deprioritise` sources. Read the five data files for the content itself. Hearts = what the
   team loved, skips = what it does not want more of.
3. Write `weekly/<week>.json`:

```json
{
 "week": "2026-W37", "from": "2026-09-07", "to": "2026-09-11",
 "title": {"en": "...", "zh": "...", "ko": "..."},
 "intro": {"en": "...", "zh": "...", "ko": "..."},
 "cats": [
   {"tag": "Cockpit", "en": "...", "zh": "...", "ko": "...", "items": ["2026-09-08-1", "2026-09-10-1"]},
   {"tag": "Interaction", ...}, {"tag": "AI", ...}, {"tag": "Micromobility", ...},
   {"tag": "Visual", ...}, {"tag": "Design", ...}, {"tag": "Industrial", ...}
 ],
 "top": [{"id": "2026-09-10-4", "n": 2}, {"id": "2026-09-08-5", "n": 1}],
 "feedback": {
   "skipped": [{"id": "2026-09-10-15", "n": 2}],
   "actions": {"en": "...", "zh": "...", "ko": "..."}
 }
}
```

   * `title`: one editorial line naming the week's 2–3 defining stories (each language).
   * `intro`: 80–130 words EN (and equivalents) — the week's arc, the most-hearted item,
     and the cross-beat theme.
   * One `cats` entry per tag that had stories, in the order above; each `en` 60–110 words
     naming companies, products and what specifically was talked about, plus `items`
     (the ids of the stories it refers to, 3–8 each). `zh`/`ko` are equivalents.
   * `top`: hearts ranked, up to 5, only n>0 — copy from `feedback.py --week`.
   * `feedback.skipped`: the `skipped` list from `feedback.py --week` (up to 5, only n>0).
   * `feedback.actions`: 2–4 sentences per language that (a) say what the team hearted and
     skipped this week, in plain words (categories, kinds of story, sources), (b) state the
     concrete consequence for next week — the `next_quotas` numbers and any source that is
     favoured or deprioritised, quoting `quota_notes` — and (c) if reactions were too few to
     move anything, say so and that base quotas apply. Same facts in EN / 中 / 한. This text is
     shown on the weekly page, so it must be honest and specific.
   * Also mention the most-hearted and most-skipped story in `intro`.
   The site computes the per-category / per-source tables itself from `likes.json`; you only
   write the words.
4. Build and push:

```bash
python3 build.py standalone
printf '\n' >> data/<last Friday>.json         # touches a data file so the rebuild Action runs
git add weekly/<week>.json likes.json weekly.html index.html items.json data/<last Friday>.json
git -c user.name=kinomes-ar -c user.email=kinomeartemis@gmail.com commit -m "ADUX Weekly <week>"
git push origin HEAD:main
```

## 8. Final message of the run

End with a short trilingual report (EN / 中 / 한, three lines each at most): edition date,
number of stories, the quotas used (from `feedback.py`), the five featured titles, anything
skipped or degraded (e.g. a source
unreachable, an image pinned manually, a PR opened instead of a direct push). If nothing
could be published, say exactly which step failed and what was tried.
