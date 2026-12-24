# RozBazaar Android app (WebView)

Replaces the PWABuilder/TWA build (Nov 2026). New Play app (21 Nov 2026): package `shop.rozbazaar.app`, listed as "RozBazaar: Sabzi Mandi at Home".
(The old app `shop.rozbazaar.twa` got versionCode 5/6 from this project before the switch.)
Shows https://rozbazaar.shop/?source=pwa in a full-screen WebView — no TWA / androidbrowserhelper code.

- `MainActivity.java` — WebView, splash, offline screen + Retry, pull-to-refresh, back button,
  external links (WhatsApp, phone, maps, other sites) to their own apps, photo picker + camera,
  location permission, Google login in a Chrome Custom Tab (Google blocks login inside WebViews;
  it returns through the verified rozbazaar.shop App Link — `customer/.well-known/assetlinks.json`).
- `WebBridge.java` + `assets/rb-bridge.js` — what WebView lacks, done with the phone's features:
  voice (SpeechRecognition → Android SpeechRecognizer), share (navigator.share → share sheet),
  blob downloads → share sheet, permission state, pull-to-refresh rules. Only on rozbazaar.shop.
- No push code: the site checks `'Notification' in window`, which is false in a WebView.

## Build (needs JDK 17+ and the Android SDK, platform 36)
Signing passwords are never in the repo. Make a file OUTSIDE the repo with
`storeFile=…/rozbazaar-upload.keystore`, `storePassword=…`, `keyAlias=rozbazaar-upload`, `keyPassword=…` (the old signing.keystore / alias rozbazaar was lost on 30 Nov 2026), then:

    export ANDROID_HOME=/path/to/android-sdk RB_SIGNING_PROPS=/path/to/signing.properties
    ./gradlew assembleRelease bundleRelease

Raise `versionCode` (and `versionName`) in `app/build.gradle` for every Play upload.
shop.rozbazaar.app: 1 = 1.0.0 (upload attempt), 2 = 1.0.1 (first release), 3 = 1.1.0 (notifications + fast location), 4 = 1.2.0 (rate the app, first-time guide, dark mode).

## Rebuild after a workspace reset (cloud sessions lose everything outside the repo)
1. Android SDK (needs dl.google.com allowed):

       mkdir -p /opt/android-sdk && cd /opt/android-sdk
       curl -sS -o clt.zip https://dl.google.com/android/repository/commandlinetools-linux-9862592_latest.zip && unzip -q -o clt.zip
       mkdir -p cmdline-tools/latest && cp -r cmdline-tools/bin cmdline-tools/lib cmdline-tools/source.properties cmdline-tools/latest/
       yes | cmdline-tools/latest/bin/sdkmanager --sdk_root=/opt/android-sdk --licenses
       cmdline-tools/latest/bin/sdkmanager --sdk_root=/opt/android-sdk "platforms;android-36" "build-tools;36.0.0" "build-tools;35.0.0" "platform-tools"
       echo "sdk.dir=/opt/android-sdk" > /home/user/roz/android-app/local.properties

2. Ask Vedanshu to upload `rozbazaar-upload.keystore` + `signing-key-info.txt`. Write a signing.properties OUTSIDE the
   repo (storeFile=<path>, storePassword, keyAlias=rozbazaar-upload, keyPassword) with a script that reads the info file —
   never echo the password.
3. Raise versionCode/versionName in `app/build.gradle`, then `ANDROID_HOME=/opt/android-sdk RB_SIGNING_PROPS=<file> ./gradlew assembleRelease bundleRelease`.
4. Check: `apksigner verify --print-certs` → SHA-256 87:AD:D4:95…2E:BB:57, `aapt2 dump badging` → package + versionCode.
5. Copy the APK to `customer/app/RozBazaar.apk` (website download) when releasing.
