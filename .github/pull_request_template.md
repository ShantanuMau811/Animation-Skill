## What changed

## Verification

- [ ] `python -m unittest tests.test_sync tests.toolchain_test` passes
- [ ] `node tests/motion_test.js` passes
- [ ] Storyboard/rendered frames inspected (not just exit codes)
- [ ] Narration untouched (supplied audio is never regenerated or re-timed)
- [ ] Caption sync QA still 0 critical/major on affected projects
- [ ] No model weights, `node_modules`, or frame caches committed
- [ ] New failures/fixes logged in `ERROR_LOG.md` / `FIX_HISTORY.md`
