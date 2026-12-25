package io.github.aryannmaurya.afterhours;

import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.List;
import org.json.JSONObject;

/**
 * Capacitor plugin providing 100% offline local Wi-Fi / hotspot multiplayer:
 * - Host-authoritative embedded WebSocket + HTTP server
 * - NSD/mDNS room advertisement and discovery
 * - Native WebSocket client (avoids WebView mixed-content errors)
 */
@CapacitorPlugin(name = "LanMultiplayer")
public class LanMultiplayerPlugin extends Plugin {

    private LanServer server;
    private LanClient client;
    private LanDiscovery discovery;

    @Override
    public void load() {
        discovery = new LanDiscovery(
            getContext(),
            new LanDiscovery.Listener() {
                @Override
                public void onRoomFound(String serviceName, String host, int port, String code, String roomName, int playerCount, String maturity, boolean locked) {
                    JSObject data = new JSObject();
                    data.put("serviceName", serviceName);
                    data.put("host", host);
                    data.put("port", port);
                    data.put("code", code);
                    data.put("roomName", roomName);
                    data.put("playerCount", playerCount);
                    data.put("maturity", maturity);
                    data.put("locked", locked);
                    notifyListeners("roomFound", data);
                }

                @Override
                public void onRoomLost(String serviceName) {
                    JSObject data = new JSObject();
                    data.put("serviceName", serviceName);
                    notifyListeners("roomLost", data);
                }
            }
        );

        server = new LanServer(
            new LanServer.Listener() {
                @Override
                public void onClientConnected(String clientId, String remoteIp) {
                    JSObject data = new JSObject();
                    data.put("clientId", clientId);
                    data.put("remoteIp", remoteIp);
                    notifyListeners("clientConnected", data);
                }

                @Override
                public void onClientMessage(String clientId, String message) {
                    JSObject data = new JSObject();
                    data.put("clientId", clientId);
                    data.put("message", message);
                    notifyListeners("clientMessage", data);
                }

                @Override
                public void onClientDisconnected(String clientId, String reason) {
                    JSObject data = new JSObject();
                    data.put("clientId", clientId);
                    data.put("reason", reason);
                    notifyListeners("clientDisconnected", data);
                }

                @Override
                public void onServerError(String message) {
                    JSObject data = new JSObject();
                    data.put("message", message);
                    notifyListeners("networkError", data);
                }
            }
        );

        client = new LanClient(
            new LanClient.Listener() {
                @Override
                public void onOpen() {
                    JSObject data = new JSObject();
                    data.put("state", "connected");
                    notifyListeners("clientState", data);
                }

                @Override
                public void onMessage(String text) {
                    JSObject data = new JSObject();
                    data.put("message", text);
                    notifyListeners("serverMessage", data);
                }

                @Override
                public void onClose(String reason) {
                    JSObject data = new JSObject();
                    data.put("state", "disconnected");
                    data.put("reason", reason);
                    notifyListeners("clientState", data);
                }

                @Override
                public void onError(String message) {
                    JSObject data = new JSObject();
                    data.put("message", message);
                    notifyListeners("networkError", data);
                }
            }
        );
    }

    @Override
    protected void handleOnDestroy() {
        if (server != null) server.stop();
        if (client != null) client.disconnect();
        if (discovery != null) discovery.shutdown();
        super.handleOnDestroy();
    }

    @PluginMethod
    public void getNetworkInfo(PluginCall call) {
        List<String> ips = LanProtocol.getLocalIpv4Addresses();
        JSArray arr = new JSArray();
        for (String ip : ips) arr.put(ip);
        JSObject ret = new JSObject();
        ret.put("ips", arr);
        ret.put("primaryIp", ips.isEmpty() ? "" : ips.get(0));
        call.resolve(ret);
    }

    @PluginMethod
    public void hostStart(PluginCall call) {
        String code = call.getString("code", "");
        String roomName = call.getString("roomName", "After Hours Room");
        int playerCount = call.getInt("playerCount", 1);
        String maturity = call.getString("maturity", "normal");
        boolean locked = Boolean.TRUE.equals(call.getBoolean("locked", false));
        try {
            JSONObject info = new JSONObject();
            info.put("code", code);
            info.put("roomName", roomName);
            info.put("playerCount", playerCount);
            info.put("maturity", maturity);
            info.put("locked", locked);
            info.put("app", "after-hours");
            int port = server.start(info.toString());
            discovery.register(code, roomName, port, playerCount, maturity, locked);
            List<String> ips = LanProtocol.getLocalIpv4Addresses();
            JSArray arr = new JSArray();
            for (String ip : ips) arr.put(ip);
            JSObject ret = new JSObject();
            ret.put("port", port);
            ret.put("primaryIp", ips.isEmpty() ? "" : ips.get(0));
            ret.put("ips", arr);
            call.resolve(ret);
        } catch (Exception e) {
            call.reject("Could not start local room server: " + e.getMessage(), e);
        }
    }

    @PluginMethod
    public void hostUpdateInfo(PluginCall call) {
        String code = call.getString("code", "");
        String roomName = call.getString("roomName", "After Hours Room");
        int playerCount = call.getInt("playerCount", 1);
        String maturity = call.getString("maturity", "normal");
        boolean locked = Boolean.TRUE.equals(call.getBoolean("locked", false));
        try {
            JSONObject info = new JSONObject();
            info.put("code", code);
            info.put("roomName", roomName);
            info.put("playerCount", playerCount);
            info.put("maturity", maturity);
            info.put("locked", locked);
            info.put("app", "after-hours");
            server.updateInfoJson(info.toString());
            if (server.getPort() > 0) {
                discovery.register(code, roomName, server.getPort(), playerCount, maturity, locked);
            }
            call.resolve();
        } catch (Exception e) {
            call.reject("Failed to update room info", e);
        }
    }

    @PluginMethod
    public void hostSendTo(PluginCall call) {
        String clientId = call.getString("clientId", "");
        String message = call.getString("message", "");
        if (!clientId.isEmpty() && !message.isEmpty()) {
            server.sendTo(clientId, message);
        }
        call.resolve();
    }

    @PluginMethod
    public void hostBroadcast(PluginCall call) {
        String message = call.getString("message", "");
        if (!message.isEmpty()) {
            server.broadcast(message);
        }
        call.resolve();
    }

    @PluginMethod
    public void hostKick(PluginCall call) {
        String clientId = call.getString("clientId", "");
        String reason = call.getString("reason", "Removed by host.");
        if (!clientId.isEmpty()) {
            server.kick(clientId, reason);
        }
        call.resolve();
    }

    @PluginMethod
    public void hostStop(PluginCall call) {
        discovery.unregister();
        server.stop();
        call.resolve();
    }

    @PluginMethod
    public void discoverStart(PluginCall call) {
        discovery.startDiscovery();
        call.resolve();
    }

    @PluginMethod
    public void discoverStop(PluginCall call) {
        discovery.stopDiscovery();
        call.resolve();
    }

    @PluginMethod
    public void clientConnect(PluginCall call) {
        String host = call.getString("host", "").trim();
        int port = call.getInt("port", 45877);
        if (host.isEmpty()) {
            call.reject("Host IP address is required.");
            return;
        }
        client.connect(host, port);
        call.resolve();
    }

    @PluginMethod
    public void clientSend(PluginCall call) {
        String message = call.getString("message", "");
        if (!message.isEmpty()) {
            client.send(message);
        }
        call.resolve();
    }

    @PluginMethod
    public void clientDisconnect(PluginCall call) {
        client.disconnect();
        call.resolve();
    }
}
