# VacuPed handoff

Read README.md, docs/design.md, docs/requirements.yaml and docs/decisions.md before changing designs. Check git status and preserve the user's work. Use the source tree here as the shared engineering baseline. No private checkout is required.

- The chief system architect approves reference requirements, hardware choices, interfaces and release. Distinguish a request, a proposal and an approved decision. Preserve stable IDs, append supersessions with date and rationale, and keep open questions current.
- Start with the open work table. Scope each change to an issue and explain mass, cost, power, fit and verification impacts. Keep SI at simulation boundaries and explicit mm in CAD.
- Follow docs/verification.md. Report commands, versions, results, failures and untested assumptions. Do not claim physical qualification from a simulation or CAD screenshot.
- Keep original snapshots immutable. Add new revisions separately. Do not import external repository history, supplier bundles, correspondence, access credentials or private paths. Follow THIRD_PARTY.md. Review staged changes and run tools/review.py before committing.
- Keep fabrication and power-up on hold. Never publish, procure, contact suppliers or change repository visibility without explicit owner authorization.
