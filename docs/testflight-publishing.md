# TestFlight publishing — verified workflow

> **Update: App Store submission now proceeds under a different identity.**
> As of this revision, the app builds and submits under bundle ID
> `com.yaoxiao.ash` and team `V9Q67SYWWQ` (Yao Xiao) — **not**
> `com.yunxiang.ash` / `DJD849Y8Q6` referenced throughout the walkthrough
> below. That walkthrough is kept as-is for historical provenance (it was
> captured 2026-05-18 and verified end-to-end under the other team), but
> every *actionable* value a reader would copy-paste — the App ID, the App
> Store Connect record fields, and the `TEAM_ID=` / `SIGNING_IDENTITY=`
> env vars in the framework-fix step — has been updated below to the
> current identity so following this runbook today does not paste the
> wrong bundle ID or team. Because the bundle ID changed, this is a
> **brand-new App Store Connect app record**; the existing TestFlight app
> under `com.yunxiang.ash` and its testers do not carry over.

Step-by-step for shipping a new build of `com.yaoxiao.ash` to TestFlight.
Originally captured 2026-05-18 after walking through it end-to-end on a
fresh Apple Distribution cert under team `DJD849Y8Q6` (Yunxiang Yan);
updated for team `V9Q67SYWWQ` (Yao Xiao), which now owns the App Store
submission.

The other developer (Yunxiang Yan, team `DJD849Y8Q6`) has a parallel
setup under the original bundle ID; the framework fix script supports
both via env-var overrides.

---

## One-time setup (per publisher)

Skip this section if you've already shipped a TestFlight build from
this Mac under your team.

### 1. Apple Developer Program

Active membership required (currently $99/yr). Verify at
<https://developer.apple.com/account>.

### 2. App ID registered

<https://developer.apple.com/account/resources/identifiers/list> →
look for `com.yaoxiao.ash` (was `com.yunxiang.ash` under the other
developer's team). If absent, create it: **+ → App IDs →
App → Explicit**. Enable these capabilities (without them, vision
inference SIGKILLs silently mid-`engine_create` from iOS Jetsam):

- Extended Virtual Addressing
- Increased Memory Limit

`Increased Debugging Memory Limit` is **not** required for release
builds and App Store rejects it (collaborator's commit `8d79ad2`
stripped it from `ios/Runner/Runner.entitlements` for that reason).

### 3. Apple Distribution certificate

Xcode → Settings → Accounts → select your Apple ID → Manage Certificates
→ **+ → Apple Distribution**. Verify with:

```bash
security find-identity -p codesigning -v
```

You should see `Apple Distribution: <Your Name> (<TEAM_ID>)`.

### 4. App Store Connect record

<https://appstoreconnect.apple.com/apps> → **+ → New App**:

| Field | Value |
|-------|-------|
| Platforms | iOS only |
| Name | Ash: Survival AI |
| Primary Language | English (U.S.) |
| Bundle ID | `com.yaoxiao.ash` (must appear in dropdown — depends on step 2) |
| SKU | `ash-001` (any unique string) |
| User Access | Full Access |

If the bundle ID doesn't appear: either the App ID isn't registered
under your team, or it's registered under a different team (bundle
IDs are globally unique — only one team can own each).

### 5. Xcode auto-managed signing

`ios/Runner.xcworkspace` → Runner target → Signing & Capabilities →
**Automatically manage signing** checked, Team set to your team.
Xcode generates the App Store distribution profile on first archive.
You may see "Signing Certificate: Apple Development" under the All tab
— Xcode swaps to Apple Distribution for Release archives automatically.

### 6. Keychain ACL (avoids prompt spam during build)

The fresh Apple Distribution key's ACL doesn't trust `codesign` by
default. A full build invokes `codesign` 20+ times — without
intervention you get a password prompt for each one. Two options:

- **Click "Always Allow"** on the very first prompt during a build.
  ACL persists.
- Or run interactively (one prompt total, then permanent):

  ```bash
  security set-key-partition-list \
    -S apple-tool:,apple:,codesign: \
    -s -k '' ~/Library/Keychains/login.keychain-db
  ```

---

## Per-build process

### F. Bump build number

`pubspec.yaml` `version: x.y.z+N` → bump `N`. Each TestFlight upload
needs a unique build number; Apple rejects duplicates.

### G. Build the IPA

```bash
flutter build ipa --release --export-method=app-store
```

Output: `build/ios/ipa/ash.ipa` (~140 MB), `build/ios/archive/Runner.xcarchive`,
`build/ios/ipa/ExportOptions.plist`. Takes ~10 minutes total
(archive ~50 s, IPA export ~9 min — most of that is dSYM packaging).

### H. Preflight: framework `MinimumOSVersion`

