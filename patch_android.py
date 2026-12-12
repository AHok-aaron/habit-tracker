import os
p='android/app/src/main/res/values/styles.xml';s=open(p).read()
s=s.replace('<item name="android:background">@null</item>','<item name="android:background">@null</item>\n        <item name="android:statusBarColor">#040806</item>\n        <item name="android:navigationBarColor">#040806</item>\n        <item name="android:windowBackground">#040806</item>\n        <item name="android:windowLightStatusBar">false</item>')
s=s.replace('<item name="android:background">@drawable/splash</item>','<item name="android:background">#040806</item>\n        <item name="windowSplashScreenBackground">#040806</item>')
open(p,'w').write(s)
p='android/variables.gradle';s=open(p).read().replace('targetSdkVersion = 35','targetSdkVersion = 34');open(p,'w').write(s)
open('android/app/src/main/java/com/agsion/habits/MainActivity.java','w').write('''package com.agsion.habits;

import android.os.Bundle;
import android.view.Display;
import android.view.View;
import android.view.WindowManager;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getBridge().getWebView().setOverScrollMode(View.OVER_SCROLL_NEVER);
        Display d = getWindowManager().getDefaultDisplay();
        float max = 60f;
        for (Display.Mode m : d.getSupportedModes()) max = Math.max(max, m.getRefreshRate());
        WindowManager.LayoutParams lp = getWindow().getAttributes();
        lp.preferredRefreshRate = max;
        getWindow().setAttributes(lp);
    }
}
''')
print('patched')
