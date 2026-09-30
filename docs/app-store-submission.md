# App Store Connect submission copy — Ash

This is the copy-paste source for App Store Connect. Every field below has
been length-checked against Apple's limits with `wc -c` (Step 2) — do not
retype these strings by hand into ASC; copy them directly to avoid
reintroducing a length or formatting error.

Version under submission: **1.5.0 (build 12)**, minimum iOS 16, **iPhone only**.

> **Device family: iPhone only (`TARGETED_DEVICE_FAMILY = 1`).** The
> `flutter create` default was `"1,2"` (iPhone + iPad), which makes App Store
> Connect block submission with "You must upload a screenshot for 13-inch iPad
> displays." Ash's layout has never been tested at iPad size, so 1.5.0 ships
> iPhone-only and the iPad screenshot slot disappears. iPad users can still
> install it and run it in iPhone compatibility mode. To add native iPad
> support later, set the three `TARGETED_DEVICE_FAMILY` entries in
> `ios/Runner.xcodeproj/project.pbxproj` back to `"1,2"`, verify the layout on
> the `iPad Pro 13-inch (M5)` simulator, and capture 13-inch screenshots at
> 2064 x 2752 per `docs/app-store-screenshots.md`.

> **Correction (this revision): new App Store Connect record, new team.**
> An earlier draft of this document assumed bundle ID `com.yunxiang.ash`,
> team `DJD849Y8Q6` (Yunxiang Yan), and minimum iOS 17 — all three were
> wrong, taken from an older runbook and a README badge rather than the
> Xcode project. The actual values, verified in
> `ios/Runner.xcodeproj/project.pbxproj`, are:
>
> - Bundle ID: **`com.yaoxiao.ash`**
> - Development team: **`V9Q67SYWWQ`** (Yao Xiao)
> - Minimum iOS: **16.0**
>
> Because the bundle ID differs from the one used for the existing
> TestFlight build (`com.yunxiang.ash`), this submission requires a
> **brand-new App Store Connect app record** under team `V9Q67SYWWQ`. The
> existing TestFlight app and its public invite link
> (<https://testflight.apple.com/join/z5vsJM8A>) belong to the other bundle
> ID — its testers do **not** carry over and must be re-invited under the
> new app record.

> **PREREQUISITE — DONE, verified live:** the Privacy Policy URL below
> points at the shared org repo, `Ash-Survival-AI/Ash`, not a personal
> namespace. The old host (`raccoononion.github.io`) is dead — a personal
> GitHub Pages custom domain on a collaborator's account captures the
> entire `raccoononion.github.io` namespace and 301-redirects it to a page
> that 404s, and that could not be fixed by enabling Pages on the old
> repo. Instead:
>
> 1. `Ash-Survival-AI/Ash` has **Settings → Pages → Source: Deploy from a
>    branch, Branch: `main`, folder `/docs`** enabled.
> 2. `docs/privacy-policy.html` is present on that repo's `main` branch.
> 3. The live URL has been verified and returns a bare `200`:
>    ```
>    curl -sIL https://ash-survival-ai.github.io/Ash/privacy-policy.html | grep -i '^HTTP'
>    ```
>    Re-run this command before every submission as a re-check — it must
>    keep returning a bare `200` with **no** `301` hop. Note the capital
>    `A` in `/Ash/` — GitHub Pages project-site paths are case-sensitive,
>    and `/ash/` (lowercase) 404s.

---

## App Information

| Field | Value |
|---|---|
| Name | `Ash: Local Survival AI` |
| Subtitle | `Offline AI survival guide` |
| Primary category | `Reference` |
| Secondary category | `Utilities` |
| Privacy Policy URL | `https://ash-survival-ai.github.io/Ash/privacy-policy.html` |
| Support URL | `https://github.com/Ash-Survival-AI/Ash/issues` |
| Marketing URL | `https://github.com/Ash-Survival-AI/Ash` |

Note: the on-device app icon / home screen name (`CFBundleDisplayName`) stays
`Ash` — that is a separate field from the App Store listing `Name` above and
must **not** be changed to match it.

> **NOTE — set the ASC Version field to `1.5.0`.** App Store Connect
> defaults a brand-new app record's Version field to `1.0`. This build's
> `CFBundleShortVersionString` is `1.5.0` (see the header above); if the
> ASC Version field is left at `1.0` it will not match the uploaded
> build's version string, and the build becomes unselectable in the
> version's "Build" picker. Set App Information → the version selector
> (or the version page's Version field) to `1.5.0` before selecting the
> build.

---

## Description

Paste the entire block below as-is into the ASC Description field. Each
paragraph is a single unwrapped line; the blank lines are the paragraph
breaks App Store Connect honors. Length verified in Step 2: **2,417
bytes / 2,399 characters, well under the 4,000-character limit.**

```
Ash is an offline survival assistant that runs its AI model entirely on your iPhone. Ask a question by typing, speaking, or pointing your camera at something, and Ash answers using 56 built-in emergency-response knowledge packs covering first aid, severe bleeding, CPR, hypothermia, flash floods, and dozens of other field situations — with inline citations you can tap to read the exact source passage.

Once the model is downloaded, Ash needs no signal for typed or camera questions. Turn on Airplane Mode and it keeps working: no cell service, no Wi-Fi, no cloud calls for chat, image, or knowledge-pack lookups. Voice is the one exception — Apple's Speech Recognition may need network access to transcribe speech if you haven't downloaded an on-device language pack, so type or use the camera to test fully offline. This makes it a genuinely useful companion in the backcountry, during a power outage, or anywhere else connectivity can't be assumed. Note: Ash does require an internet connection once, on first launch, to download its AI model — see below.

Three ways to ask:
- Type — full chat with markdown formatting and tappable citations.
- Camera — point at a plant, an animal track, a medication label, or a wound, and ask what you're looking at.
- Voice — hold to talk in the composer, or open Live Voice Mode for a full hands-free, spoken back-and-forth.

On first launch, Ash downloads its AI model — about 1.4 GB for the recommended default (Gemma 4 E2B), or about 3.7 GB if you choose the larger, higher-quality E4B variant — over Wi-Fi. This takes roughly 10-15 minutes on a typical home connection and only happens once. A progress screen shows you exactly how it's going.

Text, image, and chat processing all happen on the model running on your device — your conversations, photos, and questions are never sent to us, and there are no accounts, no logins, and no analytics. Voice input uses Apple's Speech Recognition to turn what you say into text; depending on your device and language settings, Apple may process some of that speech on Apple's own servers under Apple's privacy policy, but Ash itself never receives or stores your audio.

Ash is not a substitute for professional medical care or emergency services. In a life-threatening emergency, contact local emergency services.

Uses a specialized Gemma model for AI-powered features. Gemma is a trademark of Google LLC.
```

---

## Keywords

```
survival,offline,first aid,wilderness,emergency,AI,assistant,preparedness,camping,no signal
```

Length: **91 / 100** characters (verified with `wc -c`, see Step 2 below).

---

## Promotional Text

```
Offline survival AI: first-aid guidance, ID, and voice chat. AI runs on-device. First launch needs Wi-Fi for a ~1.4 GB model. Not a substitute for emergency services.
```

Length: **166 / 170** characters (verified with `wc -c`, see Step 2 below). The
on-device claim attaches to the AI, not to voice — voice transcription can
route through Apple's servers (see the App Privacy section below and
`lib/services/apple_voice_service.dart`), so it can't share the "all
on-device" claim.

---

## What's New (version 1.5.0)

Paste as-is. Length verified in Step 2: **572 bytes / 572 characters.**

```
Ash's first App Store release.

- Offline, on-device survival assistant: type, speak, or use the camera to ask questions and get answers grounded in 56 built-in emergency-response knowledge packs, with tappable citations.
- Live Voice Mode for full hands-free conversations.
- A safety disclaimer is now shown on first launch and stays available in Settings under "Safety & limitations."
- Corrected the microphone permission description for accuracy.
- Privacy policy published; no accounts, no analytics, no data leaves your device except the one-time AI model download.
```

---

## App Review Notes

Paste as-is. Length verified in Step 2: **2,094 bytes / 2,086 characters**
(there is no published ASC character limit on this field, but it is well
under the 4,000-character Description/What's-New cap for reference).

```
Ash runs its AI model entirely on-device. On first launch the app downloads the model from Hugging Face — approximately 1.4 GB for the default "Gemma 4 E2B" variant (about 3.7 GB if the larger "E4B" variant is selected instead). On a fast Wi-Fi connection the E2B download takes roughly 10-15 minutes, and the app shows a progress screen with a live ETA throughout. PLEASE USE WI-FI AND ALLOW THE DOWNLOAD TO FINISH BEFORE TESTING — on a throttled or cellular connection this can take much longer, and an incomplete download is not a malfunction. The app is fully functional offline afterwards; you can enable Airplane Mode after the download completes to verify no network calls are made for chat, camera, or knowledge-pack features.

No account or login is required. There is no demo account to provide because the app has no accounts, no sign-in, and no server-side backend at all — all AI inference and data storage happen locally on the device.

Camera, microphone, photo library, and speech recognition permissions are all optional. The app is fully usable by typing alone; each permission is requested only at the point of use (e.g., tapping the camera button), never up front.

A safety disclaimer is presented on first launch and must be acknowledged before the app can be used. It remains available afterwards in Settings under "Safety & limitations." Settings also has a "Privacy policy" row that opens our privacy policy in the browser; there is no separate in-app privacy summary screen.

One accuracy note for the reviewer: voice input is transcribed using Apple's Speech Recognition framework. Depending on the reviewer's device and installed language packs, iOS may route some speech-to-text processing to Apple's own servers rather than performing it fully on-device — this is standard iOS behavior for the Speech framework, not something Ash controls or opts into. Ash itself never transmits audio, conversations, images, or any other user content to our own servers; the only outbound app traffic is the one-time model (and knowledge-pack) download from Hugging Face.
```

---

## App Privacy (nutrition label) answers

Answer: **Data Not Collected**, for every category in the questionnaire
(Contact Info, Health & Fitness, Financial Info, Location, Sensitive Info,
Contacts, User Content, Browsing History, Identifiers, Purchases, Usage
Data, Diagnostics, Other Data).

This is consistent with `docs/privacy-policy.html`, which states plainly:
"Ash has no accounts, no analytics, no crash reporting, no advertising
identifiers, and no server that receives your data."

Important distinctions to get right in the questionnaire:

- **Camera, microphone, photo library, and speech-recognition permissions
  are device *access*, not data *collection*.** The four
  `NS*UsageDescription` strings in `Info.plist` explain why the app asks
  for access at the OS level; none of that data is collected, retained, or
  transmitted by Ash to any server it controls, so it must not be declared
  as "collected" data in the nutrition label.
- **Voice audio is the one nuance.** `AppleVoiceService` sets
  `onDevice: false` for `speech_to_text` (see
  `lib/services/apple_voice_service.dart`), meaning iOS may route some
  speech-to-text processing through Apple's own servers when there is no
  downloaded on-device language pack for the user's locale. This is
  Apple's system-level Speech framework behavior, governed by Apple's own
  privacy policy — it is not Ash (the app or its developer) collecting or
  receiving that audio, and Ash never stores or has access to the raw
  recordings. It does not change the "Data Not Collected" answer for the
  app's own privacy label, but it is why the description and review notes
  above do not claim voice input is "fully on-device" — only the LLM
  inference genuinely is.
- If a future telemetry/analytics SDK is ever added, this entire section
  must be revisited before resubmission — the "Data Not Collected" answer
  is only true because no such SDK exists today.

---

## Age Rating answers

Expected relevant answer: **Medical/Treatment Information — Infrequent/Mild**
(the app provides first-aid and emergency-response guidance). All other
categories (violence, sexual content, gambling, alcohol/tobacco/drugs,
horror, profanity, unrestricted web access, etc.) should be answered "None."

This combination is expected to compute to an **age rating of 12+** on
Apple's current age-rating system. Record the rating App Store Connect
actually computes once the questionnaire is submitted, since Apple's rating
algorithm can change independently of this document:

- Computed rating: `______` *(fill in after submitting the questionnaire in ASC)*

---

## Export compliance

`ITSAppUsesNonExemptEncryption` is already set to `false` in
`ios/Runner/Info.plist` (verified directly in the repo — see Step 1 below),
so App Store Connect's export-compliance question is pre-answered: Ash uses
only standard iOS platform encryption (e.g., HTTPS for the one-time model
download) and qualifies for the exemption. If ASC still prompts for a
French encryption declaration on upload, the same exemption applies — no
additional CCATS/self-classification filing is needed for this app.

---

## Step 1: Facts gathered from the repo (ground truth)

Commands run and their real output — used throughout this document instead
of the plan's approximate figures:

```
$ grep -n "sizeGB\|displayName\|blurb" lib/services/llm_model.dart
displayName: 'Gemma 4 E2B',  sizeGB: 1.4,  blurb: 'Balanced quality and speed. Runs fully on-device with RAG.'
displayName: 'Gemma 4 E4B',  sizeGB: 3.7,  blurb: 'Higher quality reasoning. Best on iPhone 17 Pro+. Larger download.'
```

```
$ plutil -p ios/Runner/Info.plist | grep -i usage
"NSCameraUsageDescription" => "Ash needs camera access to identify plants, animals, and survival situations."
"NSMicrophoneUsageDescription" => "Ash uses the microphone to transcribe your voice questions into text."
"NSPhotoLibraryUsageDescription" => "Ash uses your photos to identify what you point it at — all processed on-device."
"NSSpeechRecognitionUsageDescription" => "Ash uses Apple Speech Recognition to convert your voice to text for the chat."
```

**Discrepancy vs. the task brief:** the brief's "Why" section and its
default review-note text assumed a **2.5 GB (E2B) / 5 GB (E4B)** model
download. The code (`lib/services/llm_model.dart`) and the README both say
**1.4 GB (E2B) / 3.7 GB (E4B)**. This document uses the code's real figures
throughout (description, review notes); the brief's numbers were not used
anywhere in the final copy.

Also note: the microphone usage string was corrected in a very recent
commit (`8f45114 fix(ios): correct inaccurate on-device claim in mic usage
description`) specifically because it previously overstated on-device
processing. This document's description and review notes were written to
be consistent with that correction — they explicitly call out that voice
transcription can involve Apple's servers, rather than claiming everything
is on-device.

---

## Step 2: Length verification (real `wc -c` / `wc -m` output)

`wc -c` counts bytes; `wc -m` counts characters. Apple's limits are in
characters, and several fields below contain em dashes (`—`, 3 bytes each
in UTF-8 but 1 character), so byte and character counts differ — both are
recorded where they diverge.

```
$ printf '%s' "Offline AI survival guide" | wc -c
      25
$ printf '%s' "Offline AI survival guide" | wc -m
      25
```
Subtitle: **25 / 30** characters — OK.

```
$ printf '%s' "survival,offline,first aid,wilderness,emergency,AI,assistant,preparedness,camping,no signal" | wc -c
      91
$ printf '%s' "survival,offline,first aid,wilderness,emergency,AI,assistant,preparedness,camping,no signal" | wc -m
      91
```
Keywords: **91 / 100** characters — OK.

```
$ printf '%s' "Offline survival AI: first-aid guidance, ID, and voice chat. AI runs on-device. First launch needs Wi-Fi for a ~1.4 GB model. Not a substitute for emergency services." | wc -c
     166
$ printf '%s' "Offline survival AI: first-aid guidance, ID, and voice chat. AI runs on-device. First launch needs Wi-Fi for a ~1.4 GB model. Not a substitute for emergency services." | wc -m
     166
```
Promotional text: **166 / 170** characters — OK. (No em dashes in this
string, so bytes and characters match.)

```
$ printf '%s' "$(cat description.txt)" | wc -c
    2417
$ printf '%s' "$(cat description.txt)" | wc -m
    2399
```
Description: **2,417 bytes / 2,399 characters, out of 4,000** — OK. The
18-byte gap over the character count comes from 9 em dashes in the flattened
text (each is 1 character but 3 bytes in UTF-8).

```
$ printf '%s' "$(cat whatsnew.txt)" | wc -c
     572
$ printf '%s' "$(cat whatsnew.txt)" | wc -m
     572
```
What's New: **572 / 4,000** characters — OK. No em dashes in this field, so
bytes and characters match.

```
$ printf '%s' "$(cat reviewnotes.txt)" | wc -c
    2094
$ printf '%s' "$(cat reviewnotes.txt)" | wc -m
    2086
```
App Review Notes: **2,094 bytes / 2,086 characters** — Apple publishes no
hard limit for this field, but it's recorded for completeness and is well
under the 4,000-character Description/What's-New cap. The 8-byte gap comes
from 4 em dashes.

All fields above were measured on the exact flattened strings that appear
in the fenced blocks in the sections above (not on earlier drafts, and not
on the hard-wrapped prose that preceded this revision). Two earlier
promotional-text drafts were measured, found to be 184 and 181 characters
(over the 170 limit), and rewritten until the 166-character version above
passed. No string in this revision needed rewriting to fit its limit — the
flattening (removing hard line-wraps) only ever *reduces* character count,
since it deletes the newline characters the wrapped versions contained.