Flutter's native-assets pipeline writes a hardcoded `MinimumOSVersion`
of 13.0 into every framework `Info.plist` it generates
(`flutter_tools/.../native_assets/ios/native_assets.dart`:
`const targetIOSVersion = 13`). The prebuilt dylibs that arrive via
`flutter_gemma` / LiteRT were compiled against a higher
`LC_BUILD_VERSION minos` — currently 16.0 (`StreamProxy`,
`GemmaModelConstraintProvider`) and 14.0 (`LiteRtMetalAccelerator`) —
so their wrappers under-declare what the binary needs and App Store
Connect rejects the upload with error 90208: *"does not support the
minimum OS Version specified in the Info.plist"*.

**This is now fixed automatically during the build.** The `Fix
Framework MinimumOSVersion` build phase (last phase of the `Runner`
target) raises each framework's declared minimum to its binary's real
`minos` and re-signs that framework; Xcode then signs `Runner.app`
normally, so entitlements and the `CodeResources` seal stay intact.
Nothing to run by hand, and it covers any new native-asset framework
a future dependency adds.

Verify before every upload anyway — it takes seconds and `altool
--validate-app` does *not* catch this class of error:

```bash
./ios/fix_framework_min_os.sh --check build/ios/ipa/ash.ipa
```

Expect `PASS: every framework's MinimumOSVersion covers its binary.`
The same script accepts a `.app` or `.xcarchive` path.

If it ever reports `FAIL`, the build phase did not run (check the
Xcode build log for the phase name) — do not hand-patch and re-sign
the exported IPA. Re-signing `Runner.app` outside Xcode with
`codesign --force` and no `--entitlements` silently drops every
entitlement, including `com.apple.developer.kernel.extended-virtual-addressing`
and `increased-memory-limit` that on-device Gemma needs. That is why
the old `ios/fix_framework_plists.sh` was removed.

### J. Upload

Three methods, simplest first:

**Transporter** (recommended):

1. Open Transporter (Mac App Store, free).
2. Drag `build/ios/ipa/ash.ipa` into the window.
3. Click Deliver.

If you see *"Could not create a temporary .itmsp package … No
suitable application records were found"*: the App Store Connect
record (one-time-setup step 4) doesn't exist yet, or you're signed
into Transporter with an Apple ID that doesn't have access to that
team's apps. The Apple ID in Transporter's top-right must match a
user with access to the team that owns `com.yaoxiao.ash`.

**Xcode Organizer**: Window → Organizer → Archives → select today's
build → Distribute App → App Store Connect → Upload. Walks through
Export Compliance ("Does your app use encryption?" → No, only standard
Apple APIs for HTTPS).

**`xcrun altool`** (verified 2026-09-29 for build 11): the only
scriptable path, and the only one that gives you a Delivery UUID to check
afterwards. Needs an App Store Connect API key — a `.p8` named
`AuthKey_<KeyID>.p8` in `~/.appstoreconnect/private_keys/`, plus the Key ID and
the team's Issuer ID (a UUID) from App Store Connect → Users and Access →
Integrations. Do not infer the Key ID from the `.p8` filename; read it off that
page.

```bash
xcrun altool --validate-app --type ios -f build/ios/ipa/ash.ipa \
  --apiKey <KeyID> --apiIssuer <IssuerUUID>
xcrun altool --upload-app --type ios -f build/ios/ipa/ash.ipa \
  --apiKey <KeyID> --apiIssuer <IssuerUUID>
```

`--apiKey` takes the bare Key ID, never a path. **Record the Delivery UUID it
prints** — it is the only handle on the outcome.

### K. Confirm Apple accepted it — don't wait for the email

`UPLOAD SUCCEEDED with no errors` means only that the bytes transferred.
Acceptance is decided server-side afterwards. Build 9 printed exactly that line
and was then rejected for ITMS-90208; `--validate-app` had also passed it.

Query the delivery instead of refreshing the page or waiting for mail:

```
GET https://api.appstoreconnect.apple.com/v1/buildUploads/<DeliveryUUID>
```

with a bearer ES256 JWT (`iss` = Issuer ID, `aud` = `appstoreconnect-v1`, `kid`
= Key ID, signed with the `.p8`). The response's `attributes.state` is an object
holding both the verdict and the messages:

```json
{"state": "FAILED", "errors": [{"code": "90208", "description": "..."}], "warnings": []}
```

`PROCESSING` → poll; `COMPLETE` with an empty `errors` array → accepted. This
endpoint is absent from Apple's public API reference; it appears in altool's own
logs under `~/Library/Logs/ContentDelivery/com.apple.itunes.altool/`, which also
record each past delivery's UUID and outcome.

Then cross-check that the build registered:

```
GET https://api.appstoreconnect.apple.com/v1/builds?filter[app]=6770304933
```

A build that fails processing never appears here at all.

Apple processes the build in 5-30 min. Email arrives when ready.
While waiting:

- The build appears in App Store Connect → app → TestFlight tab,
  initially with status "Processing".
- Once processed, status becomes "Missing Compliance" until you answer
  the encryption question (one-tap in the TestFlight UI).

### L. Configure TestFlight (first build only)

App Store Connect → app → TestFlight tab:

