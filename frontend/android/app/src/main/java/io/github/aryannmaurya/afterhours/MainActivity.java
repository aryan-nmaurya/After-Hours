package io.github.aryannmaurya.afterhours;

import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import androidx.activity.EdgeToEdge;
import androidx.activity.SystemBarStyle;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.BridgeWebViewClient;
import java.util.Map;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        registerPlugin(EnginePlugin.class);
        registerPlugin(LanMultiplayerPlugin.class);
        super.onCreate(savedInstanceState);
        // Light status and navigation icons on the app's own dark backdrop, whatever the phone's theme.
        EdgeToEdge.enable(this, SystemBarStyle.dark(Color.TRANSPARENT), SystemBarStyle.dark(Color.TRANSPARENT));
        // Capacitor answers every folder address with the start page, which leaves a reloaded screen blank.
        // Each screen of the static build has its own index.html, so ask for that one.
        bridge.setWebViewClient(
            new BridgeWebViewClient(bridge) {
                @Override
                public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                    return super.shouldInterceptRequest(view, request.isForMainFrame() ? withIndexFile(request) : request);
                }
            }
        );
    }

    private static WebResourceRequest withIndexFile(WebResourceRequest request) {
        String path = request.getUrl().getPath();
        if (path == null || path.equals("/") || path.substring(path.lastIndexOf('/') + 1).contains(".")) {
            return request;
        }
        Uri url = request.getUrl().buildUpon().path((path.endsWith("/") ? path : path + "/") + "index.html").build();
        return new WebResourceRequest() {
            @Override
            public Uri getUrl() {
                return url;
            }

            @Override
            public boolean isForMainFrame() {
                return request.isForMainFrame();
            }

            @Override
            public boolean isRedirect() {
                return request.isRedirect();
            }

            @Override
            public boolean hasGesture() {
                return request.hasGesture();
            }

            @Override
            public String getMethod() {
                return request.getMethod();
            }

            @Override
            public Map<String, String> getRequestHeaders() {
                return request.getRequestHeaders();
            }
        };
    }
}
