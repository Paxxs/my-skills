---
name: app-store-feedback-flow
description: Add or improve an iOS feedback entry point that sends users to an App Store review and offers email as a fallback, especially in SwiftUI About or Settings screens.
---

# App Store Feedback Flow

Implement a localized feedback entry point that can direct users to the App Store review page, explain what happens when they return, and reuse the app's existing email feedback flow.

## Implementation

1. Inspect the relevant About or Settings UI, existing email handler and payload, App Store URL configuration, scene lifecycle handling, localization resources, and established UI patterns. Keep unrelated behavior intact.
2. Resolve the app's numeric Apple ID from project configuration or a trusted App Store Connect source. Do not guess it or substitute the App Store Connect app resource ID. Construct the review URL with `action=write-review`.
3. Keep the existing email handler as the sole email path, including its composer, payload, mailto fallback, and error handling.
4. Persist a small preference indicating that the user confirmed the store-feedback step. Follow the app's existing persistence conventions. Check this preference when the feedback entry point is activated. When it is set, invoke the existing email handler directly without opening the store or showing the store-return confirmation.
5. While the preference is unset, open the review URL using the app's established URL-opening API. Show the return confirmation only when the URL open was accepted and app lifecycle signals show that the user left and returned. Do not use a fixed delay or show it just because the scene is active.
6. Set the persistent preference only from the user's affirmative confirmation action. Dismissing the alert or choosing email does not confirm the store-feedback step. The confirmation must not claim the app can verify that Apple accepted or published a review.
7. If the review URL is invalid or the open request is rejected, provide an unavailable-store state with access to the existing email handler. Do not show the return confirmation for a rejected request. If an alert action launches email, dismiss the alert before invoking the handler to avoid overlapping presentations.
8. Localize all new user-facing text for every supported locale. Use concise, natural copy, follow the project's localization format, and avoid unrelated catalog churn. Use native alert action semantics and the app's semantic tint, then verify legibility in light and dark appearance.

Use the project's existing persistence and presentation patterns where they fit. For example, a SwiftUI app may use `@AppStorage` for the confirmation preference, `openURL` for the review link, and `scenePhase` to coordinate the return. Adapt the mechanism to the app's architecture rather than introducing a new abstraction solely for this flow.

## States and Failure Handling

- **Store opened:** Wait for a real foreground return, then show a brief confirmation with a dismiss action and an email fallback.
- **Invalid review URL or rejected open request:** Keep a path forward by showing an unavailable-store state that can launch the existing email feedback flow.
- **Mail composer unavailable:** Preserve the existing mailto fallback and its status or error messaging.
- **Confirmation action:** Dismiss only. Do not claim to know whether Apple accepted or published a review.
- **Email action:** Dismiss the alert first when necessary, then invoke the existing feedback handler after the alert transition to avoid overlapping presentations.

Avoid showing the return alert when the store URL was rejected or merely because the view was already active. When the scene may remain active during an external presentation, use the URL-open result and app lifecycle together. Do not rely on a fixed delay.

## Alert Appearance

Use the app's native alert and established button hierarchy. Keep the confirmation action visually primary and email visually secondary, while both remain legible in light and dark appearance.

SwiftUI system alert actions are rendered by the platform. Arbitrary `ButtonStyle` modifiers may not be honored there. Prefer supported default-action or role semantics and the app's semantic tint, then inspect actual simulator rendering. Avoid forcing `.white` or `.primary` as a universal tint because either can reduce contrast or produce an unintended monochrome alert in one appearance. If the product requires exact custom action colors, use an established project alert component rather than layering unsupported styles onto `.alert`.

## Localization

Localize the complete experience, including the confirmation title and body, confirmation action, email action, unavailable-store state, and any mail-fallback status. Preserve the meaning that a review may not have been submitted and that email remains available. Keep button labels short and idiomatic for each locale. Follow the project's String Catalog conventions and check that every supported locale has translated values rather than an accidental English fallback.

## Verification

- Confirm the review URL uses the app's numeric Apple ID and includes `action=write-review`.
- Activate Feedback and confirm it opens the review destination without immediately displaying the return confirmation.
- Return to the app and confirm the alert appears once.
- Activate the confirmation action and confirm the alert dismisses without claiming the review was submitted.
- Activate the email action and confirm it reaches the existing composer or mailto fallback with the existing payload.
- Simulate or exercise an invalid or rejected store URL and confirm email remains reachable.
- Inspect alert actions in light and dark appearance for hierarchy and readable text.
- Check every supported localization for natural phrasing, truncation, and layout fit.
- Prefer a focused end-to-end simulator pass for this user-visible flow. Capture screenshots or another repeatable artifact when the available tooling supports it. Use a targeted build or catalog check as supporting validation.
