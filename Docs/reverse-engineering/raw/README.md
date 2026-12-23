# Raw evidence

Original photos, logic-analyser captures and measurement logs. **Append-only**: a file is never edited or overwritten; a correction is a new file that names the old one. A hook enforces this for Claude's edit tools.

Name: `YYYY-MM-DD_<topic>_<nn>.<ext>`, e.g. `2027-01-05_pcb-top_01.jpg`, `2027-01-06_supply-rails_01.md`.

Before adding a file, check that it shows no serial number, MAC address, Wi-Fi name or password, and remove photo location data. Otherwise it belongs in `../private/`.
