# Licensing and attribution

Copyright (c) 2026 Simon Browne (skid88), for his original work.
Original repository: https://github.com/skid88/Classcharts

## Scope from this change

Simon's original project code is distributed under GNU General Public License
version 3 only (SPDX: GPL-3.0-only). The complete licence is in LICENSE.
Future original additions use GPL-3.0-only unless explicitly marked otherwise.
Other contributors retain ownership of their work.

The combined integration is distributed under GPL-3.0-only with MIT notices
retained for existing template-derived and third-party portions. Those portions
retain their MIT permissions. This is not an MIT-or-GPL choice for the whole project.
Dependencies, third-party brands, logos and trademarks retain their own terms;
this change claims no rights in them.

## Template attribution

The initial upload c138a1915cce92b09a24028b242ec0c7b9c9c711 included:
Copyright (c) 2019 - 2025  Joakim Sørensen @ludeeus

The full original MIT licence and notice are preserved verbatim in LICENSES/MIT.txt.
The project used https://github.com/ludeeus/integration_blueprint for its structure.
Comparison with template commit cd399dac2a7e88d899dd62b3f5d8bbf91f1adadd confirms
scripts/develop and scripts/lint match; scripts/setup retains the same pattern.
All three scripts remain MIT licensed.

The setup, configuration flow and coordinator modules share Home Assistant
template patterns. Their headers conservatively retain Joakim's attribution and
MIT for any template-derived portions alongside GPL-3.0-only for Simon's work.
This does not claim that every shared API idiom is copyrightable. No upstream
template revision is recorded in the initial upload, so an exact historical
line-by-line template boundary cannot be established.

## Other contributions retained under MIT

Aman Sandhu (aman-sandhu) contributed under the existing MIT licence:

- 59b52ec: behaviour balance correction in sensor.py.
- ba20e17: reauthentication signalling in coordinator.py.
- 8563b44: reauthentication flow in config_flow.py.
- 24a1e41: reauthentication strings in strings.json.
- f172453: corresponding English translations in translations/en.json.

These contributions retain MIT permissions; no assignment or separate relicensing
permission is assumed. LICENSES/MIT-Aman-Sandhu.txt supplies the full MIT text
and contributor notice. Existing strings.json and translations/en.json remain
MIT licensed in their entirety in this change.

Mixed Python files use SPDX-License-Identifier: GPL-3.0-only AND MIT:
each licence applies to its respective portions, not as alternative licences for
the whole file. Other Python files use GPL-3.0-only for Simon's original code,
based on his confirmation of authorship.

## Earlier releases and provenance limits

Versions and commits already distributed under MIT keep their MIT grants.
This change does not rewrite history, tags or releases or withdraw permissions.
GPL applies to this distribution of Simon's work and future original changes;
it does not prevent reuse of earlier MIT versions under MIT.

Reachable history at 37bfe242c26213e0c2740e4ba0a7065e6231631c records
Simon Browne/skid88 and Aman as authors. Commit metadata is evidence, not proof
of ownership; the initial bulk upload does not independently establish every
source's provenance. Preserve additional third-party notices if sources are found.

Future contributions should use GPL-3.0-only for original additions, retain
existing MIT notices, and identify any third-party material and its licence.
