# CiteLatch Submission Packages

Separate, venue-tailored drafts prepared from the verified project state at commit **`42e97e8`** (`feature/citelatch-rebrand`, `config_version: 1.36`). All quantitative results match retained artifacts verbatim. Nothing has been fabricated: items needing owner confirmation are marked `[AUTHOR TO CONFIRM]` or `[PENDING]`.

| Venue | Directory | Format / Template | Best For | Extra Work Before Upload |
|---|---|---|---|---|
| **SoftwareX** *(Elsevier)* | [softwarex/](softwarex/softwarex_draft.tex) | LaTeX structured SoftwareX draft + metadata table | Fastest honest journal fit (artifact-first) | Confirm `[AUTHOR TO CONFIRM]` fields, tag `v1.0.0`, compile with Elsevier `cas-sc`/`elsarticle` class |
| **JOSS** *(Open Journals)* | [joss/](joss/paper.md) | Official JOSS `paper.md` + `paper.bib` | **$0 APC**, public GitHub software review | Add real ORCIDs, tag `v1.0.0`, ensure Zenodo archive DOI (if requested at acceptance) |
| **PeerJ Computer Science** | [peerj-cs/](peerj-cs/peerj_cs_guide_and_declarations.md) | Full manuscript checklist + declarations | Empirical paper welcoming null/negative findings (`p=1.0`) | Collect `Q7` paired blinded human eval + counterbalanced `v1.36` `n=30+` run |
| **IEEE Access** | [ieee-access/](ieee-access/ieee_access_draft.tex) | `IEEEtran` journal LaTeX draft | Broad systems/AI journal (check APC/indexing) | Collect `Q7` + scaled `v1.36` eval, insert official `ieeeaccess.cls` and author photos/bios |

## Authors & Affiliations (from `main.tex`)

- **Vaddi Maithresh** — `maithreshvaddi16@gmail.com`
- **Pandem Varun Sai** — `varunsaip2005@gmail.com`
- **Sutrave Aakash** — `aakash123ash@gmail.com`
- **Sriramula Srishanth** — `Srishanthsriramula4@gmail.com`
- **Challa Sundeep Babu** *(corresponding author, Assistant Professor)* — `sundeepchallakmit@gmail.com`

Affiliation: *Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad, India*.

## Pre-Submission Checklist (All Venues)

1. Verify current scope, indexing, APC/waiver policy, and official LaTeX/Markdown template on the publisher's site.
2. Freeze a clean release commit/tag (e.g., `v1.0.0`) on GitHub and replace commit `42e97e8` where noted.
3. Confirm ORCIDs, funding, competing interests, CRediT roles, ethics/IRB note, and AI-assistance disclosure.
4. Keep the historical manuscript [CiteLatch_Research_Paper.pdf](../CiteLatch_Research_Paper.pdf) and [main.tex](../main.tex) untouched until a target venue is formally ratified (`Q1`).
