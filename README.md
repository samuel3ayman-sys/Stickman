# Stickman vs. the Gate: build the Android app on GitHub

You do NOT need Android Studio or a computer full of tools. GitHub builds the app for you.

## 1. Put the files on GitHub
1. Make a free account at github.com and create a **new repository** (private is fine).
2. Click **Add file > Upload files** and upload these 10 files into the main folder (no sub-folders):
   `index.html`, `package.json`, `capacitor.config.json`, `patch_android.py`,
   `icon-only.png`, `icon-foreground.png`, `icon-background.png`, `splash.png`, `splash-dark.png`
   (and this README if you like). Click **Commit changes**.
3. Click **Add file > Create new file**. In the name box type exactly:
   `.github/workflows/build-android.yml`
   (typing the slashes makes the folders). Paste the whole contents of the file `build-android.yml`
   into the big box and click **Commit changes**.

## 2. Build
1. Open the **Actions** tab, click **Build Android app** on the left, then **Run workflow**.
2. Wait about 5-10 minutes for the green tick.
3. Open the finished run, scroll down to **Artifacts**, download **stickman-apk**.
4. Unzip it. Inside is `app-debug.apk`. Send it to your phone and install it
   (Android will ask you to allow installs from your browser or Files app).

The app starts with Google's TEST ads, so it is safe to try. Real ads come later.

## 3. Real ads (AdMob) - later
In your repository go to **Settings > Secrets and variables > Actions > New repository secret** and add:
`ADMOB_APP_ID`, `ADMOB_INTERSTITIAL_ID`, `ADMOB_REWARDED_ID` (from your AdMob account). Run the workflow again.
Never tap your own live ads.

## 4. Google Play (needs a signed bundle) - later
Create a keystore once on any computer:
`keytool -genkey -v -keystore upload.keystore -alias upload -keyalg RSA -keysize 2048 -validity 10000`
then `base64 -w0 upload.keystore`. Add four secrets: `KEYSTORE_BASE64` (that long text), `KEYSTORE_PASSWORD`,
`KEY_ALIAS` (upload), `KEY_PASSWORD`. Run the workflow again and also download **stickman-play-bundle** (.aab).
Back up the keystore in two places: you cannot update the app without it.

If the build shows a red cross, open the failed step and send me the last 30 lines of the log.
