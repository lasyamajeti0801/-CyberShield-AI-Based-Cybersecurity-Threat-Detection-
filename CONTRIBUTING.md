# Contributing to CyberShield

Thank you for contributing to CyberShield!

## Development Workflow

1. Create or reference an open GitHub issue describing the feature or fix.
2. Branch from `main` using a descriptive name (`feat/...`, `fix/...`, `docs/...`, `test/...`).
3. Follow Conventional Commits (`feat:`, `fix:`, `test:`, `security:`, `docs:`, `ci:`, `chore:`).
4. Ensure backend tests (`pytest`), frontend lint/typecheck/build, and ML validations pass.
5. Open a pull request using the repository PR template and link the related issue.

## Code Standards

- **Backend**: PEP 8, explicit DRF serializers, RBAC permission classes, and pytest coverage.
- **Frontend**: TypeScript strict mode, ESLint, Prettier, accessible UI controls.
- **ML**: Deterministic seeds, strict train/test split before scaling/resampling, no fabricated metrics.
