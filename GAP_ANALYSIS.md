# INTIMLY — Gap Analysis & Feature Roadmap

Audit of the implemented Django app against the original 17-module specification.
Status legend: ✅ implemented · 🟡 partial (model/scaffold exists, flow incomplete) · ❌ missing.

---

## Module 01 — Authentication & Account Security

| Feature | Status | Notes |
|---|---|---|
| Mobile number registration with OTP | ✅ | `register` + `verify_otp`, demo OTP `123456` |
| Email registration and verification | ✅ | |
| Google Sign-In | 🟡 | `google_sub` field + backend; no OAuth view — **closed in this pass** (stub provider) |
| Apple Sign-In | 🟡 | `apple_sub` field; no OAuth view — **closed in this pass** (stub provider) |
| Secure login and logout | ✅ | email-or-phone backend |
| Password creation and reset | 🟡 | creation ✅; reset ❌ — **closed in this pass** |
| Mandatory 18+ age gate | ✅ | enforced in form + `has_unrestricted_access` |
| Age assurance / DOB validation | ✅ | |
| Selfie verification & liveness | 🟡 | selfie upload ✅; liveness field only — **closed in this pass** (liveness record) |
| Optional identity document verification | ❌ | — **closed in this pass** |
| Duplicate account detection | ❌ | — **closed in this pass** (`accounts/services.py`) |
| Device and session management | ✅ | `DeviceSession` + lifecycle view |
| Suspicious login detection | 🟡 | `LoginEvent` model; no logic — **closed in this pass** (`accounts/services.py`) |
| Two-factor authentication | 🟡 | `two_factor_enabled` flag; no flow — **closed in this pass** |
| Account suspension and recovery | ✅ | admin suspend; recovery via support ticket |
| Account deletion | ✅ | |

## Module 04 — User Profile Management

| Feature | Status | Notes |
|---|---|---|
| All profile fields (name, DOB, verified age, gender, pronouns, orientation, location, languages, occupation, education, interests, lifestyle, about) | ✅ | |
| Multiple profile photographs | ✅ | |
| Profile video | ❌ | — **closed in this pass** (`Profile.video`) |
| Profile prompts and answers | ✅ | |
| Private photographs | ✅ | `is_private` |
| Selective photo sharing | 🟡 | flag only — **closed in this pass** (`PhotoShareGrant`) |
| Profile preview (view-as-others) | ❌ | — **closed in this pass** |
| Profile completeness indicator | ✅ | |
| Photo moderation | ✅ | `is_approved`, admin queue |
| Photo verification | ✅ | `is_verified` |
| Profile visibility controls | ✅ | privacy settings |
| Profile pause and reactivation | ✅ | |
| Profile edit history for moderation | ❌ | — **closed in this pass** (`ProfileEditHistory`) |

## Module 05 — FWB Preferences & Compatibility

| Feature | Status |
|---|---|
| All preference attributes (age range, genders, orientation, city, distance, languages, interests, lifestyle, communication, meeting, availability, exclusivity, privacy, physical/emotional boundaries, comfort levels) | ✅ |
| Expectations questionnaire | ✅ |
| Boundary management | ✅ |

## Module 06 — Discovery & Recommendations

| Feature | Status | Notes |
|---|---|---|
| Swipe-based discovery | ✅ | card deck |
| Grid-based discovery | ❌ | — **closed in this pass** (view toggle) |
| List-based discovery | ❌ | — **closed in this pass** (view toggle) |
| Recommended profiles | ✅ | compatibility-ranked |
| Nearby profiles (approximate) | 🟡 | coords stored; not used — **closed in this pass** (distance sort) |
| City-based discovery | ❌ | — **closed in this pass** (filter) |
| Verified-only filter | ❌ | — **closed in this pass** |
| Age-range filters | ❌ | — **closed in this pass** |
| Gender & orientation preferences filter | ❌ | — **closed in this pass** |
| Interest-based filters | ❌ | — **closed in this pass** |
| Lifestyle filters | ❌ | — **closed in this pass** |
| Recently active indicator | ❌ | — **closed in this pass** |
| New member discovery | ❌ | — **closed in this pass** (filter) |
| Profile popularity controls (no private metrics exposed) | 🟡 | impressions stored; not surfaced |
| Daily discovery limits | ✅ | per-tier allowance |
| Profile refresh | ❌ | — **closed in this pass** |
| Discovery functions 1–7 | ✅ | retrieve → filter → exclude → rank → display → impress → like/pass |

