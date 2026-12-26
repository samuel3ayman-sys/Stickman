# Stickman vs. the Gate: Android app (Capacitor + Google AdMob)

This folder is a ready-to-build Android app. The game lives in `www/index.html`; Capacitor wraps it in a native app and the AdMob plugin shows Google ads:
- a **rewarded ad** when a player taps "Watch ad: skip" or unlocks a skin,
- an **interstitial ad** at natural breaks (after a cleared level, and every 8th death on a level, at most once every 2 minutes). No ads when the app opens, no banners over the controls.

It ships with Google's **TEST ad ids**, so you can try everything safely. Real ads need your own AdMob ids (step 2).

> Important: this project was assembled and checked on a machine without the Android SDK, so the first Gradle build is untested. If it prints an error, send me the message and I'll fix it.

---
## Step 1: Build a test app and install it on your phone

**Option A, on a computer** (needs Node.js 24+ and Android Studio):
```
npm install
npx cap sync android
npx cap open android      # opens Android Studio, press the green Run button
```

**Option B, no installs: build in the cloud with GitHub (free)**
1. Create a free GitHub account and a new **private** repository.
2. Upload everything in this folder to it (drag the folder's contents into "Add file > Upload files"; keep the `.github` folder).
3. Open the **Actions** tab > **Build Android app** > **Run workflow**.
4. When it finishes (about 5-10 minutes), open the run and download **stickman-debug-apk**. Unzip it, send `app-debug.apk` to your phone and install it (Android will ask you to allow installs from your browser or Files app).

You should see "Test Ad" banners on the ads. If you do, ads work.

## Step 2: Switch to your real AdMob ads
1. Create an account at **admob.google.com** and add an **Android app**. If your app isn't on Google Play yet, choose "No" when asked, and link it later.
2. Create two **ad units**: one *Interstitial*, one *Rewarded*.
3. Copy your ids and replace the Google test ids in two places:
   - `android/app/src/main/AndroidManifest.xml`: the `com.google.android.gms.ads.APPLICATION_ID` value (looks like `ca-app-pub-1234567890123456~1234567890`).
   - `www/index.html`: search for `const ADMOB=`. Put your interstitial and rewarded ids in, and change `testing:true` to `testing:false`.
4. Run `npx cap sync android` again (the GitHub workflow does this for you).
5. In AdMob, open **Privacy & messaging** and create the European regulations (GDPR) message. The app already asks for consent in the EEA/UK and shows an "Ad privacy" button when required.
6. In AdMob, finish **Payments**: your address, a verification PIN, tax info, and a bank account or other payment method. Google pays you once your balance passes its minimum payout; check the current amount in AdMob.

**Never tap your own live ads.** That can get your AdMob account banned. Keep `testing:true` while you test.

## Step 3: Privacy policy
Google Play and AdMob both need a public privacy policy link. `PRIVACY_POLICY.md` is written for this app. Put it on any public page (a free GitHub Pages site, a Google Site, or an itch.io devlog post) and copy the link.

## Step 4: Google Play
1. Create a Play Console developer account (a one-time registration fee applies).
2. New *personal* accounts must first run a **closed test with at least 12 testers for 14 days** before they can apply for production. Organisation accounts do not have this rule. Ask friends to join the test early.
3. Create the app. Use `store-assets/PLAY_LISTING.txt` for the text and answers, and upload from `store-assets/`: the 512 icon, the 1024x500 feature graphic, and the phone screenshots.
4. Set **Target audience 13+**, **Contains ads: Yes**, fill the **Data safety** form (advertising ID via AdMob), and paste your privacy policy link.

## Step 5: Build the file Google Play wants (.aab)
**Android Studio:** Build > Generate Signed App Bundle > Android App Bundle. Create a keystore and **back it up in two places**; losing it means you cannot update the app.

**GitHub (cloud):** create a keystore once on any computer:
```
keytool -genkey -v -keystore upload.keystore -alias upload -keyalg RSA -keysize 2048 -validity 10000
base64 -w0 upload.keystore
```
Then in the repository go to Settings > Secrets and variables > Actions, and add four secrets: `KEYSTORE_BASE64` (the long text from the second command), `KEYSTORE_PASSWORD`, `KEY_ALIAS` (`upload`), `KEY_PASSWORD`. Run the workflow again and download **stickman-release-aab**.

## Updating the app later
Raise `versionCode` (and `versionName`) in `android/app/build.gradle` every release, then rebuild.
Change `SHARE_URL` in `www/index.html` to your Google Play link once the app is live, so the Share button sends people there.

## Files
- `www/index.html`: the whole game.
- `assets/`: icon and splash artwork. `npx capacitor-assets generate --android` rebuilds the Android icons from them.
- `store-assets/`: Play Store icon, feature graphic, phone screenshots, listing text.
- `PRIVACY_POLICY.md`: privacy policy text.
