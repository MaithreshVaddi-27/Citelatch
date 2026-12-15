# P08 — Frontend & developer experience · Model: GPT-Sol (Astra owns Q5)

CRAFT: Context=frontend residuals (aria, error surfacing, hook dedup) · Role=frontend engineer · Action=small fixes · Format=jsx+tests · Target=a11y-honest workbench.

TOON:
objective: DONE already (2026-12-13, do not redo): httpOnly-cookie session implemented; authStore deep-link race fixed; E2E specs updated+green. Remaining ONLY if still present at Codex HEAD: Register/Login aria associations, playground/KB error-state surfacing, copy-hook dedup. Verify each by inspection first; skip closed items.
allowed: [apps/web/src/**, apps/web/e2e/]
prohibited: [visual redesign, auth migration without Q5+Astra design approval, new deps]
deps: [P02, Q5 if auth touched]
acceptance: [vitest+lint (jsx-a11y)+build green, no behaviour change beyond stated fixes]
verification: [`cd apps/web && npm test -- --run && npm run lint && npm run build && npm run check:tokens`]
deliverables: [minimal diff+tests, execution-log entry]
stop: [auth/session change needed — stop for design doc]
