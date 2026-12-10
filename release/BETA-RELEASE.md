# Beta release and emergency recovery
Do not release by pushing raw dev files, replacing the legacy beta with a test account, or reverting to the pre-Season 2 commit after people have saved Season 2 forms. The legacy validator rejects those forms. The recovery build is read-only by design: it can show and export this device's original save but does not read login state, contact Discord, or write any storage. A cloud-only save becomes available again in normal beta.

## Prepare and verify
1. Start from the approved Dev tree. Get the exact, currently deployed beta checkout (for this release: `5fa1936c23ffc7703aadfa779c82c22d77b54b6d`).
2. From repo root, run `python scripts/prepare-season2-beta.py /path/to/beta /path/to/new-candidate` and `python release/prepare-beta-recovery.py /path/to/new-recovery`. Use separate fresh directories. The normal package preserves the beta Discord contract and local save keys. The recovery package contains only `index.html` and `sw.js`.
3. Run `ANIIMO_TEST_ENGINE=chromium python release/test-beta-rollback.py /path/to/beta /path/to/new-candidate /path/to/new-recovery` and repeat with `webkit`. These tests share one browser origin across upgrade, emergency rollback, offline recovery and re-upgrade. Keep the candidate and recovery checksums together.
4. When release is authorized, deploy only the verified candidate files to the existing beta Pages branch. Do not change OAuth credentials, redirect URLs, environment, domain or storage keys. Verify exact response bytes, first collection load, Atlas and previous local save behavior before announcing.

## If beta must roll back
1. Deploy the two verified recovery files over the same beta Pages root, without touching the origin or users' storage. It is safe to leave other static assets in place. If only one file is initially visible due to propagation, the new worker refuses to activate until its matching recovery page is served.
2. Verify the recovery banner, download of a local copy, and recovery worker under the beta scope. Users can browse the saved collection and equipment locally; editing and Discord sync are deliberately unavailable until normal beta returns.
3. Redeploy a tested normal beta build with all its assets and service worker. A simple legacy commit revert is not safe. Verify the recovery worker hands control back and the same local save reopens without an import.
