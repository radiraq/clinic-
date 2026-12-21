package iq.clinic.secretary;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.provider.Settings;
import android.provider.MediaStore;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.File;

public class MainActivity extends Activity {
    static final String BASE = "https://radiraq.github.io/clinic-/test/";
    private WebView web;
    private SharedPreferences prefs;
    static final int PICK = 7;
    private ValueCallback<Uri[]> pending;
    private Uri camUri;

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        prefs = getSharedPreferences("app", MODE_PRIVATE);
        Bell.channels(this);
        getWindow().setStatusBarColor(Color.parseColor("#101a28"));
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#101a28"));
        // Keep the page's renderer process important while the screen is off.
        // Otherwise Android lowers it when the WebView is hidden and freezes it,
        // so doctor alerts stop arriving until the phone is unlocked.
        if (Build.VERSION.SDK_INT >= 26) web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        web.addJavascriptInterface(new Bridge(), "AndroidBell");
        // The referral photo button (<input type=file capture>): open the camera, or the
        // gallery for «من الصور». A plain WebChromeClient ignores file inputs.
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (pending != null) pending.onReceiveValue(null);
                pending = cb;
                camUri = null;
                Intent i = null;
                if (p.isCaptureEnabled()) {
                    try {
                        for (File old : PhotoProvider.dir(MainActivity.this).listFiles()) //noinspection ResultOfMethodCallIgnored
                            old.delete();
                    } catch (Exception ignored) {}
                    camUri = PhotoProvider.uriFor(new File(PhotoProvider.dir(MainActivity.this), "ref-" + System.currentTimeMillis() + ".jpg"));
                    i = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                    i.putExtra(MediaStore.EXTRA_OUTPUT, camUri);
                    i.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    if (i.resolveActivity(getPackageManager()) == null) { i = null; camUri = null; }
                }
                if (i == null) {
                    i = new Intent(Intent.ACTION_GET_CONTENT);
                    i.addCategory(Intent.CATEGORY_OPENABLE);
                    i.setType("image/*");
                    if (p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                }
                try { startActivityForResult(i, PICK); }
                catch (Exception e) { pending.onReceiveValue(null); pending = null; return false; }
                return true;
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if ("radiraq.github.io".equals(u.getHost())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) {}
                return true;
            }
        });
        setContentView(web);
        askPermissions();
        String clinic = prefs.getString("clinic", null);
        if (clinic == null) chooseClinic(); else open(clinic);
    }

    private void open(String clinic) {
        BellService.start(this);
        web.loadUrl(BASE + ("karma".equals(clinic) ? "secretary-karma-test.html" : "secretary-test.html"));
    }

    private void chooseClinic() {
        new AlertDialog.Builder(this)
                .setTitle("اختاري العيادة")
                .setItems(new String[]{"عيادة الفلوجة", "عيادة الكرمة"}, (d, w) -> {
                    String c = w == 1 ? "karma" : "fallujah";
                    prefs.edit().putString("clinic", c).apply();
                    open(c);
                })
                .setCancelable(false).show();
    }

    private void askPermissions() {
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
        try {
            PowerManager pm = (PowerManager) getSystemService(POWER_SERVICE);
            if (!pm.isIgnoringBatteryOptimizations(getPackageName())) {
                Intent i = new Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS);
                i.setData(Uri.parse("package:" + getPackageName()));
                startActivity(i);
            }
        } catch (Exception ignored) {}
    }

    @Override protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req != PICK || pending == null) return;
        Uri[] out = null;
        if (res == RESULT_OK) {
            if (camUri != null) out = new Uri[]{camUri};
            else if (data != null && data.getClipData() != null) {
                int n = data.getClipData().getItemCount();
                out = new Uri[n];
                for (int k = 0; k < n; k++) out[k] = data.getClipData().getItemAt(k).getUri();
            } else if (data != null && data.getData() != null) out = new Uri[]{data.getData()};
        }
        pending.onReceiveValue(out);
        pending = null;
        camUri = null;
    }

    // Keep the page running in the background: never pause the WebView here.
    @Override protected void onPause() { super.onPause(); }
    @Override protected void onStop() { super.onStop(); if (web != null) { web.resumeTimers(); web.onResume(); } }
    @Override protected void onResume() { super.onResume(); if (web != null) { web.resumeTimers(); web.onResume(); } }

    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() {
        if (web.canGoBack()) { web.goBack(); return; }
        new AlertDialog.Builder(this)
                .setItems(new String[]{"إخفاء البرنامج (التنبيهات تبقى شغالة)", "تغيير العيادة", "إيقاف البرنامج والتنبيهات"}, (d, w) -> {
                    if (w == 0) moveTaskToBack(true);
                    else if (w == 1) chooseClinic();
                    else { stopService(new Intent(this, BellService.class)); finishAndRemoveTask(); }
                }).show();
    }

    final class Bridge {
        @JavascriptInterface public void alert(String text) { Bell.ring(MainActivity.this, text == null ? "تنبيه جديد" : text); }
        @JavascriptInterface public void room(String text) { Bell.ring(MainActivity.this, text == null ? "حالة الغرفة" : text, R.raw.room); }
        @JavascriptInterface public boolean isApp() { return true; }
    }
}
