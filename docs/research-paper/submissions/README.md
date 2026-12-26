# CiteLatch Submission Packages

Separate, venue-tailored drafts synced to **`config_version: "1.39"`** (`app 0.1.0`, clean 3-provider `v1.39` baseline in `experiments/results/baseline-freeze-20261225/`, commits `f4baf46`–`f6e3aca`). See **[VENUE_STRATEGY.md](VENUE_STRATEGY.md)** for the full multi-journal strategy, single-submission ethics rules (Paper A = Software vs Paper B = Empirical), APCs, and blockers.

> **PDF Rebuild Note:** Text sources below reflect `config 1.39` and the clean `v1.39` runs (`af97067`, permanent commit link `e7f902d`; no GitHub release/tag published). Rendered venue PDFs remain from earlier snapshots and should be rebuilt only using the chosen venue's official template after `Q1` ratification.

All quantitative results match retained artifacts verbatim. Nothing has been fabricated: items needing owner confirmation are marked `[AUTHOR TO CONFIRM]` or `[PENDING]`.

| Track | Venue | Status (`Q1` 2026-12-26) | Source | Rendered PDF | Cost / Model | Extra Work Before Upload |
|---|---|---|---|---|---|---|
| **B (Empirical)** | **TMLR** *(OpenReview)* | **ACTIVE PRIMARY** | [tmlr/tmlr_outline.md](tmlr/tmlr_outline.md) | *(outline only)* | **$0 APC** | Counterbalanced rerun, independent verifier, `Q7` human eval (κ), `tmlr.sty`, anonymized ZIP |
| **A (Software)** | **JORS** *(Ubiquity Press)* | **ACTIVE CANDIDATE** | [jors/jors_draft.md](jors/jors_draft.md) | *(pending official template)* | ~£350–400 / ~$490 *(verify)* | Zenodo DOI, declarations, Ubiquity template, confirm Scopus Sources |
| **A (Software)** | **JOSS** *(Open Journals)* | PARKED *(NOT Scopus)* | [joss/paper.md](joss/paper.md) · [paper.bib](joss/paper.bib) | [CiteLatch_JOSS_Draft.pdf](joss/CiteLatch_JOSS_Draft.pdf) *(stale)* | **$0 APC** | Eligible **~2027-02-27** (6-mo rule), ORCIDs, AI disclosure, Zenodo DOI, impact evidence |
| **A (Software)** | **SoftwareX** *(Elsevier)* | PARKED | [softwarex/softwarex_draft.tex](softwarex/softwarex_draft.tex) | [CiteLatch_SoftwareX_Draft.pdf](softwarex/CiteLatch_SoftwareX_Draft.pdf) *(stale)* | ~$1,920 *(verify; waivers)* | Official `elsarticle`/`cas-sc` class, Zenodo DOI, CRediT/funding/AI statements |
| **B (Empirical)** | **PeerJ Computer Science** | PARKED | [peerj-cs/peerj_cs_guide_and_declarations.md](peerj-cs/peerj_cs_guide_and_declarations.md) | [CiteLatch_PeerJ_CS_Guide.pdf](peerj-cs/CiteLatch_PeerJ_CS_Guide.pdf) *(stale)* | ~$2,370 *(verify; AIM/waivers)* | `Q7` human eval, counterbalanced `v1.39` rerun, declarations |
| **B (Empirical)** | **IEEE Access** | PARKED | [ieee-access/ieee_access_draft.tex](ieee-access/ieee_access_draft.tex) | [CiteLatch_IEEE_Access_Draft.pdf](ieee-access/CiteLatch_IEEE_Access_Draft.pdf) *(stale)* | **$2,160 + tax** | `Q7` + scaled eval, `ieeeaccess.cls`, author photos/bios, funding |

## Authors & Affiliations (from `main.tex`)

- **Vaddi Maithresh** — `maithreshvaddi16@gmail.com`
- **Pandem Varun Sai** — `varunsaip2005@gmail.com`
- **Sutrave Aakash** — `aakash123ash@gmail.com`
- **Sriramula Srishanth** — `Srishanthsriramula4@gmail.com`
- **Challa Sundeep Babu** *(corresponding author, Assistant Professor)* — `sundeepchallakmit@gmail.com`
- **P. Kirankumar** *(corresponding author, Assistant Professor)* — `kirankumar99511@gmail.com`

Affiliation: *Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad, India*.

## Pre-Submission Checklist (All Venues)

1. Verify current scope, indexing, APC/waiver policy, and official LaTeX/Markdown template on the publisher's site.
2. Pin permanent commit SHAs (e.g., `e7f902d`) instead of historical `490021a` or deleted tags.
3. Confirm ORCIDs, funding, competing interests, CRediT roles, ethics/IRB note, and AI-assistance disclosure.
4. Rebuild venue PDFs only after `Q1` venue ratification and final freeze tag. `CiteLatch_Research_Paper.pdf` is currently 8 pages (post-P0-1).
