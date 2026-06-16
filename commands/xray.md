---
description: Invoke the app-xray skill to run a full application audit — bugs, broken functionality, missing business rules, and security — across an entire app.
---

Invoke the `app-xray` skill via the Skill tool and run the user's target through the full x-ray pipeline defined there (scope → map → business-rule gaps → verified bug sweep → deep lenses → runtime QA → routed report). Treat this as explicit permission to dispatch subagents for the lenses. The x-ray is read-only: findings are routed to /bug, /discovery, or backlog — never fixed in place.

Target and context:
$ARGUMENTS
