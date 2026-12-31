---
hip: 1485
title: Unified Login and Multi-Factor Authentication Standard
author: Hanzo AI
type: Standards Track
category: Interface
status: Draft
created: 2026-12-16
requires: HIP-0111, HIP-0449, HIP-1452
---

# HIP-1485: Unified Login and Multi-Factor Authentication Standard

## Abstract

This specification defines the **Unified Login and Multi-Factor Authentication (MFA) Standard** across Hanzo IAM (`hanzoai/iam`), the `@hanzo/iam` SDK (`hanzo-js/iam`), `@hanzo/ui` (`hanzoai/ui`), the canonical sign-in portal (`https://hanzo.ai/login`, `/login/mfa`, `/login/oauth/device`), partner identity portals (`hanzoai/id`), Hanzo Desktop, Hanzo Mobile, and the Hanzo CLI (`hanzoai/cli`). It extends [HIP-0111](./hip-0111-iam-authentication-standard.md), [HIP-0449](./hip-0449-hanzo-login.md), and [HIP-1452](./hip-1452-hanzo-approvals.md) with one canonical factor model, preferred-first factor ordering, on-demand challenge inspection and OTP delivery endpoints, WebAuthn second-factor assertion, collapsed last-resort recovery disclosure, unified `[data-signin]` input focus styling across dark and light themes, and a mandatory Playwright E2E acceptance gate.

## Motivation

An audit of the login and MFA surfaces across Hanzo IAM, `@hanzo/iam`, `@hanzo/ui`, the `hanzo.ai` portal, partner portals (`hanzoai/id`), console, desktop, mobile, and CLI identified five recurring defects that fragment user experience and strand multi-factor accounts:

1. **Dropped second factors on `NextMfa`**: Client factor filtering previously restricted usable factors to `['app', 'email', 'sms']` and dropped `email`/`sms` whenever `sent` was `false`. Because IAM pre-delivers at most one delivered factor at gate time, users enrolled with both `sms` and `email` (or `webauthn` passkeys) could not switch to or trigger their other enrolled factors.
2. **Hardcoded TOTP on federated MFA (`/login/mfa`)**: Both the `hanzo.ai/login/mfa` route and `hanzoai/id` (`Mfa.tsx`) hardcoded `app` (`MFA_TOTP`) because IAM had no non-destructive endpoint to inspect an active `__Host-hanzo_challenge` cookie and no on-demand OTP send endpoint for an active challenge. Users authenticating via Google or GitHub with `sms`, `email`, or `webauthn` MFA could not complete sign-in.
3. **Missing WebAuthn MFA assertion**: `hanzoai/iam` (`internal/oidc/webauthn.go`) implemented WebAuthn only as a primary passwordless ceremony (`KindAssert`), not as a second factor answering an active `KindMfa` or `KindFederation` challenge.
4. **Over-prominent recovery code prompt**: Displaying `"Use a recovery code"` at the same visual weight as primary factor switchers (or as the sole fallback) encouraged users to burn single-use emergency backup codes instead of switching to another enrolled factor.
5. **Stacked 2px `:focus-visible` outlines**: Global `:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }` rules stacked onto `SIGNIN_STYLE` (`box-shadow: 0 0 0 2px var(--ring)`) on `[data-signin]` inputs, producing harsh 2px double-halo borders instead of the intended 1px translucent hairline and soft diffused glow.

This standard resolves all five defects through one shared protocol and interaction contract across every surface.

## Specification

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are to be interpreted as in RFC 2119.

### 1. Unified Factor Model & Priority Order

#### 1.1 Canonical Factor Types

Hanzo IAM and all first-party clients MUST recognize the closed set of canonical second-factor types:

| Factor Type | Mechanism | Material / Proof | Delivery Required |
|---|---|---|---|
| `webauthn` | Passkey / hardware security key | Signed WebAuthn assertion with `UV=1` | No |
| `app` | Authenticator app (TOTP, RFC 6238) | 6-digit TOTP against stored `TotpSecret` | No |
| `sms` | SMS one-time passcode | Server-issued OTP verified via `otp.Consume` | Yes (`user.Phone`) |
| `email` | Email one-time passcode | Server-issued OTP verified via `otp.Consume` | Yes (`user.Email`) |

To prevent a single possession proof from satisfying both authentication steps, `Gate` MUST exclude whichever factor already satisfied step 1 (`verificationType`):

