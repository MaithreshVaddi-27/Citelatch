# CiteLatch Submission Packages

Separate, venue-tailored drafts originally prepared from commit **`490021a`** (`feature/citelatch-rebrand`, `config_version: 1.36`).

> **Stale Snapshot Notice (2026-12-25):** Commit `490021a` / `config 1.36` is **5 commits and 3 config versions behind `HEAD` (`68d3413`, `config_version: "1.39"`)**: `1.37` reverted `llama_cpp` to compact XML, `1.38` lowered `max_recovery_attempts` `2 → 1`, and `1.39` added the explicit `[Segment 1]` rule to MLX's plain prompt. P0-1 relabeled `main.tex:235` and `ieee_access_draft.tex:114` to `config 1.33`; text sources below are updated where noted, **venue PDFs have not yet been rebuilt** and await a tagged freeze commit + `Q1` venue decision. See [P0-2 freeze review](../../audit-2026-12-25/06-p0-2-version-freeze-review.md).

All quantitative results match retained artifacts verbatim. Nothing has been fabricated: items needing owner confirmation are marked `[AUTHOR TO CONFIRM]` or `[PENDING]`.

| Venue | Source | Rendered PDF | Format / Template | Best For | Extra Work Before Upload |
|---|---|---|---|---|---|
| **SoftwareX** *(Elsevier)* | [softwarex_draft.tex](softwarex/softwarex_draft.tex) | [CiteLatch_SoftwareX_Draft.pdf](softwarex/CiteLatch_SoftwareX_Draft.pdf) | LaTeX structured SoftwareX draft + metadata table | Fastest honest journal fit (artifact-first) | Confirm `[AUTHOR TO CONFIRM]` fields, tag `v1.0.0`, compile with Elsevier `cas-sc`/`elsarticle` class |
| **JOSS** *(Open Journals)* | [paper.md](joss/paper.md) · [paper.bib](joss/paper.bib) | [CiteLatch_JOSS_Draft.pdf](joss/CiteLatch_JOSS_Draft.pdf) | Official JOSS `paper.md` + `paper.bib` | **$0 APC**, public GitHub software review | Add real ORCIDs, tag `v1.0.0`, ensure Zenodo archive DOI (if requested at acceptance) |
| **PeerJ Computer Science** | [peerj_cs_guide_and_declarations.md](peerj-cs/peerj_cs_guide_and_declarations.md) | [CiteLatch_PeerJ_CS_Guide.pdf](peerj-cs/CiteLatch_PeerJ_CS_Guide.pdf) | Full manuscript checklist + declarations | Empirical paper welcoming null/negative findings (`p=1.0`) | Collect `Q7` paired blinded human eval + counterbalanced `v1.39` `n=30+` run |
| **IEEE Access** | [ieee_access_draft.tex](ieee-access/ieee_access_draft.tex) | [CiteLatch_IEEE_Access_Draft.pdf](ieee-access/CiteLatch_IEEE_Access_Draft.pdf) | `IEEEtran` journal LaTeX draft | Broad systems/AI journal (check APC/indexing) | Collect `Q7` + scaled `v1.39` eval, insert official `ieeeaccess.cls` and author photos/bios |

## Authors & Affiliations (from `main.tex`)

- **Vaddi Maithresh** — `maithreshvaddi16@gmail.com`
- **Pandem Varun Sai** — `varunsaip2005@gmail.com`
- **Sutrave Aakash** — `aakash123ash@gmail.com`
- **Sriramula Srishanth** — `Srishanthsriramula4@gmail.com`
- **Challa Sundeep Babu** *(corresponding author, Assistant Professor)* — `sundeepchallakmit@gmail.com`

Affiliation: *Department of Computer Science and Engineering, Keshav Memorial Institute of Technology, Hyderabad, India*.

## Pre-Submission Checklist (All Venues)

1. Verify current scope, indexing, APC/waiver policy, and official LaTeX/Markdown template on the publisher's site.
2. Freeze a clean release commit/tag on GitHub (after P0-2 `v1.39` completion + P0-4/CI green) and replace historical commit `490021a` where noted.
3. Confirm ORCIDs, funding, competing interests, CRediT roles, ethics/IRB note, and AI-assistance disclosure.
4. Rebuild venue PDFs only after `Q1` venue ratification and final freeze tag. `CiteLatch_Research_Paper.pdf` is currently 8 pages (post-P0-1).