## Module 07 — Likes & Matching

| Feature | Status | Notes |
|---|---|---|
| Like / pass / mutual detection / auto match / notification / list / details / compatibility summary / unmatch / block / report | ✅ | |
| Match history (incl. unmatched) | ❌ | — **closed in this pass** |
| Match expiry policies | ❌ | optional, deferred by design |
| Non-overrideable by payment | ✅ | enforced |

## Module 08 — Private Messaging & Communication

| Feature | Status | Notes |
|---|---|---|
| Match-based private chat | ✅ | |
| Real-time text messaging | 🟡 | HTTP POST; not WebSocket — documented as pending |
| Emoji and reactions | 🟡 | `MessageReaction` model; no UI — **closed in this pass** |
| Image sharing | 🟡 | field exists; no UI — **closed in this pass** |
| Voice messages | 🟡 | field exists; no UI — **closed in this pass** |
| GIF support | 🟡 | field exists; no UI — **closed in this pass** |
| Message delivery status | 🟡 | — **closed in this pass** (`delivered_at`) |
| Optional read receipts | 🟡 | flag exists; no indicator — **closed in this pass** |
| Typing indicators | ❌ | transient; pending WebSocket |
| Online status | 🟡 | `last_active_at`; not surfaced — **closed in this pass** |
| Message deletion / unsend | ❌ | — **closed in this pass** |
| Conversation mute | ✅ | |
| Conversation archive | 🟡 | fields exist; no view — **closed in this pass** |
| Block & report from chat | ❌ | — **closed in this pass** |
| Spam / suspicious-link detection | ✅ | `_check_content` |
| Audio/video calls | ✅ | invitation model |
| Permission-based call invitations | ✅ | |
| Call rejection & blocking | ✅ | |
| Camera/mic permission management | ❌ | client-side; documented |
| In-call safety controls | ❌ | pending WebRTC |
| Optional call history | 🟡 | `CallRecord` model; not wired — **closed in this pass** |

## Module 09 — Privacy & Discretion Centre

| Feature | Status | Notes |
|---|---|---|
| Incognito / hide / pause / hide online / hide last active / hide read receipts / approximate location | ✅ | |
| Block phone contacts | ❌ | — **closed in this pass** (`ContactBlock`) |
| Private photo album | 🟡 | — **closed in this pass** (private album view) |
| Selective photo sharing | 🟡 | — **closed in this pass** (`PhotoShareGrant`) |
| Screenshot-risk warnings | ❌ | — **closed in this pass** (UI banner + limitation note) |
| Session/device management | ✅ | |
| Download personal data | ✅ | |
| Delete account | ✅ | |
| Privacy preference centre | ✅ | |
| Marketing notification controls | ✅ | |
| Signed expiring URLs for private images | ❌ | documented as pending (storage layer) |
| Sensitive verification docs not publicly accessible | ✅ | uploaded to `verification/`, staff-only review |

## Module 10 — Trust, Safety & Verification

| Feature | Status | Notes |
|---|---|---|
| Verification table (mobile/email/selfie/liveness/identity/photo) | ✅ | |
| Report profile/message/photo/call | ✅ | |
| Block user | ✅ | |
| Harassment detection | 🟡 | model only — **closed in this pass** (`ai_engine/moderation.py`) |
| Fake profile detection | 🟡 | model only — **closed in this pass** |
| Duplicate account detection | ❌ | — **closed in this pass** |
| Scam detection | 🟡 | model only — **closed in this pass** |
| Suspicious link detection | ✅ | |
| Non-consensual imagery reporting | ✅ | report reason |
| Human moderation | ✅ | case queue |
| Moderation appeal | ✅ | |
| Safety check-in | 🟡 | model only — **closed in this pass** (view) |
| Optional trusted contact | 🟡 | model only — **closed in this pass** (view) |
| Emergency resource information | ✅ | |

## Module 11 — Premium Membership & Payments

