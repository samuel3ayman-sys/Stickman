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
marker="    buildTypes {\n        release {\n            minifyEnabled true\n"
if 'KEYSTORE_FILE' not in g and marker in g:
    g=g.replace(marker,"""    signingConfigs {
        release {
            def ks = System.getenv("KEYSTORE_FILE")
            if (ks) {
                storeFile file(ks)
                storePassword System.getenv("KEYSTORE_PASSWORD")
                keyAlias System.getenv("KEY_ALIAS")
                keyPassword System.getenv("KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        release {
            if (System.getenv("KEYSTORE_FILE")) {
                signingConfig signingConfigs.release
            }
            minifyEnabled true
""");open(gp,'w',encoding='utf8').write(g);print('release signing hook added')
else:print('NOTE: release signing hook not added (debug APK still builds)')