- Signing in with an `email` one-time code excludes `email`.
- Signing in with an `sms` one-time code excludes `sms`.
- Signing in with a `password`, a Web3 wallet signature, an external OIDC/OAuth federation provider, or a primary `webauthn` passkey assertion sets `verificationType = ""` and excludes no offered second factor (unless `webauthn` itself was the primary assertion, in which case `webauthn` SHOULD be excluded when other second factors are enrolled).

#### 1.2 Priority Ordering & Answerability Invariant

1. **Answerability**: A factor is *answerable* if and only if:
   - `webauthn`: the user holds at least one active `WebauthnCredential` row (`len(passkeys) > 0`).
   - `app`: `user.TotpSecret != ""`.
   - `sms`: `user.MfaPhoneEnabled` is `true`, `factor.Destination(user, "sms") != ""`, and `otp.DeliveryConfigured()` is `true`.
   - `email`: `user.MfaEmailEnabled` is `true`, `factor.Destination(user, "email") != ""`, and `otp.DeliveryConfigured()` is `true`.
2. **Preferred-first ordering**: The server's `allowList` and every client picker MUST place the account's preferred enabled factor (`isPreferred: true`) first, followed by all remaining enabled and answerable factors in canonical strength and UX order:
   1. `webauthn`
   2. `app`
   3. `sms`
   4. `email`
3. **No silent hiding of undelivered factors**: Clients MUST NOT filter out or hide enabled, answerable `sms` or `email` factors merely because no code was pre-delivered at gate time (`sent: false`). Any offered `sms` or `email` factor MUST remain selectable in the factor picker and trigger on-demand delivery via `POST /v1/iam/mfa/send` (§3.3).

#### 1.3 Gate Pre-Delivery Rule

At gate entry (`Gate` in `POST /v1/iam/login` and `federationChallenge` on external IdP callback):

- If the primary (first-ordered) offered factor is `webauthn` or `app`, IAM MUST NOT pre-send an SMS or email OTP during gate entry.
- If the primary offered factor is `sms` or `email`, IAM MUST pre-deliver the code to that single factor via `factor.Destination(user, target)` and mark only that factor `sent: true`.
- If delivery of a factor fails at gate time, IAM MUST drop that factor from `allow` and fall back to the next answerable factor, failing closed if no answerable factor remains (`nothingToAsk`).

### 2. Recovery Code Last-Resort Rule

#### 2.1 Visual Hierarchy & Collapsed Disclosure

1. Recovery codes (`recoveryCode`) MUST NOT be presented at the same visual weight as primary MFA factors (`webauthn`, `app`, `sms`, `email`) and MUST NOT appear as the sole secondary link when other enrolled factors exist.
2. All alternative enrolled factors returned by `NextMfa` or `GET /v1/iam/mfa/challenge` MUST be rendered ahead of recovery options.
3. Recovery code entry MUST sit behind a collapsed last-resort disclosure control (labelled `"More options"` or `"Can't verify?"`) positioned below all alternative enrolled factors.

#### 2.2 Single-Use Guidance & Consumption

1. Expanding the recovery disclosure MUST display clear single-use guidance stating that each recovery code can be used only once and is permanently invalidated upon verification.
2. Submitting a recovery code consumes it via `factor.UseRecovery(user, recoveryCode)` and persists the updated `RecoveryCodes` slice via `factor.Save` immediately so a recovery code can never be replayed.

### 3. API & Security Invariants

All MFA challenge endpoints live under `/v1/iam/*` per [HIP-0111](./hip-0111-iam-authentication-standard.md) and MUST accept same-origin JSON (`application/json`) with `credentials: include` for browser flows.

#### 3.1 `POST /v1/iam/login` -> `NextMfa`

When `Gate` holds a sign-in for a second factor, `POST /v1/iam/login` MUST:

1. Mint a single-use, 5-minute `LoginChallenge` (`KindMfa`) bound to `Subject = user.Owner + "/" + user.Name`, `Payload = verificationType`, and `Offered = offeredTypes(allow)` where `allow` is ordered preferred-first then canonical (`webauthn`, `app`, `sms`, `email`).
2. Write the opaque challenge ID into `__Host-hanzo_challenge` (`HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`, `MaxAge=300`).
3. Return HTTP `200` with `data: "NextMfa"` and `data2` (and `mfa`) carrying all offered `MfaProps` entries (`mfaType`, `enabled`, `isPreferred`, `mfaRememberInHours`, `sent`, `destinationHint`). Never mint an authorization code, token, session cookie, or device approval on `NextMfa`.