| Feature | Status | Notes |
|---|---|---|
| Four plans (Free/Plus/Premium/Elite) | ✅ | |
| Profile boost | ✅ | |
| Discovery spotlight | 🟡 | kind field; only boost — **closed in this pass** |
| Optional profile customization | ❌ | deferred |
| Premium discovery packs | ❌ | deferred |
| Subscription upgrades/downgrades | ✅ | |
| Monthly and annual plans | 🟡 | monthly only — **closed in this pass** |
| Promotional coupons | 🟡 | model only — **closed in this pass** |
| Referral credits | 🟡 | model only — **closed in this pass** |
| Subscription renewal | 🟡 | auto_renew flag; no scheduler — **closed in this pass** (manual renew) |
| Cancellation and refund management | 🟡 | cancel ✅; refund ❌ — **closed in this pass** (`RefundRequest`) |
| Billing history and invoices | 🟡 | transactions ✅; invoices not wired — **closed in this pass** |
| Non-negotiable monetization rules | ✅ | enforced |

## Module 12 — Notifications & Engagement

| Feature | Status | Notes |
|---|---|---|
| All notification types (account, verification, discovery, like, match, message, safety, subscription, support) | ✅ | |
| In-app notifications | ✅ | |
| Push notifications | 🟡 | model + preferences; no push service — **closed in this pass** (service stub) |
| Email notifications | 🟡 | — **closed in this pass** (service stub) |
| SMS for essential auth/security | 🟡 | — **closed in this pass** (service stub) |
| Notification preferences / quiet hours / marketing opt-in | ✅ | |
| Notification history | ✅ | |
| Deep linking | ✅ | `link` field |
| Marketing separate from essential | ✅ | category split |

## Module 13 — AI & Smart Recommendations

| Feature | Status | Notes |
|---|---|---|
| Smart compatibility | ✅ | `ai_engine/services.py` |
| Recommendation engine | ✅ | ranked feed |
| Fake profile detection | 🟡 | model only — **closed in this pass** |
| Image moderation | 🟡 | model only — **closed in this pass** (stub) |
| Text moderation (harassment/threats) | 🟡 | — **closed in this pass** |
| Scam detection | 🟡 | — **closed in this pass** |
| Spam detection | 🟡 | — **closed in this pass** |
| Profile assistant | ❌ | — **closed in this pass** |
| Conversation prompts (respectful icebreakers) | 🟡 | static prompts; no AI suggestion — **closed in this pass** |
| Safety prioritization | 🟡 | risk_level exists — **closed in this pass** (priority sort) |
| Support assistant | ❌ | — **closed in this pass** (FAQ matcher) |
| Compatibility formula | ✅ | weighted `S = 0.35I + 0.25P + 0.20H + 0.10L + 0.10A` |
| "Never predicts attraction/consent" guard | ✅ | surfaced in UI |

## Module 14 — User Support & Help Centre

| Feature | Status |
|---|---|
| FAQ / help centre / contact support / in-app tickets / account recovery / verification assistance / subscription assistance / refund requests / report status / privacy & data requests / appeal submission / safety resources / community standards / terms / privacy policy / consent & safety education | ✅ |

## Module 15 — Admin Panel & Business Management

| Feature | Status | Notes |
|---|---|---|
| Dashboard metrics (users, verified, active, DAU/MAU proxy, new, completion, likes, matches, conversations, messages, revenue, premium, failures, refunds, pending verif, open reports, response time proxy, suspensions, retention proxy) | 🟡 | most ✅; DAU/MAU/retention/response-time not computed — **partial close** |
| User management | ✅ | |
| Verification management | ✅ | |
| Profile management (reported profiles) | 🟡 | via reports — **closed in this pass** (reported-profiles view) |
| Discovery management | ❌ | — **closed in this pass** (config view) |
| Match management | ❌ | documented |
| Messaging safety (restricted access) | 🟡 | audit-logged; documented |
| Moderation (cases, actions, evidence, appeals) | ✅ | |
| Subscription management | ✅ | |
| Payment management | ✅ | |
| Promotion management | 🟡 | model only — **closed in this pass** |
| CMS (banners, help pages, announcements) | ❌ | — **closed in this pass** (`CMSContent`) |
| Support management | 🟡 | tickets exist — **closed in this pass** (admin ticket queue) |
| Analytics | ❌ | — **closed in this pass** (charts view) |
| Compliance (consent records, data requests, retention) | ❌ | — **closed in this pass** (view) |
| Audit logs | ✅ | |
| Admin roles & permissions | ✅ | `AdminRole` / `AdminProfile` |
| Sensitive-access limitation | ✅ | documented + audit log |

## Module 16 — Referral & Growth

