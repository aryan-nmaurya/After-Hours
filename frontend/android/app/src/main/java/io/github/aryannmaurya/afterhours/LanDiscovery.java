package io.github.aryannmaurya.afterhours;

import android.content.Context;
import android.net.nsd.NsdManager;
import android.net.nsd.NsdServiceInfo;
import android.net.wifi.WifiManager;
import android.util.Log;
import java.nio.charset.StandardCharsets;
import java.util.Map;

/**
 * Local room registration and discovery using Android NSD (mDNS) over Wi-Fi / hotspot.
 */
final class LanDiscovery {

    interface Listener {
        void onRoomFound(String serviceName, String host, int port, String code, String roomName, int playerCount, String maturity, boolean locked);
        void onRoomLost(String serviceName);
    }

    private static final String TAG = "AfterHoursNSD";
    private static final String SERVICE_TYPE = "_afterhours._tcp.";

    private final Context context;
    private final Listener listener;
    private NsdManager nsdManager;
    private NsdManager.RegistrationListener regListener;
    private NsdManager.DiscoveryListener discListener;
    private WifiManager.MulticastLock multicastLock;

    LanDiscovery(Context context, Listener listener) {
        this.context = context.getApplicationContext();
        this.listener = listener;
        this.nsdManager = (NsdManager) this.context.getSystemService(Context.NSD_SERVICE);
    }

    void register(String code, String roomName, int port, int playerCount, String maturity, boolean locked) {
        unregister();
        if (nsdManager == null) return;
        try {
            NsdServiceInfo info = new NsdServiceInfo();
            info.setServiceName("AfterHours-" + code);
            info.setServiceType(SERVICE_TYPE);
            info.setPort(port);
            info.setAttribute("code", code);
            info.setAttribute("name", roomName.length() > 28 ? roomName.substring(0, 28) : roomName);
            info.setAttribute("players", String.valueOf(playerCount));
            info.setAttribute("maturity", maturity);
            info.setAttribute("locked", locked ? "1" : "0");

            regListener = new NsdManager.RegistrationListener() {
                @Override public void onServiceRegistered(NsdServiceInfo nsdServiceInfo) {
                    Log.i(TAG, "Registered room: " + nsdServiceInfo.getServiceName());
                }
                @Override public void onRegistrationFailed(NsdServiceInfo serviceInfo, int errorCode) {
                    Log.w(TAG, "NSD registration failed: " + errorCode);
                }
                @Override public void onServiceUnregistered(NsdServiceInfo arg0) {}
                @Override public void onUnregistrationFailed(NsdServiceInfo serviceInfo, int errorCode) {}
            };
            nsdManager.registerService(info, NsdManager.PROTOCOL_DNS_SD, regListener);
        } catch (Exception e) {
            Log.w(TAG, "Could not register NSD service", e);
        }
    }

    void unregister() {
        if (nsdManager != null && regListener != null) {
            try {
                nsdManager.unregisterService(regListener);
            } catch (Exception ignored) {
                // Ignore.
            }
        }
        regListener = null;
    }

    void startDiscovery() {
        stopDiscovery();
        if (nsdManager == null) return;
        acquireMulticastLock();
        try {
            discListener = new NsdManager.DiscoveryListener() {
                @Override public void onDiscoveryStarted(String regType) {}
                @Override public void onDiscoveryStopped(String serviceType) {}
                @Override public void onStartDiscoveryFailed(String serviceType, int errorCode) {
                    Log.w(TAG, "NSD startDiscovery failed: " + errorCode);
                }
                @Override public void onStopDiscoveryFailed(String serviceType, int errorCode) {}
                @Override public void onServiceFound(NsdServiceInfo service) {
                    if (!SERVICE_TYPE.equals(service.getServiceType()) && !service.getServiceType().contains("_afterhours._tcp")) {
                        return;
                    }
                    try {
                        nsdManager.resolveService(service, new NsdManager.ResolveListener() {
                            @Override public void onResolveFailed(NsdServiceInfo serviceInfo, int errorCode) {}
                            @Override public void onServiceResolved(NsdServiceInfo resolved) {
                                if (resolved.getHost() == null) return;
                                String host = resolved.getHost().getHostAddress();
                                Map<String, byte[]> attrs = resolved.getAttributes();
                                String code = attr(attrs, "code", resolved.getServiceName().replace("AfterHours-", ""));
                                String roomName = attr(attrs, "name", "After Hours Room");
                                int players = parseInt(attr(attrs, "players", "1"), 1);
                                String maturity = attr(attrs, "maturity", "normal");
                                boolean locked = "1".equals(attr(attrs, "locked", "0"));
                                listener.onRoomFound(resolved.getServiceName(), host, resolved.getPort(), code, roomName, players, maturity, locked);
                            }
                        });
                    } catch (Exception ignored) {
                        // Resolve can throw if called concurrently on older Android versions.
                    }
                }
                @Override public void onServiceLost(NsdServiceInfo service) {
                    listener.onRoomLost(service.getServiceName());
                }
            };
            nsdManager.discoverServices(SERVICE_TYPE, NsdManager.PROTOCOL_DNS_SD, discListener);
        } catch (Exception e) {
            Log.w(TAG, "Could not start NSD discovery", e);
        }
    }

    void stopDiscovery() {
        if (nsdManager != null && discListener != null) {
            try {
                nsdManager.stopServiceDiscovery(discListener);
            } catch (Exception ignored) {
                // Ignore.
            }
        }
        discListener = null;
        releaseMulticastLock();
    }

    void shutdown() {
        unregister();
        stopDiscovery();
    }

    private void acquireMulticastLock() {
        try {
            WifiManager wifi = (WifiManager) context.getSystemService(Context.WIFI_SERVICE);
            if (wifi != null && multicastLock == null) {
                multicastLock = wifi.createMulticastLock("AfterHoursLAN");
                multicastLock.setReferenceCounted(false);
                multicastLock.acquire();
            }
        } catch (Exception ignored) {
            // Optional on hotspots that don't expose multicast lock.
        }
    }

    private void releaseMulticastLock() {
        try {
            if (multicastLock != null && multicastLock.isHeld()) {
                multicastLock.release();
            }
        } catch (Exception ignored) {
            // Ignore.
        }
        multicastLock = null;
    }

    private static String attr(Map<String, byte[]> attrs, String key, String fallback) {
        if (attrs == null || !attrs.containsKey(key) || attrs.get(key) == null) return fallback;
        return new String(attrs.get(key), StandardCharsets.UTF_8);
    }

    private static int parseInt(String val, int fallback) {
        try {
            return Integer.parseInt(val);
        } catch (NumberFormatException e) {
            return fallback;
        }
    }
}
