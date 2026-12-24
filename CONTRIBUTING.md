# Contributing

1. Open an issue to describe a defect or focused improvement.
2. Keep changes within the ORBIT orbital conjunction exploration scope.
3. Never introduce credentials, proprietary telemetry or personal data.
4. Preserve strict validation and the synthetic-data disclosure.
5. Add or update tests for behavior changes.
6. Run:

   ```bash
   ruff check .
   python -m pytest
   python -m compileall -q src main.py
   ```

7. Document API, configuration, methodology or security changes.
8. Use Conventional Commit messages, for example `fix: validate event identifier`.

Operational scoring changes require domain review and documented validation; passing software tests is not evidence of orbital-safety validity.
