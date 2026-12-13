import os,re,shutil
R='android/app/src/main/'
def rw(p,f):
    s=open(p,encoding='utf-8').read();s=f(s);open(p,'w',encoding='utf-8').write(s)
def wr(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w',encoding='utf-8').write(t)

# theme: dark bars, dark splash
rw(R+'res/values/styles.xml',lambda s:s.replace('<item name="android:background">@null</item>','<item name="android:background">@null</item>\n        <item name="android:statusBarColor">#040806</item>\n        <item name="android:navigationBarColor">#040806</item>\n        <item name="android:windowBackground">#040806</item>\n        <item name="android:windowLightStatusBar">false</item>').replace('<item name="android:background">@drawable/splash</item>','<item name="android:background">#040806</item>\n        <item name="windowSplashScreenBackground">#040806</item>'))
rw('android/variables.gradle',lambda s:s.replace('targetSdkVersion = 35','targetSdkVersion = 34'))

# version number goes up every build so the APK installs as an update
def ver(s):
    s=re.sub(r'versionCode \d+','versionCode (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInteger()',s)
    return re.sub(r'versionName "[^"]*"','versionName "1.0." + (System.getenv("GITHUB_RUN_NUMBER") ?: "1")',s)
rw('android/app/build.gradle',ver)

# launcher icon
for n in ['mdpi','hdpi','xhdpi','xxhdpi','xxxhdpi']:
    d=R+'res/mipmap-'+n+'/'
    shutil.copy('icons/fg-%s.png'%n,d+'ic_launcher_foreground.png')
    shutil.copy('icons/l-%s.png'%n,d+'ic_launcher.png')
    shutil.copy('icons/r-%s.png'%n,d+'ic_launcher_round.png')
wr(R+'res/values/ic_launcher_background.xml','<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#06140D</color>\n</resources>\n')

# home screen widget
wr(R+'res/drawable/widget_bg.xml','''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:startColor="#14583A" android:endColor="#040806" android:angle="315"/>
    <corners android:radius="24dp"/>
</shape>
''')
wr(R+'res/layout/habit_widget.xml','''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/w_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:paddingLeft="14dp"
    android:paddingRight="10dp"
    android:paddingTop="10dp"
    android:paddingBottom="10dp"
    android:background="@drawable/widget_bg">
    <LinearLayout
        android:layout_width="78dp"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:gravity="center_vertical">
        <TextView
            android:id="@+id/w_pct"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="0%"
            android:textColor="#7BE495"
            android:textSize="28sp"
            android:textStyle="bold"
            android:maxLines="1"/>
        <TextView
            android:id="@+id/w_sub"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="Open the app"
            android:textColor="#8FA89A"
            android:textSize="10sp"
            android:maxLines="2"/>
    </LinearLayout>
    <ImageView
        android:id="@+id/w_dots"
        android:layout_width="0dp"
        android:layout_height="match_parent"
        android:layout_weight="1"
        android:scaleType="fitCenter"/>
</LinearLayout>
''')
wr(R+'res/xml/habit_widget_info.xml','''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="250dp"
    android:minHeight="40dp"
    android:minResizeWidth="250dp"
    android:minResizeHeight="40dp"
    android:targetCellWidth="4"
    android:targetCellHeight="1"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/habit_widget"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen"/>
''')
wr(R+'java/com/agsion/habits/HabitWidget.java','''package com.agsion.habits;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.os.Bundle;
import android.view.View;
import android.widget.RemoteViews;
import java.util.Calendar;

public class HabitWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, build(c, m, id));
    }

    @Override
    public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle o) {
        m.updateAppWidget(id, build(c, m, id));
    }

    static RemoteViews build(Context c, AppWidgetManager m, int id) {
        Bundle o = m.getAppWidgetOptions(id);
        int wDp = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 250);
        int hDp = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 60);
        SharedPreferences p = c.getSharedPreferences("habit_widget", 0);
        Calendar cal = Calendar.getInstance();
        int ym = cal.get(Calendar.YEAR) * 100 + cal.get(Calendar.MONTH);
        int ymd = ym * 100 + cal.get(Calendar.DAY_OF_MONTH);
        boolean sameDay = p.getInt("ymd", 0) == ymd;
        boolean sameMonth = p.getInt("ym", 0) == ym;
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.habit_widget);
        v.setTextViewText(R.id.w_pct, (sameDay ? p.getInt("e", 0) : 0) + "%");
        v.setTextViewText(R.id.w_sub, sameDay ? p.getString("s", "Open the app") : "Open the app");
        v.setViewVisibility(R.id.w_sub, hDp < 90 ? View.GONE : View.VISIBLE);
        v.setImageViewBitmap(R.id.w_dots, dots(c, sameMonth ? p.getString("d", "") : "", Math.max(60, wDp - 100), Math.max(20, hDp - 20)));
        Intent i = new Intent(c, MainActivity.class);
        PendingIntent pi = PendingIntent.getActivity(c, 0, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        v.setOnClickPendingIntent(R.id.w_root, pi);
        return v;
    }

    static Bitmap dots(Context c, String d, int wDp, int hDp) {
        float dn = c.getResources().getDisplayMetrics().density;
        int W = (int) (wDp * dn), H = (int) (hDp * dn);
        Bitmap b = Bitmap.createBitmap(W, H, Bitmap.Config.ARGB_8888);
        int n = d.length();
        if (n == 0) return b;
        Canvas cv = new Canvas(b);
        int best = 1;
        float bc = 0f;
        for (int r = 1; r <= 6; r++) {
            int cols = (n + r - 1) / r;
            float cell = Math.min((float) W / cols, (float) H / r);
            if (cell > bc) { bc = cell; best = r; }
        }
        int cols = (n + best - 1) / best;
        float ox = (W - cols * bc) / 2f, oy = (H - best * bc) / 2f;
        Paint pt = new Paint(Paint.ANTI_ALIAS_FLAG);
        int today = Calendar.getInstance().get(Calendar.DAY_OF_MONTH) - 1;
        int[] col = {0xFF3A403C, 0xFFFF9F43, 0xFFFFD84D, 0xFF3DDC84};
        for (int i = 0; i < n; i++) {
            int r = i / cols, k = i % cols;
            float cx = ox + k * bc + bc / 2f, cy = oy + r * bc + bc / 2f;
            int lv = Math.max(0, Math.min(3, d.charAt(i) - '0'));
            pt.setStyle(Paint.Style.FILL);
            pt.setColor(col[lv]);
            cv.drawCircle(cx, cy, bc * 0.36f, pt);
            if (i == today) {
                pt.setStyle(Paint.Style.STROKE);
                pt.setStrokeWidth(Math.max(1f, bc * 0.1f));
                pt.setColor(0xFFFFFFFF);
                cv.drawCircle(cx, cy, bc * 0.46f, pt);
            }
        }
        return b;
    }

    static void refresh(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, HabitWidget.class));
        for (int id : ids) m.updateAppWidget(id, build(c, m, id));
    }
}
''')
rw(R+'AndroidManifest.xml',lambda s:s.replace('</application>','''    <receiver android:name=".HabitWidget" android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE"/>
            </intent-filter>
            <meta-data android:name="android.appwidget.provider" android:resource="@xml/habit_widget_info"/>
        </receiver>
    </application>''',1))
wr(R+'java/com/agsion/habits/MainActivity.java','''package com.agsion.habits;

import android.os.Bundle;
import android.view.Display;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    public class WidgetBridge {
        @JavascriptInterface
        public void setSummary(int effort, String text, String dots) {
            java.util.Calendar cal = java.util.Calendar.getInstance();
            int ym = cal.get(java.util.Calendar.YEAR) * 100 + cal.get(java.util.Calendar.MONTH);
            getSharedPreferences("habit_widget", 0).edit().putInt("e", effort).putString("s", text).putString("d", dots).putInt("ym", ym).putInt("ymd", ym * 100 + cal.get(java.util.Calendar.DAY_OF_MONTH)).apply();
            HabitWidget.refresh(getApplicationContext());
        }
    }

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getBridge().getWebView().setOverScrollMode(View.OVER_SCROLL_NEVER);
        getBridge().getWebView().addJavascriptInterface(new WidgetBridge(), "AndroidBridge");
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
