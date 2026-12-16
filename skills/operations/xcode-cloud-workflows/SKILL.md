---
name: xcode-cloud-workflows
description: Create, configure, trigger, and diagnose Xcode Cloud workflows connected to GitHub, including App Store archives and TestFlight distribution.
---

# Xcode Cloud Workflows

Create and verify Xcode Cloud workflows for the current Apple platform project. Treat App Store Connect as the source of truth for workflow configuration, build processing, and TestFlight distribution.

## Discover the project and Cloud product

1. Identify the `.xcodeproj` or `.xcworkspace`, shared schemes, platforms, targets, bundle identifiers, build configurations, development team, and version settings. Use Xcode project inspection and `xcodebuild -list` / `-showBuildSettings` as needed.
2. Resolve the App Store Connect app and its Xcode Cloud product. Reuse the existing product and GitHub repository connection where available. Do not create duplicates.
3. Inspect existing workflows before editing. Use the available App Store Connect web or CLI workflow commands. Read each command's `--help` first when syntax or flags are uncertain.
4. Confirm the repository is connected to the expected GitHub owner and repository, and that the selected branch exists remotely. Xcode Cloud cannot build uncommitted local changes.

## Configure the workflow

Choose the workflow name, branch/PR/tag/manual triggers, Xcode and macOS versions, clean-build behavior, and edit restrictions to match the requested use. Prefer manual branch selection for a new release or beta workflow unless automation was requested.

For a single long-lived `beta` or `release` branch, configure an exact branch match where the editor supports it. A prefix such as `beta` can also match version branches like `beta/2.10.1`. Check existing refs before creating a branch whose name may conflict with versioned refs. Git cannot store both `beta` and `beta/2.10.1` as branch names at the same time because they require the same ref path.

Treat branch and tag triggers as separate events. If a release workflow listens to both the `release` branch and tags beginning with `v`, pushing the branch and then a tag can start two runs, potentially from different commits. Verify each run's source SHA and intended version. Push only refs that should trigger builds, and expect distinct runs when both refs change.

Keep Xcode Cloud's normal Derived Data and cache restoration enabled for routine builds. The “clean build” run option and the workflow's “disable caching” setting are different controls. Use a clean run to diagnose stale build state when appropriate. Disable caching for the workflow only when a reproducibility need justifies longer build times.

Use a **Build** action for compile/test validation. Use an **Archive** action when the result must be uploaded to App Store Connect. Set its project or workspace, shared scheme, platform, and Release configuration from the project itself. For TestFlight, choose an App Store eligible distribution audience. An archive action alone does not establish that the build was uploaded or distributed.

For TestFlight distribution, configure a post-action referencing the exact archive action. Resolve the intended beta group from App Store Connect and bind its ID. Distinguish internal distribution from external testing. External testing can require Beta App Review and is not implied by internal distribution.

## Use the workflow editor as the schema authority

Xcode Cloud's workflow payload has nested action and post-action fields that may not be described by public API or CLI models. Before creating or editing:

- Inspect the available workflow options and relevant subcommands.
- Read the workflow editor's current payload and existing action examples.
- Use the App Store Connect workflow editor when the payload schema or a field is uncertain.
- Do not infer archive distribution or TestFlight group fields from a minimal action-type example.

Apply the smallest change that achieves the requested behavior. After saving, read the workflow back and verify its enabled state, repository, trigger, project/scheme, platform, action type, distribution setting, archive reference, and beta-group IDs. Keep a sanitized configuration snapshot when the project needs reproducible operations. Do not store credentials or session data.

## Signing, versions, and build numbers

For App Store uploads, verify that Xcode Cloud can use the developer team and App Store Connect account for the selected app, and that automatic signing can manage distribution certificates and profiles for the app and embedded extensions. A missing provisioning profile can result from account authorization failure. Inspect the complete distribution logs before changing signing settings.

Xcode Cloud's next build number is scoped to the Cloud product and can be consumed by failed runs or other workflows. Read it before a run, compare it with existing App Store Connect builds, and never lower it to retry. If App Store Connect reports a closed pre-release train or requires a higher `CFBundleShortVersionString`, increment the app's marketing version and keep embedded app extensions aligned before uploading again. A higher build number alone does not reopen a closed version train.

### Required version preflight before push or run

Resolve the upload's marketing version from App Store Connect before triggering a release or TestFlight archive. Do this before an upload error occurs.

