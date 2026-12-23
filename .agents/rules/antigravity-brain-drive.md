---
description: Mirror high-level engineering reasoning, research notes, decisions, renders, and final results to the user's Google Drive folder "Antigravity Brain" after every major milestone or deliverable.
---

# Antigravity Brain — Google Drive Sync Rule

Whenever completing a meaningful research task, hardware study, blueprint review, simulation run, 3D render, or final result for **Silver 02 / Silverpod 3**:

1. **Destination Folder (Google Drive):** Always upload/update artifacts in **`Antigravity Brain`** (root ID `1xhwWNRBVkx4ybtCrIc4j_nJRvymjaMLh`, shortcut inside `Silver-02-Master`):
   - `01_Blueprints_and_Specs/` (`1EDyrG4O58GGMqgTONvHvE9GMnXyIeo-T`)
   - `02_Research_Study_1088_Papers/` (`1F-BIfrGrZ9CKEtxJYzKo2pxq9eIXh-I0`)
   - `03_Tesla_and_Waymo_Study/` (`1q7SqUQehuaX_JdoYGubHihpezV41fize`)
   - `04_Reasoning_and_Decisions/` (`1Z3mImc9wizd8fOr2f5K5frKPGNDrHogO`)
   - `05_Images_and_Renders/` (`1jM5ll1In-LeyVVdQf9jOli0Eq8FO1zqo`)
   - `06_Final_Results_and_Logs/` (`1LX0GXT2tY_pLsVLb5jRL-97n-Bk2mpJo`)
2. **What to Record:** Save structured **high-level engineering reasoning summaries, trade-offs, assumptions, discrepancies, decision rationale, key renders/images, and verified results** so the user can review them anytime from Drive without opening the app.
3. **Never Upload:** Never store API tokens/secrets (e.g., `~/.kaggle/access_token`, `KGAT_`), raw private credentials, or excluded legacy **Silverpod 1 / V1** files.
4. **Local Mirror:** Keep clean Markdown copies under `/home/antigravity/antigravity-brain/` before uploading via `gdrive mutate upload` (or `gdrive mutate update` when replacing an existing file).
