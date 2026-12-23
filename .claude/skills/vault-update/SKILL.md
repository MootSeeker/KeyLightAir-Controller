---
name: vault-update
description: Keep the DeskLamp vault and fact register current - decisions, phase, open items, changelog. Use at the end of any task that produced facts, decisions, designs or new questions.
---

# Vault update

German, Swiss spelling (no ß), `[[wikilinks]]`. The vault explains **why** and **where we stand**; facts about the lamp belong into `Docs/reverse-engineering/facts.md`.

1. New or changed fact → `facts.md` first, with level and source. Never raise a level without evidence. Refuted facts stay, marked `REFUTED`, with the ID of the replacement.
2. Decision **by the user** → row in `Entscheidungen.md` with date and reason. A recommendation by Claude is not a decision.
3. `Offene Punkte.md`: tick what is done with date and result, add new questions, assumptions and risks with the next free O-number.
4. Phase finished only when the criterion in `Projektüberblick.md` is met; then update the phase there **and** in `CLAUDE.md` **and** in `README.md`.
5. One line in `Changelog Vault.md`.
6. New note → link it in `00 Index.md`.
7. No secrets, serial numbers, MAC addresses or personal data.
