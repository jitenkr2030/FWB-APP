# INTIMLY — Full-Stack Django Platform

> A premium, private, safety-first platform that connects adults who mutually want **friendship combined with consensual physical intimacy** — Friends with Benefits (FWB) — without traditional romantic commitment.

INTIMLY has exactly **one relationship category: Friends with Benefits**. There is no friendship-only, casual dating, serious dating, marriage, long-term-relationship or general social-networking track. Gender, orientation, interests, preferences and boundaries are **compatibility attributes**, not separate relationship categories.

Initial market: **India**. The system is designed so additional countries can be enabled through configuration rather than rebuilding the platform.

---

## Quick start

```bash
cd intimly
pip install -r requirements.txt          # Django 6.x + Pillow
python manage.py migrate                 # creates db.sqlite3
python manage.py seed                    # loads demo data
python manage.py runserver 0.0.0.0:8000  # start the app
```

Then open http://127.0.0.1:8000/

### Demo accounts (created by `seed`)

| Role | Email | Password |
|------|-------|----------|
| Superuser / Admin | `admin@intimly.test` | `adminpass123` |
| Verified member | `aarav@intimly.test` | `intimly123` |
| …11 more members | `<name>@intimly.test` | `intimly123` |

Registration uses a **demo OTP `123456`** (shown only in DEBUG builds — in production it is delivered via an SMS/email gateway and never returned to the client).

---

## Architecture

A single Django project (`intimly_project`) with **11 domain apps**, one per product module group:

| App | Modules | Responsibility |
|-----|---------|----------------|
| `accounts` | 01, 04, 09 | Auth & account security, profile management, privacy & visibility controls |
| `preferences` | 05 | FWB preferences, boundaries, expectations questionnaire |
| `discovery` | 06, 07 | Discovery & recommendations, likes & mutual matching |
| `messaging` | 08 | Private messaging, media, permission-based calls |
| `safety` | 10 | Reports, blocks, verification, moderation workflow |
| `billing` | 11 | Freemium subscriptions, transactions, boosts |
| `notifications` | 12 | In-app / push / email / SMS, quiet hours, marketing opt-in |
| `ai_engine` | 13 | Compatibility scoring, fraud & moderation signals |
| `adminpanel` | 15 | Custom business dashboard, user/moderation/billing/audit management |
| `growth` | 16 | Referral codes, campaigns, abuse detection |
| `support` | 14, 17 | Help centre, FAQ, support tickets, safety resources, legal docs |

**Custom user model** (`accounts.User`): email/phone authentication, mandatory 18+ age gate, verification levels (None → Basic → Selfie → Identity), account status lifecycle, social sign-in fields.

### URL map

| Prefix | App |
|--------|-----|
| `/` | accounts (landing, register, login, profile, privacy, account lifecycle) |
| `/discover/` | discovery feed + like/pass/matches |
| `/chat/` | messaging |
| `/preferences/` | FWB preferences, boundaries, questionnaire |
| `/safety/` | reports, blocks, appeals |
| `/billing/` | plans, subscribe, boost, transactions |
| `/notifications/` | notifications + settings |
| `/insights/` | AI compatibility insights & safety signals |
| `/business/` | custom admin panel (staff only) |
| `/referrals/` | referral & growth |
| `/support/` | help centre, tickets, safety resources |
| `/admin/` | Django built-in admin (superuser) |

---

## Critical product & safety rules (enforced in code)

- **One relationship category only** — FWB. Preferences/boundaries are compatibility attributes (`preferences` app).
- **18+ age gate is mandatory.** `User.is_adult` / `has_unrestricted_access` gate discovery & messaging. Unverified users are redirected to `/verify-status/` instead of discovery (`accounts.utils.verified_adult_required`).
- **Mutual interest before any match.** `discovery.views.like` creates a `Match` + `Conversation` only after both members liked. No premium, boost or payment can force a match or override a decision.
- **Messaging only after a match.** Calls only after a mutual match **and** explicit acceptance of a call invitation (`messaging` app).
- **Exact GPS is never exposed.** Only approximate coordinates are stored for distance ranking; approximate location is the default.
- **Consent is never automatic.** Stated throughout the preferences, boundaries and questionnaire flows and in the UI copy.
- **Freemium stays fair.** No paid access to unmatched inboxes, no purchase of consent, no guaranteed matches, no paid bypass of blocks/safety (`billing` app).
- **Sensitive admin access is limited & audited.** Private messages, intimate images and identity documents are not freely accessible to admins; sensitive actions are written to `AuditLog`.

### Compatibility model (Module 13)

```
S = 0.35·I + 0.25·P + 0.20·H + 0.10·L + 0.10·A
  I = FWB intention compatibility
  P = Preference compatibility
  H = Shared interests
  L = Language compatibility
  A = Availability & communication compatibility
```

Implemented in `ai_engine/services.py`. Hard eligibility & safety checks run **before** scoring. A score is only a recommendation signal — it never predicts attraction, sexual compatibility or consent.

