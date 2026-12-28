# Security policy

## Supported versions

The latest commit on `main` is the supported version. There are no maintained release branches.

## Reporting a vulnerability

Email team@orcatech.online with the details. Do not open a public issue for a vulnerability.

Please include what you did, what happened, and what you expected. A proof of concept helps; a weaponised exploit does not, and please do not run one against anyone else's systems.

- We aim to reply within 5 working days.
- We will tell you whether we accept the report and roughly when a fix will land.
- We will credit you in the fix commit and the changelog unless you ask us not to.

## Scope

In scope: bugs in this repository that lead to code execution, data disclosure, or a false security claim by the tool.

Out of scope: findings in a third-party service the tool talks to, missing hardening on someone else's deployment, and anything that requires a compromised machine to start with.

## What this project will never ask for

We never ask for your API keys, tokens, or personal data in an issue. If someone claiming to be a maintainer does, it is not us.
