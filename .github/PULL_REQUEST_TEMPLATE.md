## Summary

Describe the motivation and key changes in this pull request.

## Verification Checklist

- [ ] `npm run check:syntax` passes with zero errors
- [ ] `npm test` passes all unit tests on Node >= 22
- [ ] UI bundle regenerated (`npm run generate:ui`) if `scripts/generate_ui_bundle.py` was modified
- [ ] No hardcoded API keys, account IDs, D1 UUIDs, or personal deployment URLs introduced
