# Sign Language AI: research notes (4 Dec 2026)

Carried over from the Theranostics opt-out chat. Search-based; verify the numbers before relying on them.

## Why this came up
The A-ECG hospital opt-out page has 11 spoken-language videos. The 12th (NZSL) is blocked: Patrick's contact at Kara Technologies hasn't replied. AI-generated NZSL is not verified, and Deaf Aotearoa says health content needs human verification.

## Is it a real problem?
- About 70 million deaf people (WFD), over 80% in low/middle-income countries.
- Interpreter shortages (country-level studies, no global count): India ~250 certified for ~18M Deaf; Malaysia ~60 for 44,000; Germany ~800 for 80,000.
- European Accessibility Act applies since June 2025. Vendor sources say sign language is required only in some cases (unverified against the directive).

## How many sign languages
- ~160 living sign languages with ISO codes (Ethnologue via an infographic), probably undercounted.
- Each is a separate language. Data for ASL does not help NZSL or ISL.

## Data (hours of video, sources sometimes conflict)
| Language | Dataset | Size |
|---|---|---|
| BSL | BOBSL | ~1,450 h (39 signers, TV) |
| ASL | YouTube-ASL | ~984 h |
| ASL | How2Sign | ~80 h (studio) |
| DGS | PHOENIX-14T | 11-26 h (weather) |
| ISL | iSign | 252 h (118k pairs) |
| ISL | INCLUDE | 3-16 h (isolated signs) |
| ISL | ISL-CSLTR | no hours (700 videos, 7 signers) |
| NZSL | none public | Kara's data is proprietary |

Licences not checked. One vendor blog claims the big ASL sets are research-only.

## How existing systems work
- Indian real-time demos: speech-to-text -> English to sign grammar (gloss) -> lookup in a library of pre-made signs -> 3D avatar, fingerspelling as fallback. Mostly vendor/student prototypes; latency claims unverified.
- Kara: mocap of native Deaf signers (12 IR cameras, marker suit), reviewed by Deaf experts, AI assembles signs into sentences.
- Research models (SignLLM, Text2Sign Diffusion, MV-Sign, SemRAG) output pose skeletons, not realistic signers.

## Market and community
- Rylo raised USD 85M (June 2026). Others: Kara, Hand Talk, SignAll, Signapse, Sign-Speak (Deaf-owned), CODASign, Elephantalk, Talksign; Sorenson testing AI sign translation. Market-size estimates conflict ($0.4B-$1.8B), don't quote them.
- WFD/WASLI 2018 statement cautions against avatars replacing human signers for important content. Deaf ownership and review are central to trust.

## Draft product idea
Script-to-video first (reviewable by Deaf signers), live later. Multiple avatars are cheap if motion is stored as skeleton + face data and retargeted.

```
Script -> translate to sign grammar -> sign planner -> verified sign library
   found: motion clip | missing: flag for human (optional generative fallback)
   -> Deaf review queue -> blending (transitions, face, timing)
   -> avatar renderer (male/female/etc.) -> video export + embed player
Live (phase 2): speech -> ASR -> same pipeline streaming -> WebGL avatar
```

Phases: 1) pilot in one language (ISL likely) with fixed hospital-form vocabulary and Deaf partners; 2) multi-avatar script-to-video service with review tool; 3) more languages one at a time; 4) live.

## Risks
Deaf ownership/trust, cost (mocap, signers, linguists, 3D artists), funded competitors, dataset licences, no NZSL data.

## Open questions for next chat
1. Which language first (ISL vs NZSL vs other)?
2. Who are the Deaf partners?
3. Build vs partner with an existing vendor?
4. Funding and team.
5. Dataset licences for commercial use.
