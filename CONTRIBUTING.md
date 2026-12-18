# Contributing to hiremind-ai-service

Part of **HireMind AI**. See the product docs repo `hiremind-ai-docs` for the system architecture and API contracts.

## Branching
| Branch | Purpose | Direct commits |
|---|---|---|
| `dev` | Integration (default) | ❌ PR only |
| `staging` | Pre-production | ❌ PR from `dev` only |
| `prod` | Production | ❌ PR from `staging` / `hotfix/*` only, owner approval |

Work branches: `feature/<TASK-ID>-<desc>`, `bugfix/...`, `refactor/...`, `hotfix/...`. Task IDs use the `HM-NNN` format.

Flow: `feature/* → dev → staging → prod`. Hotfixes go `hotfix/* → prod`, then get back-merged into `staging` and `dev`.

## Workflow
1. `git switch dev && git pull --ff-only`
2. `git switch -c feature/HM-001-short-description`
3. Make the change and add or update tests.
4. Run all local checks (see README → *Quality checks*).
5. Commit with [Conventional Commits](https://www.conventionalcommits.org/): `feat(scope): add x`. Add `Refs: HM-001` in the body.
6. Push and open a PR to `dev` using the PR template. CI (`ci` check) must pass.

## Rules
- Never force-push, and never rewrite published history.
- Never commit secrets. Use `.env` locally (git-ignored) and keep `.env.example` updated.
- Changes to API contracts must be made in `hiremind-ai-docs` first and must never break existing clients silently.
