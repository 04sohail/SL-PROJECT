# Sign Language AI: Plan, HLD, probability of success (4 Dec 2026)

All probabilities are my judgment from the research in RESEARCH-NOTES.md, not measured data.
LLD is in LLD.md.

## HLD

```
 Customers (hospitals, gov, companies)            Deaf reviewers / linguists / signers
            |                                                  |
     Web app + API  ----------------------------------  Review tool + Library ingest tool
            |                                                  |
   +--------+----------------- Core pipeline -----------------+-----------+
   |  Script -> Translate (sign grammar) -> Plan (library lookup)         |
   |        -> Review queue (Deaf approval) -> Blend -> Avatar render      |
   |        -> Video export / embeddable player / API                      |
   +--------------------------+-------------------------------------------+
                              |
       Sign library (motion data, versioned, approved) + avatars + audit log
                              |
                 Storage (S3), DB (Postgres), queue (Redis)
```

Principles: Deaf review gates every output; motion stored separately from the avatar;
one language at a time; library growth comes from review corrections.

## Plan

| Phase | What | Needs | Rough time (guess) |
|---|---|---|---|
| 0 Validate | Talk to Deaf orgs, 3-5 prospective customers, check dataset licences, pick language | Aadhar + intro to Deaf partner | 4-6 weeks |
| 1 Pilot | 200-sign vocabulary (hospital forms), translate + plan + review tool, one avatar | Deaf signers/linguists, 1-2 devs, a 3D artist | 3-5 months |
| 2 Service | Multi-avatar, export, API, embeddable player, first paying customers | + sales/ops | 3-4 months |
| 3 Scale | More languages one by one, larger vocabulary | funding, more Deaf staff | ongoing |
| 4 Live | Streaming speech to avatar, with disclaimers | proven phase 2 | later, optional |

Decision gates: go to Phase 1 only if a Deaf partner agrees and one customer shows interest;
go to Phase 2 only if reviewers accept most pilot output and a customer will pay.

## Probability of success (subjective)

| Outcome | Estimate | Why |
|---|---|---|
| Working pilot (one language, small vocabulary, reviewed videos) | ~60-70% | Method is proven (Kara, others); scope is small; main risk is avatar hand/face quality and finding Deaf partners |
| Customers pay for it (a few paying orgs) | ~30-40% | Real need, but buyers move slowly, may prefer human interpreters or established vendors |
| Sustainable business (covers its costs) | ~10-20% | Library cost per language, funded competitors (Rylo $85M), small market per language |
| Becoming a leader in a language or region | <5% | Needs funding and Deaf-led credibility we don't have yet |
| Pure AI product (no human review) trusted by hospitals | <5% | Deaf community and regulators want human verification |

Biggest factors that move these numbers:
- Up: a committed Deaf partner (e.g. ISL or NZSL org), a hospital as anchor customer, funding, a niche (healthcare forms, consent).
- Down: no Deaf partner, trying to cover many languages, claiming "AI interpreter", dataset licence problems, avatar looks uncanny.

## Recommendation

Do Phase 0 first; it costs almost nothing and kills or confirms the idea.
Treat it as a Deaf-partnered, human-verified service, not an AI model company.
A cheaper option: partner with or resell an existing vendor and keep our value in packaging/delivery.