1. **Test Information** (left sidebar) — required before any tester
   can install:
   - Beta App Description (one sentence is fine)
   - Feedback Email (yours)
   - Contact info (name + email, marketing/privacy URLs optional)
   - **Required Gemma attribution** (per Google's variant guidelines):
     include this line in the Beta App Description:
     > Uses a specialized Gemma model for AI-powered features.
     > Gemma is a trademark of Google LLC.

2. **Internal Testing** group:
   - "+" → name it (e.g. "Self test").
   - Add testers via Apple ID. Internal testers must be App Store
     Connect users in your team — invite them via Users and Access
     first if they're not yet in the team.
   - Internal testers do **not** need Beta App Review and can install
     immediately once the build finishes processing.

3. **External Testing** (only if you want external testers, up to 10k):
   - Requires Beta App Review (~1-2 days).
   - Needs a complete Test Information panel including beta review
     info (demo account if applicable, beta what's-new notes).

### M. Install on iPhone

1. Tester gets an email + push notification.
2. Open the invite on the iPhone → "View in TestFlight" → opens the
   TestFlight app.
3. Tap **Install**. The 140 MB IPA downloads.
4. First launch: the app downloads the Gemma `.litertlm` from
   HuggingFace (~1.4 GB for E2B, ~3.7 GB for E4B). Tester needs Wi-Fi.

---

## Gotchas hit during the first run

These are noted in case they recur on future builds.

1. **`Apple Distribution` cert was missing from this Mac initially.**
   Sideload-only setups have just an Apple Development cert. The fix
   is one-time-setup step 3. Symptom before fix: `flutter build ipa`
   succeeds but Transporter rejects with signing errors.

2. **App Store Connect record didn't exist.** Symptom: Transporter
   says "No suitable application records were found" at the upload
   step. Fix: one-time-setup step 4. The record creation requires
   the App ID to already exist under your team in the developer
   portal (step 2).

3. **Framework Info.plist / binary `minos` mismatch.** Symptom:
   `xcrun altool` or Transporter upload succeeds but Apple's
   post-upload validation rejects with error 90208 listing the
   `LiteRtMetalAccelerator` / `StreamProxy` /
   `GemmaModelConstraintProvider` frameworks. Fixed automatically by
   the `Fix Framework MinimumOSVersion` build phase; verify with
   step H before each upload.

4. **Codesign password-prompt spam.** Symptom: building triggers
   20+ password prompts for the Apple Distribution key. Fix: one-time-setup step 6 (keychain ACL),
   or click "Always Allow" on the first prompt.

5. **"Increased Debugging Memory Limit" entitlement rejected.**
   Symptom: ASC rejects upload citing entitlement not allowed for
   App Store builds. Fix: collaborator's commit `8d79ad2` already
   stripped this from `ios/Runner/Runner.entitlements`. Don't add
   it back if you ever edit that file — it's debug-only.

6. **Generated Swift package stuck at iOS 13.0.** Symptom: an
   otherwise unchanged project suddenly fails to archive with
   *"The package product 'background-downloader' requires minimum
   platform version 14.0 for the iOS platform, but this target
   supports 13.0"*. Flutter writes
   `FlutterGeneratedPluginSwiftPackage/Package.swift` with a hardcoded
   `.iOS("13.0")` (`flutter_tools/lib/src/darwin/darwin.dart`,
   `deploymentTarget()`) and raises it to the project's
   `IPHONEOS_DEPLOYMENT_TARGET` only when it can read the Xcode build
   settings first (`lib/src/ios/mac.dart` — `buildSettingsForBuildInfo`
   falls back to an empty map and the patch is then skipped). A full
   disk is one way to make that read fail. Xcode parses the package
   graph before any build phase *or scheme pre-action* runs, so nothing
   inside the build can repair it — a pre-action does execute first and
   still does not help, because the graph is already loaded. Fixed for
   good in `pubspec.yaml`:

   ```yaml
   flutter:
     config:
       enable-swift-package-manager: false
   ```

   All plugins then resolve through CocoaPods, which honours the
   Podfile's `platform :ios, '16.0'`, and the generated manifest is
   emitted with an empty dependency list so its 13.0 can no longer
   conflict with anything. Five of our plugins never supported Swift
   Package Manager anyway.

7. **App name "Ash" was taken on the App Store.** Solved by using
   `Ash: Survival AI` as the App Store listing name; the on-device
   home-screen icon stays as just "Ash" (`CFBundleDisplayName` in
   `ios/Runner/Info.plist`). Apple allows them to differ.

---

## Quick reference: full clean-build command sequence

After all one-time setup is in place:

```bash
# 1. Bump build number in pubspec.yaml manually first

# 2. Build
flutter build ipa --release --export-method=app-store

# 3. Preflight (framework MinimumOSVersion is fixed during the build;
#    this just confirms it)
./ios/fix_framework_min_os.sh --check build/ios/ipa/ash.ipa

# 4. Upload — drag build/ios/ipa/ash.ipa into Transporter

# 5. Wait for "Build processed" email, then add to a TestFlight
#    internal test group via App Store Connect.
```

Total wall-clock from `flutter build ipa` to "Install" on phone:
roughly 25-50 minutes on a fast Mac and good network.
