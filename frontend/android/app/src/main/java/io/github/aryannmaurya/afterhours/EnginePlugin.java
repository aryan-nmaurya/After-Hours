package io.github.aryannmaurya.afterhours;

import android.view.Window;
import android.view.WindowManager;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Runs the Python game engine inside the app (no server, no network) and toggles full screen. */
@CapacitorPlugin(name = "Engine")
public class EnginePlugin extends Plugin {

    /** One thread: the database has one writer, and calls stay in order. */
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private PyObject engine;

    @Override
    public void load() {
        // Start while the first screen draws, so its first request does not pay for it.
        worker.execute(() -> {
            try {
                engine();
            } catch (Exception error) {
                android.util.Log.e("AfterHours", "Engine failed to start", error);
            }
        });
    }

    private PyObject engine() throws IOException {
        if (engine != null) {
            return engine;
        }
        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(getContext()));
        }
        File home = new File(getContext().getFilesDir(), "engine");
        File cards = new File(getContext().getCacheDir(), "content.sqlite3");
        File versionFile = new File(home, "content.version");
        String pkgVersion = "1";
        try {
            android.content.pm.PackageInfo pInfo = getContext().getPackageManager().getPackageInfo(getContext().getPackageName(), 0);
            long vc = android.os.Build.VERSION.SDK_INT >= 28 ? pInfo.getLongVersionCode() : pInfo.versionCode;
            pkgVersion = String.valueOf(vc);
        } catch (Exception ignored) {
            // Keep default version stamp.
        }
        String installedVersion = "";
        if (versionFile.exists()) {
            try {
                installedVersion = new String(Files.readAllBytes(versionFile.toPath()), java.nio.charset.StandardCharsets.UTF_8).trim();
            } catch (Exception ignored) {
                installedVersion = "";
            }
        }
        boolean needsCards = !new File(home, "afterhours.sqlite3").exists() || !pkgVersion.equals(installedVersion);
        if (needsCards) {
            try (InputStream packaged = getContext().getAssets().open("content.sqlite3")) {
                Files.copy(packaged, cards.toPath(), StandardCopyOption.REPLACE_EXISTING);
            }
        }
        PyObject module = Python.getInstance().getModule("afterhours.mobile");
        module.callAttr("start", home.getAbsolutePath(), cards.getAbsolutePath(), pkgVersion);
        if (needsCards) {
            cards.delete();
        }
        engine = module;
        return engine;
    }

    @PluginMethod
    public void request(PluginCall call) {
        String method = call.getString("method", "GET");
        String path = call.getString("path", "");
        String body = call.getString("body", "");
        worker.execute(() -> {
            try {
                call.resolve(new JSObject(engine().callAttr("request", method, path, body).toString()));
            } catch (Exception error) {
                android.util.Log.e("AfterHours", method + " " + path, error);
                call.reject("The game engine could not do that.", error);
            }
        });
    }

    @PluginMethod
    public void lanSanitize(PluginCall call) {
        String snapshot = call.getString("snapshot", "{}");
        String viewerId = call.getString("viewerPlayerId", "");
        boolean isHost = Boolean.TRUE.equals(call.getBoolean("isHost", false));
        worker.execute(() -> {
            try {
                String clean = engine().callAttr("lan_sanitize", snapshot, viewerId, isHost).toString();
                JSObject ret = new JSObject();
                ret.put("snapshot", clean);
                call.resolve(ret);
            } catch (Exception error) {
                android.util.Log.e("AfterHours", "lanSanitize failed", error);
                call.reject("Could not sanitize game state.", error);
            }
        });
    }

    @PluginMethod
    public void immersive(PluginCall call) {
        boolean on = Boolean.TRUE.equals(call.getBoolean("on", false));
        getActivity().runOnUiThread(() -> {
            Window window = getActivity().getWindow();
            WindowInsetsControllerCompat bars = WindowCompat.getInsetsController(window, window.getDecorView());
            bars.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            if (on) {
                bars.hide(WindowInsetsCompat.Type.systemBars());
                window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            } else {
                bars.show(WindowInsetsCompat.Type.systemBars());
                window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            }
            call.resolve();
        });
    }
}