1. Read `MARKETING_VERSION` and `CURRENT_PROJECT_VERSION` for every app and embedded target in the selected scheme. Confirm which target settings apply to the Archive configuration.
2. List App Store versions and inspect their `versionString`, `appStoreState`, and `appVersionState`:

   ```sh
   asc versions list --app APP_ID --platform IOS --output json
   ```

3. Choose the marketing version according to the intended train. If ASC already has an open version record for the intended release, such as `PREPARE_FOR_SUBMISSION`, align the app and extension targets to that exact version. If there is no open version record and the project version matches the latest `READY_FOR_SALE` version, treat that released train as potentially closed and determine the next version before uploading. Do not blindly increment past a version record that ASC has already created for the planned release.
4. Compare the candidate version with uploaded builds and their upload state when needed:

   ```sh
   asc builds info --app APP_ID --latest --version VERSION --platform IOS \
     --include buildUpload,preReleaseVersion,buildBetaDetail,betaGroups
   ```

5. Keep `CURRENT_PROJECT_VERSION` monotonic and separate from `MARKETING_VERSION`. Never lower the Cloud build number to retry a run. A higher build number alone does not reopen a closed pre-release train.

Do not infer a version-train rejection from a generic Cloud preparation, export, or proxy failure. Confirm it from an explicit App Store Connect or ITMS diagnostic. For example, `Session Proxy Provider` authentication errors and a message that no account has App Store Connect access for the developer team identify an account/access failure, not a duplicate-version rejection. Resolve the indicated cause rather than changing the marketing version speculatively.

Observed case: the project was at `1.9.7`, which ASC marked `READY_FOR_SALE`, while ASC already had `2.0.0` in `PREPARE_FOR_SUBMISSION`. Aligning the project to `2.0.0` produced Cloud build 34, uploaded as `2.0.0 (34)` with processing state `VALID` and internal TestFlight state `IN_BETA_TESTING`. The previous Cloud run's export failure explicitly reported that `Session Proxy Provider` could not authenticate and no ASC-accessible account was found for the team. Treat the version preflight and the authentication diagnosis as separate checks. The successful version change does not erase or reclassify that earlier authentication error.

Audit every app and embedded extension target in the release scheme, including platform-specific extensions and action extensions. Keep their `MARKETING_VERSION` and `CURRENT_PROJECT_VERSION` aligned with the containing app as required by the archive. A warning that an extension's `CFBundleVersion` differs from the app's can predict App Store Connect preparation failure even when Xcode has produced an archive and exported packages. Do not limit the version check to the main app target.

## Trigger and verify end to end

Run only against a pushed branch containing the intended commit. Trigger from App Store Connect or, when supported, with:

```sh
asc xcode-cloud run \
  --app APP_ID \
  --workflow-id WORKFLOW_ID \
  --branch BRANCH \
  --clean
```

Record the run ID and source commit. Check the run and every action, then verify the uploaded build in App Store Connect. For TestFlight, confirm all of the following:

- Archive action and distribution post-action succeeded.
- The build exists for the expected marketing version and build number and has processing state `VALID`.
- `buildBetaDetail.internalBuildState` is `IN_BETA_TESTING` and the expected beta group is related to the build.
- The app and embedded extensions carry consistent versions. Inspect the exported artifact when Cloud's archive metadata differs from its final exported IPA.

Useful commands include `asc xcode-cloud status`, `asc xcode-cloud doctor`, `asc xcode-cloud actions list`, `asc builds info`, and `asc testflight groups builds list`. Check their help for selectors and include flags. A successful archive without a valid App Store Connect build and the expected TestFlight group relation is not a completed TestFlight workflow.

When logs and delivery notifications appear inconsistent, inspect the App Store Connect build/upload record and Apple's delivery email before concluding the root cause. A generic Cloud preparation or proxy error may coexist with a later server-side ITMS rejection. Report the specific ITMS code when available. Do not treat a generic log message as a definitive diagnosis.

An observed failure pattern is an app target using a newer marketing/build version while an embedded extension still declares an older `CFBundleVersion`. Xcode Cloud can export archives and still fail later while preparing them for App Store Connect. Aligning the app and extension targets can resolve that mismatch, but it does not prove the cause of any separate upload failure that has only a generic preparation error.

## Report the result

State the workflow name and ID, repository and trigger, action/distribution setup, run ID and source SHA, build number, and App Store Connect processing/TestFlight state. Separate verified success from pending device testing or App Review. If the workflow fails, identify the failed action and cite the most specific available App Store Connect or ITMS diagnostic.