#### 3.2 `GET /v1/iam/mfa/challenge` (Non-Destructive Inspection)

`GET /v1/iam/mfa/challenge` MUST inspect the active `__Host-hanzo_challenge` cookie (or `challenge` query parameter for non-cookie SDK callers) **non-destructively**:

1. It MUST NOT mark `LoginChallenge.Used = true` or clear `__Host-hanzo_challenge`.
2. It MUST accept `KindMfa` and `KindFederation` challenges only; `KindRegister`, `KindAssert`, and `KindImpersonate` MUST be refused.
3. Missing, unknown, expired (`now > ExpireIn`), spent (`Used == true`), or wrong-kind challenges MUST collapse to the single opaque error `ErrChallenge` (`"the multi-factor session has expired"`).
4. On success, it returns the active factor list in §1.2 order:
   - `mfaType`: `"webauthn" | "app" | "sms" | "email"`
   - `isPreferred`: `bool`
   - `mfaRememberInHours`: `int`
   - `sent`: `bool` (whether an OTP was already issued for this channel during the active challenge)
   - `destinationHint`: masked destination string for `sms`/`email` (e.g., `a***@company.com`, `***-***-4567`), omitted for `app` and `webauthn`, and NEVER full unmasked email/phone PII or TOTP secrets.

#### 3.3 `POST /v1/iam/mfa/send` (On-Demand MFA Delivery)

`POST /v1/iam/mfa/send` triggers delivery of an offered `sms` or `email` factor for an active challenge:

1. Request body: `{ "mfaType": "sms" | "email", "challenge"?: "<id>" }`.
2. It MUST validate the active `__Host-hanzo_challenge` (`KindMfa` or `KindFederation`) non-destructively (not expired, not spent) and MUST enforce `offers(ch, f.MfaType)` and `factor.Delivered(f.MfaType)`.
3. Destination resolution MUST read `factor.Destination(user, f.MfaType)` exclusively from the challenge's server-side `Subject` user record. It MUST NOT accept, read, or trust any client-supplied email address or phone number.
4. Delivery MUST invoke `otp.Issue` and enforce the per-destination resend cooldown (`otp.ErrTooSoon`). On success, it marks that factor as `sent` and returns `{ status: "ok", data: { mfaType, sent: true, destinationHint, retryAfterSeconds } }`.

#### 3.4 WebAuthn / Passkey MFA Assertion Integration

When `webauthn` is in `ch.Offered` for an active `KindMfa` or `KindFederation` challenge:

1. **Begin (`GET /v1/iam/mfa/webauthn/begin` or challenge-scoped assertion begin)**: Non-destructively validates `__Host-hanzo_challenge` (`KindMfa` or `KindFederation`), verifies `offers(ch, "webauthn")`, loads credentials for `ch.Subject`, builds `rp.BeginLogin` with `UserVerification = required` and `RPID` pinned by `resolveIssuer(c.Host())`, and binds the WebAuthn session state to the active challenge without burning it prematurely.
2. **Finish (`POST /v1/iam/mfa/webauthn/finish` or unified finish)**: Validates the signed assertion (`rp.ValidateLogin`), verifies `cred.Flags.UserVerified == true` (`verified(cred)`), updates signature counter bookkeeping (`count`), atomically burns the parent `KindMfa` or `KindFederation` challenge via `TakeChallenge` (`GetForUpdate`), clears `__Host-hanzo_challenge`, optionally sets `__Host-hanzo_mfa_remember` (when `enableMfaRemember` is `true` for `KindMfa`), and completes `loginGrant` or `federationMint`.

#### 3.5 Atomic Burn, Opaque Refusal, & Remember-This-Browser Binding

1. **Atomic single-use burn**: `TakeChallenge` MUST read and flip `Used = false -> true` inside a `GetForUpdate` database transaction. Concurrent or replayed verification attempts against the same challenge MUST lose the row lock and fail with `ErrChallenge` (`"the multi-factor session has expired"`).
2. **Subject pinning**: Every verification (`proveFactor`, `finishMfa`, `federationMfaHandler`, `/v1/iam/mfa/send`, WebAuthn MFA finish) MUST resolve the target user exclusively from `ch.Subject`, never from request parameters.
3. **Remember-this-browser binding**: Checking `"Don't ask again on this browser"` MUST mint a 256-bit `crypto/rand` bearer token stored in `__Host-hanzo_mfa_remember` (`HttpOnly`, `Secure`, `SameSite=Lax`, `Path=/`), storing only its SHA-256 hex digest (`user.MfaRememberDigest`) and RFC3339 deadline (`user.MfaRememberDeadline = now + org.MfaRememberInHours`). Validation MUST check both `deadline.After(now)` and `subtle.ConstantTimeCompare` against the cookie's SHA-256 digest. Organizations with `MfaRememberInHours == 0` MUST keep the deadline expired and MUST NOT skip MFA.

