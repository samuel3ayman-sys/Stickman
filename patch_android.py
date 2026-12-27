"""Runs in the cloud build, right after `npx cap add android`.
Adds: the AdMob app id, landscape-only screen, optional real ad ids, optional release signing."""
import os,re
APP_ID=os.environ.get('ADMOB_APP_ID') or 'ca-app-pub-3940256099942544~3347511713'   # Google TEST id by default
INTER=os.environ.get('ADMOB_INTERSTITIAL_ID');REWARD=os.environ.get('ADMOB_REWARDED_ID')

mp='android/app/src/main/AndroidManifest.xml'
m=open(mp,encoding='utf8').read()
if 'APPLICATION_ID' not in m:
    meta='        <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="%s"/>\n\n'%APP_ID
    assert '        <activity' in m,'activity tag not found in manifest'
    m=m.replace('        <activity',meta+'        <activity',1)
if 'screenOrientation' not in m:
    m=m.replace('<activity','<activity\n            android:screenOrientation="sensorLandscape"',1)
open(mp,'w',encoding='utf8').write(m)
print('manifest patched (AdMob app id %s)'%('REAL' if os.environ.get('ADMOB_APP_ID') else 'TEST'))

if INTER and REWARD:
    ip='www/index.html';h=open(ip,encoding='utf8').read()
    h=h.replace("ca-app-pub-3940256099942544/1033173712",INTER).replace("ca-app-pub-3940256099942544/5224354917",REWARD).replace("testing:true","testing:false")
    open(ip,'w',encoding='utf8').write(h);print('real ad unit ids inserted')

gp='android/app/build.gradle'
g=open(gp,encoding='utf8').read()
if 'KEYSTORE_FILE' not in g:
    g+="""
// same key on every build, so a new APK installs over the old one
android.defaultConfig.versionCode Integer.parseInt(System.getenv("GITHUB_RUN_NUMBER") ?: "1")
if (System.getenv("KEYSTORE_FILE")) {
    android {
        signingConfigs {
            fixed {
                storeFile file(System.getenv("KEYSTORE_FILE"))
                storePassword System.getenv("KEYSTORE_PASSWORD")
                keyAlias System.getenv("KEY_ALIAS")
                keyPassword System.getenv("KEYSTORE_PASSWORD")  // PKCS12: same as the store password
            }
        }
        buildTypes {
            debug { signingConfig signingConfigs.fixed }
            release { signingConfig signingConfigs.fixed }
        }
    }
}
"""
    open(gp,'w',encoding='utf8').write(g)
print('signing and version number added')

import glob
mp='android/app/src/main/AndroidManifest.xml';m=open(mp,encoding='utf8').read()
if 'VIBRATE' not in m:
    open(mp,'w',encoding='utf8').write(m.replace('<application','<uses-permission android:name="android.permission.VIBRATE"/>\n    <application',1))
java=glob.glob('android/app/src/main/java/**/MainActivity.java',recursive=True)[0]
pkg=open(java).read().split(';')[0]
open(java,'w').write(pkg+""";

import android.os.Bundle;
import android.view.WindowManager;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (android.os.Build.VERSION.SDK_INT >= 28) {
            getWindow().getAttributes().layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        }
        hideBars();
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                getBridge().getWebView().evaluateJavascript("!!(window.onAndroidBack&&window.onAndroidBack())",
                    used -> { if (!"true".equals(used)) moveTaskToBack(true); });
            }
        });
    }

    @Override
    public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) hideBars();
    }

    private void hideBars() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsetsCompat.Type.systemBars());
    }
}
""")
print('full screen, keep awake and back button added')
