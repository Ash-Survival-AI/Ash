# App Review reply — Guideline 2.1 Information Needed (1.5.0, build 12)

Reply to Apple's "limited App Review history" information request for the
first submission of `com.yaoxiao.ash`. Paste **Part B** verbatim into both
places Apple asks for it:

1. The App Review message thread in App Store Connect, and
2. App Store Connect → App Review Information → **Notes** (replacing the
   current notes text, which does not cover Apple's six items).

Version under submission: **1.5.0 (build 12)**, minimum iOS 16, iPhone only
(`TARGETED_DEVICE_FAMILY = 1`). Facts below verified against
`pubspec.yaml`, `ios/Runner.xcodeproj/project.pbxproj`,
`lib/widgets/tab_bar.dart`, `lib/app.dart`, `lib/services/llm_model.dart`,
`lib/services/apple_voice_service.dart`, and `assets/rag/packs/` (56 files).

---

## Part A: screen-recording shot list

Apple requires the recording to **begin with launching the app** and show
the typical user flow, on a **physical device running the latest iOS**.

Record on an **iPhone 15 Pro or newer** (see the device caveat in Part B,
item 7). Use Control Center → Screen Recording.

| # | Shot | Why Apple needs it |
|---|---|---|
| 1 | Home screen, tap the Ash icon | "must begin with launching the app" |
| 2 | Onboarding carousel → Continue | first-launch flow |
| 3 | Safety disclaimer → Accept | shows the gate is acknowledged, not bypassable |
| 4 | Model pick screen (E2B selected) → start download | explains the one-time download |
| 5 | Download progress screen, then **cut or speed up**, with an on-screen note or narration: "download takes ~10-15 min on Wi-Fi, trimmed here" | reviewer must not read the wait as a hang |
| 6 | Chat tab → New conversation → type a question (e.g. "How do I stop severe bleeding?") → streamed answer → tap a `[1]` citation chip → Knowledge reader scrolls to the cited chunk | core feature + grounding |
| 7 | Composer camera button → allow camera → photograph something → ask about it | multimodal, and shows the permission prompt is at point of use |
| 8 | Composer hold-to-talk → allow mic + speech recognition → speak a question | voice input |
| 9 | Live Voice Mode → one spoken exchange with audio reply | headline feature |
| 10 | Knowledge tab → open a pack → "Ask Ash about this" | pinned-pack retrieval |
| 11 | Models tab → both variants listed, active one marked | model management |
| 12 | You tab → gear icon → Settings → "Safety & limitations" row, then "Privacy policy" row | matches Part B, item 3 |
| 13 | **Airplane Mode on** → ask another typed question → it still answers | proves the offline claim |

Do **not** record any account, purchase, or content-reporting flow — the app
has none, and Part B says so explicitly.

Upload as **unlisted** on YouTube (not Private — Private requires a signed-in
allowlisted Google account and the reviewer cannot open it). Verify the link
in a logged-out browser before sending.

---

## Part B: paste-ready reply


Thank you for the review. Ash is an offline, on-device survival reference app. It has no accounts, no backend of our own, no user-generated content, and no paid content of any kind. Below are all six requested items, plus two device notes.

1. SCREEN RECORDING

Screen recording captured on a physical iPhone 17 Pro running iOS 26.6:
https://youtu.be/PRXzrRnEqEI

The recording begins at the iOS Home screen, launches Ash by tapping its icon, and walks through the complete first-run flow (onboarding, the mandatory safety disclaimer, model selection and download) followed by the typical user flow: a typed question with tappable source citations, a camera question, a held-to-talk voice question, Live Voice Mode, the Knowledge library, the Models screen, and Settings.

The following flows are absent from the recording because the app does not contain them:
- Account registration, login, and account deletion: Ash has no accounts, no sign-in, and no user identity of any kind, so there is nothing to register, log into, or delete. All data stays in the app container and is removed when the app is deleted.
- User-generated content, reporting, and blocking: Ash has no social features, no sharing between users, no feeds, and no server, so there is no user-generated content to report or user to block. Conversations exist only on the user's own device and are visible only to that user.
- Accessing paid content or features: the app is entirely free. There are no In-App Purchases, subscriptions, tips, paywalls, advertising, or locked features.

1. PURPOSE AND TARGET AUDIENCE

Ash is an offline emergency-reference and survival assistant. It runs a small Gemma 4 language model entirely on the user's iPhone and answers questions grounded in 56 emergency-response knowledge packs bundled inside the app, covering first aid, severe bleeding, CPR, hypothermia, flash floods, wildfire, and dozens of other field situations. Each answer carries inline citations the user can tap to read the exact source passage the model drew from.

Problem it solves: emergency and first-aid guidance is almost always online, and the moments people most need it are the moments they have no signal - in the backcountry, during a power outage, during a natural disaster, or abroad without data. Ash is built so that once the model is on the device, typed and camera questions work with the radios off.

Target audience: hikers, campers, and backcountry travellers; people in disaster-prone or outage-prone areas; preparedness-minded general users; and travellers without reliable data service. The app is a reference tool for adults, not a medical device, and it displays a safety disclaimer on first launch stating that it is not a substitute for professional medical care or emergency services.

3. SETUP AND ACCESS INSTRUCTIONS

No login credentials, demo account, sample files, or activation codes are needed or exist. There is nothing for the reviewer to request from us.

First launch, in order:
a. A short onboarding carousel. Tap through it.
b. A safety disclaimer that must be accepted before the app can be used. It remains available afterwards in Settings under "Safety & limitations."
c. A model picker. "Gemma 4 E2B" (approximately 1.4 GB) is the recommended default; "Gemma 4 E4B" (approximately 3.7 GB) is a larger, optional alternative. Choose E2B.
d. A download progress screen with a live ETA. Please use Wi-Fi and let it finish. This happens once, and the app is fully usable offline afterwards.

The app then opens on a four-tab interface: Chat, Knowledge, Models, and You.

To ask a typed question: Chat tab -> "New conversation" -> type a question such as "How do I treat hypothermia?" -> send. The answer streams in with numbered citation chips beneath it; tapping a chip opens the Knowledge reader scrolled to the exact cited passage.

To ask about a photo: in the composer, tap the camera button, allow camera access when prompted, take or choose a photo, and ask about it. The first image request takes roughly 30 seconds while the vision engine loads; later ones are fast.

To ask by voice: in the composer, hold the microphone button and speak, allowing microphone and speech-recognition access when prompted. A partial transcript appears as you talk.

Live Voice Mode: inside an open conversation, tap the live-voice button in the composer for a hands-free spoken exchange - the app transcribes speech, answers, and reads the reply aloud.

Knowledge library: Knowledge tab -> open any of the 56 packs to read it directly, or tap "Ask Ash about this" inside a pack to start a conversation restricted to that pack's material.

Models: Models tab -> install, switch between, or remove model variants.

Settings: You tab -> gear icon, top right. Contains "Safety & limitations" and a "Privacy policy" row that opens our published privacy policy in the browser.

1. EXTERNAL SERVICES, TOOLS, AND PLATFORMS

Ash has no server, backend, API, or account system operated by us, and no analytics, crash-reporting, advertising, or attribution SDK of any kind. The complete list of external dependencies is:

- Hugging Face (huggingface.co), as a static file host only: the one-time download of the Gemma 4 model weights on first launch, from the public "litert-community" repositories. This is an anonymous HTTPS file download. No account, API key, or user data is involved, and nothing is uploaded.
- Google's Gemma 4 model (E2B, and optionally E4B), run locally through LiteRT-LM, Google AI Edge's on-device runtime. This is the app's AI service, and it executes entirely on the device. There is no cloud AI provider: no OpenAI, Anthropic, Google Cloud, or any other inference API is contacted. Text and image processing never leave the device.
- Apple Speech Recognition (SFSpeechRecognizer), an iOS system framework, for voice input. Please note: depending on the device and installed language packs, iOS may perform some speech-to-text processing on Apple's servers rather than fully on-device. This is standard Speech framework behaviour under Apple's own privacy policy, not something Ash controls, and Ash itself never receives, transmits, or stores audio.
- Apple AVSpeechSynthesizer, an iOS system framework, for spoken replies.
- Bundled inside the app, with no network access: an all-MiniLM-L6-v2 embedding model, a local ObjectBox vector index, and the 56 knowledge packs.

There are no data providers, authentication services, or payment processors, because the app has no data feeds, no authentication, and no payments.

Our App Privacy answers are "Data Not Collected" for every category, which is accurate: the camera, photo library, microphone, and speech-recognition permissions are device access requested at the point of use, and none of that content is collected, retained, or transmitted to any server we operate.

5. REGIONAL DIFFERENCES

The app's features and behaviour are identical in all regions. There is no geofencing, no region-gated content, no server-side configuration, and no regional pricing, since the app is free.

For completeness, two content characteristics that are not regional feature differences but may be worth noting: the interface and knowledge packs are in English only, and where the emergency-response material names a specific emergency number or agency it generally reflects United States practice (for example "call 911", FEMA, the National Weather Service). The same content is served to every region without modification.

6. REGULATED INDUSTRY AND THIRD-PARTY MATERIAL

Ash is not a medical device and makes no diagnostic, treatment, or clinical claims. It is a reference tool that surfaces publicly available emergency-preparedness and first-aid guidance. A safety disclaimer is shown on first launch and must be accepted, stating that the app is not a substitute for professional medical care and that users should contact local emergency services in a life-threatening emergency. The same disclaimer stays accessible in Settings. The app is not in finance, gambling, or any licensed profession, and it has no prescribing, dosing, or patient-record functionality.

On third-party material:

- AI model: the app uses Google's Gemma 4, obtained from the public "litert-community" Hugging Face repositories and used under the Gemma Terms of Use, which permit this use and redistribution. As the Gemma terms require, our App Store description carries the notice: "Uses a specialized Gemma model for AI-powered features. Gemma is a trademark of Google LLC." The embedding model (all-MiniLM-L6-v2) is Apache 2.0 licensed.
- Knowledge packs: the emergency-response content is derived from publicly available government and non-profit preparedness guidance, principally United States federal sources including Ready.gov, FEMA, the National Weather Service, and the CDC, whose works are in the public domain as US government publications. The packs are our own reorganised and rewritten summaries structured for retrieval, not verbatim reproductions, and they link back to the originating sources. We do not claim endorsement, affiliation, or certification by any of these organisations, and the app does not use their logos, emblems, or trademarks.

We are happy to provide per-pack source documentation if that would help the review.

7. TWO DEVICE NOTES FOR TESTING

Please allow the one-time model download to complete over Wi-Fi before testing. On a throttled or cellular connection it can take considerably longer than the usual 10-15 minutes; a download still in progress is not a malfunction, and the progress screen shows a live ETA.

Ash runs a multimodal language model locally, so it is demanding on device hardware. It is tested on iPhone 15 Pro and newer, where the model loads and the camera feature performs as intended. On older iPhones, and particularly on devices with less memory, the image feature can be slow or the model may fail to load, since iOS reclaims memory from the app. If the reviewer's test device is older than an iPhone 15 Pro and the app does not behave as shown in the recording, please let us know the device model and we will address it rather than have it read as an unrelated defect.


---

## Placeholders to fill before sending

| Placeholder | Where to get it |
|---|---|
| `[MODEL]` | the physical iPhone you recorded on, e.g. `iPhone 16 Pro` |
| `[VERSION]` | Settings → General → About → Software Version on that device |
| `[VIDEO LINK]` | the unlisted YouTube URL, verified logged-out |

## Pre-send checklist

- [ ] YouTube video set to **Unlisted**, not Private; link opens in a private/logged-out browser window.
- [ ] Recording starts at the iOS Home screen with the app icon tap.
- [ ] Airplane-Mode shot present at the end.
- [ ] Same text pasted into App Review Information → Notes, not just the message thread.
- [ ] App Privacy answers still "Data Not Collected" across every category, matching item 4.
- [ ] `curl -sIL https://ash-survival-ai.github.io/Ash/privacy-policy.html | grep -i '^HTTP'` returns a bare `200` with no `301` hop.