### 4. Visual Focus & Interaction Standard

#### 4.1 `[data-signin]` Input Focus Standard

1. Every text, email, tel, password, and OTP `<input>` inside `[data-signin]` (covering `[data-signin-field]` and `input[data-slot="input"]`) MUST set `outline: none` on `:focus` and `:focus-visible` so host global `:focus-visible` rules (`outline: 2px solid ...`) never stack onto the field.
2. Focused `[data-signin]` inputs (`:not([aria-invalid="true"]):focus-visible` and `:focus` when keyboard-active) MUST render a single `1px` translucent hairline border combined with a soft diffused ambient glow using theme-aware `color-mix`:

```css
[data-signin] [data-signin-field]:focus-visible,
[data-signin] input[data-slot="input"]:not([data-slot="input-group"] *):not(#_):not([aria-invalid="true"]):focus-visible {
  outline: none;
  border-color: color-mix(in srgb, var(--foreground) 32%, transparent);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--foreground) 10%, transparent);
}
```

3. Invalid inputs (`aria-invalid="true"`) MUST retain destructive error border feedback (`var(--destructive)`) with `outline: none` and a matching translucent destructive glow.
4. Contrast across dark (`#000000` / `#0e0e0e`) and light (`#fafafa` / `#ffffff`) grounds MUST satisfy WCAG `>= 3:1` focus indicator visibility without rendering thick harsh `2px` solid white borders.

#### 4.2 OTP Input Normalization & Cooldown UX

1. All OTP inputs (`app`, `sms`, `email`, and step-1 email/SMS code sign-in) MUST strip whitespace and hyphens (`code.replace(/[\s-]+/g, '')`) before validation and submission so copy-pasted formatted codes (e.g. `123 456` or `123-456`) succeed cleanly.
2. OTP inputs MUST declare `autoComplete="one-time-code"` and `inputMode="numeric"`. Recovery code inputs MUST declare `autoComplete="off"` and `inputMode="text"`.
3. Delivered-factor screens (`sms`, `email`) MUST display `"Send code"` when `sent == false` and `"Resend code"` with a visible cooldown countdown (aligned with `otp.ErrTooSoon`) once sent.

### 5. Cross-Surface Parity & E2E Acceptance Gate

#### 5.1 Cross-Surface Conformance Matrix

Every Hanzo authentication surface MUST conform to one of two roles: **Canonical Issuer UI** (implements the full §§1–4 specification) or **Delegated PKCE/Device Client** (initiates OAuth/OIDC + PKCE `S256` or RFC 8628 device flow against the canonical issuer and inherits its MFA and focus guarantees):