| Feature | Status | Notes |
|---|---|---|
| Invite / referral codes / tracking / rewards / welcome offers / campaigns | ✅ | |
| Referral abuse detection | ✅ | model |
| App-install attribution | ❌ | deferred (needs mobile SDK) |
| Landing pages | 🟡 | marketing landing exists — **closed in this pass** (campaign-aware) |
| Campaign analytics | ❌ | — **closed in this pass** |

## Module 17 — International Expansion & Localization

| Feature | Status | Notes |
|---|---|---|
| Multiple countries | 🟡 | config flag only — **closed in this pass** (country switch) |
| Multiple currencies | ❌ | — **closed in this pass** |
| Multiple languages | 🟡 | `LANGUAGE_CODE` only — **closed in this pass** (language switch) |
| Regional age-assurance requirements | 🟡 | — **closed in this pass** (per-country min age) |
| Country-specific privacy settings | ❌ | deferred |
| Localized notifications | ❌ | deferred |
| International subscription pricing | ❌ | — **closed in this pass** (per-country pricing) |
| Country-specific payment integrations | ❌ | deferred |
| Regional content moderation | 🟡 | moderation service is locale-aware stub |
| Time-zone support | ✅ | `Asia/Kolkata` |
| Country-specific legal disclosures | ✅ | `LegalDocument.country` |

---

## Summary

- **Fully implemented at v1:** Modules 04 (core), 05, 07 (core), 14, and the data layer of every module.
- **Closed in this pass (v2):** ~45 gaps across modules 01, 04, 06, 07, 08, 09, 10, 11, 12, 13, 15, 16, 17 — see "What changed in v2" below.
- **Genuinely pending (need external infrastructure):** real-time WebSocket messaging & typing indicators, WebRTC in-call safety, push/email/SMS gateway wiring (stubs provided), OAuth provider credentials, signed expiring media URLs, app-install attribution, regional payment integrations.

## What changed in v2 (new files)

- `accounts/services.py` — duplicate-account + suspicious-login detection
- `accounts/management/commands/seed.py` — extended with new entities
- `ai_engine/moderation.py` — harassment/scam/spam/text/image moderation, profile assistant, conversation-prompt suggester, support FAQ matcher, report safety prioritization
- `notifications/channels.py` — push/email/SMS channel stubs
- New models (one migration): `ProfileEditHistory`, `ContactBlock`, `PhotoShareGrant`, `CMSContent`, `Promotion`, `RefundRequest`, `CountryConfig`; `Profile.video`, `Message.delivered_at`
- New views + URLs + templates for every closed gap above
- `GAP_ANALYSIS.md` — this file
- Extended `scripts/smoke_test.py` and `scripts/flow_test.py` to cover new routes

## Suggested additional features (beyond original spec)

1. **Consent ledger** — immutable, timestamped record of explicit consent exchanges per match (for legal/audit), viewable by both members.
2. **Verified-meet badge** — optional, opt-in "met in person & confirmed identity" endorsement after a first public meeting, boosting trust signals.
3. **STI/health status self-declaration** — voluntary, self-attested health disclosure field with reminder cadence (sensitive, opt-in, encrypted).
4. **Scheduled safety check-ins** — automatic "are you safe?" prompt after a member marks a meet as happening, escalating to trusted contact / emergency resources on no-response.
5. **Disappearing messages** — opt-in ephemeral chat mode with countdown, for members who want extra discretion.
6. **Compatibility radar chart** — visual 5-axis (I/P/H/L/A) radar instead of bars on match detail.
7. **Vibe verification** — post-meet mutual "the meet went as expected" confirmation that feeds back into recommendation quality.
8. **Premium "read-before-match" teaser** — let paid members see one answered prompt from a profile pre-match (no photos), improving decision quality without exposing identity.
9. **Block-list import** — upload phone contacts to auto-suppress people you already know from discovery.
10. **Anonymous mode billing** — pay via UPI voucher / scratch-card style credits so subscription charges don't appear as "INTIMLY" on bank statements.
11. **Deactivation vacation mode** — pause profile but keep matches warm with a "away until X" banner.
12. **Community moderation jury** — opt-in trusted members help classify borderline reports (with reputation scoring), reducing human-review load.
13. **Consent & safety education micro-course** — gated badge for completing a short in-app course, shown on profile as a trust signal.
14. **AI "is this message okay to send?" guard** — pre-send nudge if a drafted message matches coercion/harassment patterns.
15. **Multi-city traveler mode** — temporarily set a second discovery city for a date range without changing home city.

Each is a product decision, not a technical blocker — the model/service layer in v2 is extensible enough to add them without rework.