### Subscription plans (illustrative)

| Plan | Price | Daily discovery |
|------|-------|-----------------|
| Free | ₹0 | 10 |
| Plus | ₹199/mo | 50 |
| Premium | ₹399/mo | 100 |
| Elite | ₹799/mo | 200 |

Illustrative pricing for product planning, not validated market pricing.

---

## What's included

- Full model layer across all 17 modules (40+ models, migrated to SQLite).
- Function-based views with login + verified-adult gating, plus a staff-gated custom admin panel.
- ~35 responsive templates (mobile-first, premium dark theme) + a single stylesheet and small JS helper.
- A `seed` management command that creates an admin, 12 verified-adult members with profiles, preferences, boundaries, prompt answers, 6 mutual matches with conversations/messages, notifications, reports, moderation cases, transactions, help articles, safety resources and legal documents.
- Two verification scripts under the repo's `scripts/` folder: `smoke_test.py` (all GET routes for member + admin + public) and `flow_test.py` (like/message/subscribe/report/privacy POST flows).

## Verification

```bash
python /path/to/scripts/smoke_test.py   # 50 routes (member + admin + public + plus), expects 0 failures
python /path/to/scripts/flow_test.py    # 23 POST assertions (incl. v2 plus flows), expects 0 failures
```

Both pass with **0 failures** on a freshly seeded database.

## v2 — gap closure (`plus` app + services)

A second pass audited the original spec module-by-module and closed ~45 gaps.
See **[GAP_ANALYSIS.md](GAP_ANALYSIS.md)** for the full implemented/partial/missing
table and suggested additional features. New files:

- `plus/` app — one URL prefix (`/plus/`) with a hub at `/plus/` linking every
  v2 feature; views close gaps in Modules 01, 04, 06, 07, 08, 09, 10, 11, 13, 15, 17.
- `accounts/services.py` — duplicate-account + suspicious-login detection.
- `ai_engine/moderation.py` — harassment/scam/spam/suspicious-link text
  moderation, image-moderation stub, fake-profile score, profile assistant,
  conversation icebreakers, support FAQ matcher, report safety prioritization.
- `notifications/channels.py` — push / email / SMS delivery channel stubs.
- New models (one migration per app): `ProfileEditHistory`, `ContactBlock`,
  `PhotoShareGrant`, `CountryConfig` (accounts); `CMSContent` (adminpanel);
  `Promotion` (growth); `RefundRequest` (billing); plus `Profile.video` and
  `Message.delivered_at` fields.

Closed highlights: password reset, 2FA enrollment, identity-document upload,
Google/Apple sign-in stub, profile preview & edit history, selective photo
sharing, private album, block-phone-contacts, discovery filters (verified-only,
age, gender, city) + grid/list toggle + nearby/new/active sorts, match history,
chat image/voice/GIF, emoji reactions, message delete/unsend, archive,
report-from-chat, call history, trusted contacts, safety check-ins, coupons,
annual plans, refund requests, invoices, AI profile assistant & icebreakers &
support assistant, admin analytics/CMS/promotions/reported-profiles/discovery-
config/support-queue/compliance, and country/currency/language switching.

Genuinely pending (need external infra): real-time WebSocket chat & typing,
WebRTC in-call safety, push/email/SMS gateway wiring (stubs provided), OAuth
credentials, signed expiring media URLs, app-install attribution.

## Project layout

```
intimly/
├── manage.py
├── requirements.txt
├── README.md
├── GAP_ANALYSIS.md            # v2 audit: implemented/partial/missing + suggestions
├── db.sqlite3                  # created by migrate + seed
├── intimly_project/            # settings, root urls, wsgi/asgi
├── accounts/                   # + management/commands/seed.py, services.py
├── preferences/  discovery/  messaging/  safety/  billing/
├── notifications/  ai_engine/  adminpanel/  growth/  support/
├── plus/                       # v2 gap-closing features (one app, one URL prefix)
├── templates/                  # base.html + per-app + plus/ templates
├── static/css|js               # style.css, app.js
└── media/                      # uploaded photos / verification images
```

## Notes & next steps

- **Storage:** SQLite for the demonstrable build. Swap to PostgreSQL for production (no model changes needed).
- **Real-time messaging & calls:** the data model and permission flow are in place; wire WebSockets (Django Channels) and a WebRTC signalling layer for live chat/calls.
- **OTP / SMS / email:** replace the demo OTP with a real SMS/email gateway; the verification record flow already exists.
- **Payments:** `Transaction` records are created with a demo gateway ref; integrate a PCI-compliant provider (e.g. Razorpay/UPI for India) and app-store billing per platform rules.
- **Localization (Module 17):** `LANGUAGE_CODE`, `TIME_ZONE`, `INTIMLY_MARKET_COUNTRY` and per-country `LegalDocument` rows drive regional settings; additional countries are enabled via configuration.
- **Screenshot prevention** is not guaranteed across devices — the UI communicates this limitation honestly.

Consent on INTIMLY is always freely given, specific and ongoing.