| Surface / Repository | Role | Current Contract & Required Alignment |
|---|---|---|
| `hanzoai/iam` | Canonical Authorization Server | Add `webauthn` to `factor.Types` / `allowList`; sort preferred-first then canonical; add `GET /v1/iam/mfa/challenge`, `POST /v1/iam/mfa/send`, and WebAuthn MFA assertion endpoints; preserve `TakeChallenge` `GetForUpdate` and `__Host-hanzo_mfa_remember`. |
| `hanzo-js/iam` (`@hanzo/iam`) | Canonical JS/TS SDK | Preserve `isPreferred` and `destinationHint` on `Factor`; expose `inspectMfaChallenge()`, `sendMfaCode(mfaType)`, and WebAuthn MFA assertion helpers; support `webauthn` in `Answer`. |
| `hanzoai/ui` (`@hanzo/ui/auth`) | Shared Auth Styles & Embedded Card | Update `SIGNIN_STYLE` (`pkg/ui/src/auth/look.tsx`) to set `outline: none` on `:focus-visible` inputs and use `1px` translucent hairline + `color-mix` glow; normalize OTP codes in `SignIn.tsx`; keep `SecondFactor` delegation to issuer. |
| `hanzo.ai/login`, `/login/mfa`, `/login/oauth/device` | Canonical Web Portal | Replace `usableFactors` drop-undelivered filter with preferred-first + canonical ordering; hydrate `MfaPage` via `GET /v1/iam/mfa/challenge`; add `webauthn` assertion, on-demand `POST /v1/iam/mfa/send` + cooldown, OTP normalization, and collapsed `"More options"` recovery disclosure; eliminate `:focus-visible` 2px outline stacking. |
| `hanzoai/id` (`lux.id`, `zoolabs.id`, `pars.id`, `osage.id`, `id.adnexus.dev`, `id.bootno.de`) | Partner Brand ID Portals | Replace hardcoded `MFA_TOTP` in `Mfa.tsx` and single-factor `mfaTypes?.[0]` in `Login.tsx` with `GET /v1/iam/mfa/challenge`, factor switcher, `POST /v1/iam/mfa/send`, `webauthn` MFA, collapsed recovery disclosure, and aligned input focus indicator (`hanzo.id` redirects to `https://hanzo.ai` per HIP-0111 §10). |
| `platform.hanzo.ai` | Delegated Embedded + Issuer Fallback | Renders `@hanzo/ui/auth` `SignIn` (`SecondFactor` redirects to `hanzo.ai/login`); inherits updated `SIGNIN_STYLE` focus rules without global 2px `:focus-visible` override on `[data-signin]` inputs. |
| `hanzo.ai` Homepage Auth Card | Pre-Auth Entry Redirect | Redirects directly to `https://hanzo.ai/login` with `login_hint` / `provider` / `provider_hint`; handles no credentials or MFA locally. |
| Hanzo Desktop (Tauri) | Native System Browser PKCE | Frameless compact `Welcome` window opens system browser to `hanzo.ai/login` with RFC 8252 loopback (`127.0.0.1:<port>/callback`) + PKCE `S256`; inherits all MFA and focus rules on `hanzo.ai/login`. |
| Hanzo Mobile (iOS / Android) | Native Auth Session PKCE | Uses `ASWebAuthenticationSession` / Custom Tabs (`openAuthSessionAsync`) targeting `hanzo.ai/login` (or brand issuer) with PKCE `S256`; inherits all MFA and focus rules. |
| `hanzoai/cli` (`hanzo auth login`) | Loopback PKCE + RFC 8628 Device | Interactive terminal uses loopback PKCE `S256`; headless/SSH/CI uses `POST /v1/iam/oauth/device` approved on `hanzo.ai/login/oauth/device`; all MFA completes on `hanzo.ai`. |

#### 5.2 Mandatory Playwright E2E Acceptance Gate

Changes touching any Canonical Issuer UI or IAM MFA endpoint MUST pass an automated Playwright E2E suite covering all of the following scenarios before merge:

1. **Preferred & canonical factor ordering**: Account with `webauthn` + `app` + `sms` + `email` renders the preferred factor active first and lists remaining answerable factors in canonical order (`webauthn`, `app`, `sms`, `email`), excluding any factor used as step 1 (`verificationType`).
2. **On-demand OTP delivery & cooldown**: Selecting a non-pre-sent `sms` or `email` factor displays the masked `destinationHint`, sends via `POST /v1/iam/mfa/send`, enforces cooldown on rapid re-requests, and verifies the delivered code.
3. **Federated `/login/mfa` hydration & reload resilience**: External OIDC callback redirecting to `/login/mfa` hydrates factor options from `GET /v1/iam/mfa/challenge`; reloading `/login/mfa` does not burn the challenge and preserves factor selection.
4. **WebAuthn second-factor assertion**: Virtual WebAuthn authenticator (`CDP WebAuthn.addVirtualAuthenticator`) completes MFA on both `KindMfa` and `KindFederation`.
5. **Recovery code collapsed disclosure**: Recovery code input is hidden behind `"More options"` / `"Can't verify?"` on initial render, reveals single-use guidance when expanded, succeeds once, and rejects replay.
6. **OTP normalization & attributes**: Entering `"123 456"` or `"123-456"` submits `"123456"` and asserts `autocomplete="one-time-code"` and `inputmode="numeric"`.
7. **Focus indicator verification (dark & light themes)**: Focusing `[data-signin]` inputs via keyboard (`Tab`) in both dark and light modes asserts `getComputedStyle(el).outlineStyle === 'none'` (or `outlineWidth === '0px'`), `borderWidth === '1px'`, presence of soft `boxShadow`, and `>= 3:1` indicator contrast.
8. **Single-use challenge & remember cookie**: Concurrent or replayed challenge submission fails with `ErrChallenge` (`"the multi-factor session has expired"`), and `__Host-hanzo_mfa_remember` skips MFA only when `org.MfaRememberInHours > 0` and cookie digest matches.

