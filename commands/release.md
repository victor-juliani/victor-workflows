---
description: Invoke the release-workflow skill to cut a versioned release — git/remote hygiene, readiness pass, semver bump, changelog, tag, publish, optional deploy.
---

Invoke the `release-workflow` skill via the Skill tool and run the release pipeline defined there: convention detection, blocking git/remote hygiene check, readiness pass, version bump + changelog, tag/publish with user confirmation, conditional deploy with post-deploy smoke. Treat this as explicit permission to dispatch subagents for the defined checks.

Release request:
$ARGUMENTS
