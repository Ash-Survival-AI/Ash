#!/bin/bash
# Align each embedded framework's Info.plist MinimumOSVersion with what its
# binary actually requires.
#
# Why this is needed: Flutter's native-assets pipeline writes every generated
# framework's Info.plist with a hardcoded MinimumOSVersion of 13.0
# (flutter_tools/lib/src/isolated/native_assets/ios/native_assets.dart:
# `const targetIOSVersion = 13`). The prebuilt dylibs we get from flutter_gemma
# / LiteRT were compiled with a higher LC_BUILD_VERSION minos (16.0, 16.0,
# 14.0), so their wrapper plists under-declare the requirement and App Store
# Connect rejects the upload with:
#
#   ITMS-90208: Invalid Bundle - The bundle Runner.app/Frameworks/X.framework
#   does not support the minimum OS Version specified in the Info.plist.
#
# Modes:
#   (no args)        Fix mode. Reads the app bundle from Xcode's environment.
#                    Runs as the last build phase of the Runner target, so
#                    Xcode's own code-signing step afterwards seals the
#                    corrected plists into Runner.app/_CodeSignature.
#   --check <path>   Verify only. Exits non-zero if any framework still
#                    under-declares. Accepts a .app bundle, an .xcarchive or
#                    an .ipa. Run this before uploading to App Store Connect.
#   <path>           Fix mode against an explicit .app bundle.

set -euo pipefail

CHECK_ONLY=0
TARGET=""

while [ $# -gt 0 ]; do
  case "$1" in
    --check) CHECK_ONLY=1 ;;
    -h|--help) sed -n '2,26p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) TARGET="$1" ;;
  esac
  shift
done

# --- locate the .app bundle -------------------------------------------------

TMPDIR_UNPACK=""
# Must return 0: an EXIT trap's own status becomes the script's exit status,
# which would fail the Xcode build phase on an otherwise successful run.
cleanup() {
  if [ -n "$TMPDIR_UNPACK" ]; then rm -rf "$TMPDIR_UNPACK"; fi
  return 0
}
trap cleanup EXIT

resolve_app() {
  local t="$1"
  case "$t" in
    *.app) echo "$t" ;;
    *.xcarchive)
      local found
      found=$(find "$t/Products/Applications" -maxdepth 1 -name "*.app" | head -1)
      [ -n "$found" ] || { echo "No .app inside $t" >&2; exit 1; }
      echo "$found" ;;
    *.ipa)
      TMPDIR_UNPACK=$(mktemp -d)
      unzip -q "$t" "Payload/*" -d "$TMPDIR_UNPACK"
      local found
      found=$(find "$TMPDIR_UNPACK/Payload" -maxdepth 1 -name "*.app" | head -1)
      [ -n "$found" ] || { echo "No .app inside $t" >&2; exit 1; }
      echo "$found" ;;
    *) echo "Unsupported target: $t (expected .app, .xcarchive or .ipa)" >&2; exit 1 ;;
  esac
}

if [ -n "$TARGET" ]; then
  APP=$(resolve_app "$TARGET")
elif [ -n "${TARGET_BUILD_DIR:-}" ] && [ -n "${WRAPPER_NAME:-}" ]; then
  APP="$TARGET_BUILD_DIR/$WRAPPER_NAME"
else
  echo "error: no app bundle given and not running inside Xcode." >&2
  echo "usage: $0 [--check] <path to .app | .xcarchive | .ipa>" >&2
  exit 1
fi

if [ ! -d "$APP" ]; then
  echo "error: app bundle not found at $APP" >&2
  exit 1
fi

FW_DIR="$APP/Frameworks"
if [ ! -d "$FW_DIR" ]; then
  echo "No Frameworks directory in $APP — nothing to do."
  exit 0
fi

# --- helpers ----------------------------------------------------------------

# Highest minimum-OS requirement across every architecture slice in a binary.
# Handles both LC_BUILD_VERSION (modern) and LC_VERSION_MIN_IPHONEOS (legacy).
binary_min_os() {
  otool -l "$1" 2>/dev/null | awk '
    /cmd LC_BUILD_VERSION/          { bv=1; next }
    bv && $1 == "minos"             { print $2; bv=0; next }
    /cmd LC_VERSION_MIN_IPHONEOS/   { vm=1; next }
    vm && $1 == "version"           { print $2; vm=0; next }
  ' | sort -V | tail -1
}

# True when $1 is a strictly higher version than $2.
version_gt() {
  [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$1" ]
}

# --- walk the frameworks ----------------------------------------------------

offenders=0
fixed=0

for FW in "$FW_DIR"/*.framework; do
  [ -d "$FW" ] || continue
  NAME=$(basename "$FW" .framework)
  PLIST="$FW/Info.plist"
  BINARY="$FW/$NAME"

  [ -f "$PLIST" ] || { echo "  $NAME: no Info.plist, skipping"; continue; }
  [ -f "$BINARY" ] || { echo "  $NAME: no binary at $BINARY, skipping"; continue; }

  DECLARED=$(plutil -extract MinimumOSVersion raw -o - "$PLIST" 2>/dev/null || echo "")
  ACTUAL=$(binary_min_os "$BINARY")

  if [ -z "$ACTUAL" ]; then
    echo "  $NAME: could not read a minimum OS version from the binary, skipping"
    continue
  fi

  if [ -n "$DECLARED" ] && ! version_gt "$ACTUAL" "$DECLARED"; then
    echo "  $NAME: ok (binary $ACTUAL <= declared $DECLARED)"
    continue
  fi

  offenders=$((offenders + 1))

  if [ "$CHECK_ONLY" -eq 1 ]; then
    echo "  $NAME: MISMATCH — binary requires $ACTUAL but Info.plist declares ${DECLARED:-<missing>}"
    continue
  fi

  echo "  $NAME: raising MinimumOSVersion ${DECLARED:-<missing>} -> $ACTUAL"
  plutil -replace MinimumOSVersion -string "$ACTUAL" "$PLIST"
  fixed=$((fixed + 1))

  # Editing Info.plist invalidates the framework's own bundle signature
  # (codesign seals Info.plist in the code directory), so re-sign it. The app
  # bundle itself is signed by Xcode after this build phase, which is what
  # keeps its entitlements and CodeResources seal intact.
  if [ "${CODE_SIGNING_ALLOWED:-YES}" != "NO" ] && [ -n "${EXPANDED_CODE_SIGN_IDENTITY:-}" ]; then
    codesign --force --sign "$EXPANDED_CODE_SIGN_IDENTITY" -- "$FW"
  elif [ -z "${TARGET_BUILD_DIR:-}" ]; then
    echo "     warning: EXPANDED_CODE_SIGN_IDENTITY is unset; $NAME was not re-signed." >&2
    echo "     Re-sign it before uploading, or run this from the Xcode build phase." >&2
  fi
done

echo ""
if [ "$CHECK_ONLY" -eq 1 ]; then
  if [ "$offenders" -gt 0 ]; then
    echo "FAIL: $offenders framework(s) under-declare MinimumOSVersion (ITMS-90208)."
    exit 1
  fi
  echo "PASS: every framework's MinimumOSVersion covers its binary."
else
  echo "Fixed $fixed framework(s)."
fi