## Rationale

- **Non-destructive `GET /v1/iam/mfa/challenge` + `POST /v1/iam/mfa/send` instead of pre-delivering all channels**: Pre-sending both SMS and email OTPs at every login would incur unnecessary SMS costs, leak login-attempt notifications across channels the user did not choose, and risk exhausting OTP cooldowns. Inspecting the challenge non-destructively and sending on demand keeps the cost and notification footprint minimal while guaranteeing every enrolled factor remains reachable.
- **Server-resolved `factor.Destination` on `/v1/iam/mfa/send`**: Resolving the phone/email destination strictly from the challenge's pinned `Subject` eliminates any possibility of an attacker who holds a step-1 password redirecting a second-factor OTP to an attacker-controlled address.
- **Collapsing recovery codes rather than removing them**: Users who lose their authenticator or device still need recovery access, but hiding recovery behind a secondary disclosure prevents accidental consumption of finite 8-code recovery budgets when another enrolled factor (`sms`, `email`, `app`, `webauthn`) is immediately available.
- **Removing `:focus-visible` outline stacking inside `[data-signin]`**: Setting `outline: none` locally inside `[data-signin]` alongside a `1px` `color-mix` hairline and `3px` diffused glow preserves WCAG 2.4.13 focus visibility across dark and light surfaces without fighting global `:focus-visible` utility rules elsewhere in host applications.

## Security Considerations

- **Destination injection prevention**: `POST /v1/iam/mfa/send` MUST ignore any destination fields in the request body and read `factor.Destination(user, mfaType)` exclusively from `ch.Subject`.
- **Challenge replay & TOCTOU prevention**: Only the verification finish handlers (`finishMfa`, `federationMfaHandler`, WebAuthn MFA finish) may burn a challenge via `TakeChallenge` inside a `GetForUpdate` transaction. Inspection (`GET /v1/iam/mfa/challenge`) and send (`POST /v1/iam/mfa/send`) are non-destructive and MUST reject expired or already-used challenges with the identical opaque `ErrChallenge` message to prevent challenge-state enumeration.
- **Cross-ceremony isolation**: `KindMfa`, `KindFederation`, `KindRegister`, `KindAssert`, and `KindImpersonate` are strictly disjoint challenge kinds. WebAuthn MFA assertion MUST NOT accept a `KindRegister` or `KindAssert` challenge, and `/v1/iam/mfa/challenge` and `/v1/iam/mfa/send` MUST reject non-MFA kinds.
- **PII minimization**: `GET /v1/iam/mfa/challenge` returns only masked `destinationHint` strings and MUST NEVER return full phone numbers, full email addresses, `TotpSecret`, or `RecoveryCodes`.
- **Cookie hardening**: `__Host-hanzo_challenge` and `__Host-hanzo_mfa_remember` MUST carry the `__Host-` prefix with `HttpOnly`, `Secure`, `SameSite=Lax`, and `Path=/`, preventing subdomain cookie tossing and script exfiltration.
- **OTP & recovery brute-force bounds**: `otp.Issue` enforces resend cooldown (`otp.ErrTooSoon`), `otp.Consume` burns the OTP after missed attempts, and `factor.UseRecovery` deletes each recovery code on consumption.

## References

- [HIP-0111: Hanzo IAM Authentication Standard](./hip-0111-iam-authentication-standard.md)
- [HIP-0449: hanzo-login](./hip-0449-hanzo-login.md)
- [HIP-1452: Hanzo Approvals — Application Standard](./hip-1452-hanzo-approvals.md)
- [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238) — TOTP: Time-Based One-Time Password Algorithm
- [RFC 7636](https://datatracker.ietf.org/doc/html/rfc7636) — Proof Key for Code Exchange (PKCE)
- [RFC 8252](https://datatracker.ietf.org/doc/html/rfc8252) — OAuth 2.0 for Native Apps
- [RFC 8628](https://datatracker.ietf.org/doc/html/rfc8628) — OAuth 2.0 Device Authorization Grant
- [W3C WebAuthn Level 2](https://www.w3.org/TR/webauthn-2/) — Web Authentication API

## Copyright

Released under CC0 1.0 Universal Public Domain Dedication.
