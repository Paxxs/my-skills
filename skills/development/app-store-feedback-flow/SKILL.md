---
name: app-store-feedback-flow
description: Add or improve an iOS feedback entry point that sends users to an App Store review once, remembers their confirmation, and routes later uses to the app's existing email feedback flow.
---

# App Store Feedback Flow

Implement a localized feedback entry point with this progression: the first use opens the app's App Store review page, a confirmation shown after the user returns can record that they completed the store-feedback step, and later uses go directly to the existing email feedback flow.

## Implementation

1. Inspect the relevant About or Settings UI, existing email handler and payload, App Store URL configuration, scene lifecycle handling, localization resources, and established UI patterns. Keep unrelated behavior intact.
2. Resolve the app's real numeric Apple ID from project configuration or a trusted App Store Connect source. Do not substitute the App Store Connect resource ID or guess a value. Construct the review URL with `action=write-review`.
3. Keep the existing email handler as the sole email path, including its composer, payload, mailto fallback, and error handling.
4. Persist a small preference indicating that the user confirmed the store-feedback step. Follow the app's existing persistence conventions. Check this preference when the feedback entry point is activated. When it is set, invoke the existing email handler directly without opening the store or showing the store-return confirmation.
5. While the preference is unset, open the review URL using the app's established URL-opening API. Show the return confirmation only when the URL open was accepted and app lifecycle signals show that the user left and returned. Do not use a fixed delay or show it just because the scene is active.
6. Set the persistent preference only from the user's affirmative confirmation action. Dismissing the alert or choosing email does not confirm the store-feedback step. The confirmation must not claim the app can verify that Apple accepted or published a review.
7. If the review URL is invalid or the open request is rejected, provide an unavailable-store state with access to the existing email handler. Do not show the return confirmation for a rejected request. If an alert action launches email, dismiss the alert before invoking the handler to avoid overlapping presentations.
8. Localize all new user-facing text for every supported locale. Use concise, natural copy, follow the project's localization format, and avoid unrelated catalog churn. Use native alert action semantics and the app's semantic tint, and verify legibility in light and dark appearance.

Use the project's existing persistence and presentation patterns where they fit. For example, a SwiftUI app may use `@AppStorage` for the confirmation preference, `openURL` for the review link, and `scenePhase` to coordinate the return. Adapt the mechanism to the app's architecture rather than introducing a new abstraction solely for this flow.

## Verification

- Verify the review URL uses this app's numeric Apple ID and includes `action=write-review`.
- With the preference unset, confirm activation opens the store and does not immediately show the return alert. Return to the app and confirm the alert appears once.
- Confirm the affirmative action persists the preference. Activate the entry point again and verify it routes directly to the existing email flow.
- Confirm dismissing the alert or choosing email does not set the preference, and that the existing email payload and fallback remain intact.
- Exercise an invalid or rejected review URL and verify email remains available without a false return confirmation.
- Check added localization values and alert readability in light and dark appearance. Prefer a focused end-to-end simulator check for the user-visible flow and retain a repeatable artifact when the available tooling supports it.
