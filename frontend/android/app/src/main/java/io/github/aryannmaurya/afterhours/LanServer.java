package io.github.aryannmaurya.afterhours;

import android.util.Log;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import org.json.JSONObject;

/**
 * Host-authoritative local Wi-Fi / hotspot HTTP + RFC 6455 WebSocket server.
 * Zero internet, zero cloud — binds only while the host room is open.
 */
final class LanServer {

    interface Listener {
        void onClientConnected(String clientId, String remoteIp);
        void onClientMessage(String clientId, String message);
        void onClientDisconnected(String clientId, String reason);
        void onServerError(String message);
    }

    private static final String TAG = "AfterHoursLAN";
    private static final int DEFAULT_PORT = 45877;
    private static final int MAX_MESSAGES_PER_WINDOW = 50;
    private static final long RATE_WINDOW_MS = 5000L;

    private final Listener listener;
    private final AtomicBoolean running = new AtomicBoolean(false);
    private final ConcurrentHashMap<String, ClientConn> clients = new ConcurrentHashMap<>();
    private final AtomicInteger idSeq = new AtomicInteger(1);

    private ServerSocket serverSocket;
    private ExecutorService pool;
    private ScheduledExecutorService heartbeats;
    private volatile String infoJson = "{}";
    private volatile int boundPort = -1;

    LanServer(Listener listener) {
        this.listener = listener;
    }

    synchronized int start(String initialInfoJson) throws IOException {
        stop();
        this.infoJson = initialInfoJson;
        ServerSocket sock = new ServerSocket();
        sock.setReuseAddress(true);
        try {
            sock.bind(new InetSocketAddress((InetAddress) null, DEFAULT_PORT), 32);
        } catch (IOException busy) {
            sock.bind(new InetSocketAddress((InetAddress) null, 0), 32);
        }
        serverSocket = sock;
        boundPort = sock.getLocalPort();
        running.set(true);
        pool = Executors.newCachedThreadPool();
        heartbeats = Executors.newSingleThreadScheduledExecutor();
        heartbeats.scheduleAtFixedRate(this::pingAll, 10, 10, TimeUnit.SECONDS);
        pool.execute(this::acceptLoop);
        Log.i(TAG, "LAN server listening on port " + boundPort);
        return boundPort;
    }

    int getPort() {
        return boundPort;
    }

    void updateInfoJson(String json) {
        this.infoJson = json != null ? json : "{}";
    }

    void sendTo(String clientId, String text) {
        ClientConn conn = clients.get(clientId);
        if (conn == null) return;
        pool.execute(() -> {
            try {
                LanProtocol.sendText(conn.out, text, false);
            } catch (IOException e) {
                conn.close("send_failed");
            }
        });
    }

    void broadcast(String text) {
        for (ClientConn conn : clients.values()) {
            pool.execute(() -> {
                try {
                    LanProtocol.sendText(conn.out, text, false);
                } catch (IOException e) {
                    conn.close("send_failed");
                }
            });
        }
    }

    void kick(String clientId, String reason) {
        ClientConn conn = clients.remove(clientId);
        if (conn == null) return;
        pool.execute(() -> {
            try {
                JSONObject bye = new JSONObject();
                bye.put("type", "kicked");
                bye.put("reason", reason != null ? reason : "Removed by host.");
                LanProtocol.sendText(conn.out, bye.toString(), false);
            } catch (Exception ignored) {
                // Closing next anyway.
            } finally {
                conn.close("kicked");
            }
        });
    }

    synchronized void stop() {
        running.set(false);
        for (ClientConn conn : clients.values()) {
            conn.close("server_stopped");
        }
        clients.clear();
        if (heartbeats != null) {
            heartbeats.shutdownNow();
            heartbeats = null;
        }
        if (serverSocket != null) {
            try {
                serverSocket.close();
            } catch (IOException ignored) {
                // Ignore close errors.
            }
            serverSocket = null;
        }
        if (pool != null) {
            pool.shutdownNow();
            pool = null;
        }
        boundPort = -1;
    }

    private void pingAll() {
        long now = System.currentTimeMillis();
        for (ClientConn conn : clients.values()) {
            if (now - conn.lastSeen > 35000L) {
                conn.close("timeout");
                continue;
            }
            try {
                LanProtocol.writeFrame(conn.out, LanProtocol.OP_PING, new byte[0], false);
            } catch (IOException e) {
                conn.close("ping_failed");
            }
        }
    }

    private void acceptLoop() {
        while (running.get()) {
            try {
                Socket socket = serverSocket.accept();
                socket.setTcpNoDelay(true);
                socket.setSoTimeout(30000);
                pool.execute(() -> handleSocket(socket));
            } catch (IOException e) {
                if (running.get()) {
                    listener.onServerError("Network accept error: " + e.getMessage());
                }
                break;
            }
        }
    }

    private void handleSocket(Socket socket) {
        try {
            InputStream in = socket.getInputStream();
            OutputStream out = socket.getOutputStream();
            String rawHeaders = LanProtocol.readHttpHeaders(in);
            if (rawHeaders == null) {
                socket.close();
                return;
            }
            String[] lines = rawHeaders.split("\r\n");
            if (lines.length == 0) {
                socket.close();
                return;
            }
            String[] requestLine = lines[0].split(" ");
            if (requestLine.length < 2) {
                socket.close();
                return;
            }
            String method = requestLine[0];
            String path = requestLine[1].split("\\?")[0];
            Map<String, String> headers = new HashMap<>();
            for (int i = 1; i < lines.length; i++) {
                int sep = lines[i].indexOf(':');
                if (sep > 0) {
                    headers.put(lines[i].substring(0, sep).trim().toLowerCase(), lines[i].substring(sep + 1).trim());
                }
            }

            if ("OPTIONS".equalsIgnoreCase(method)) {
                sendHttp(out, "204 No Content", "text/plain", "");
                socket.close();
                return;
            }

            if ("GET".equalsIgnoreCase(method) && "/health".equals(path)) {
                sendHttp(out, "200 OK", "application/json", "{\"ok\":true,\"app\":\"after-hours\"}");
                socket.close();
                return;
            }

            if ("GET".equalsIgnoreCase(method) && "/info".equals(path)) {
                sendHttp(out, "200 OK", "application/json", infoJson);
                socket.close();
                return;
            }

            String upgrade = headers.get("upgrade");
            String wsKey = headers.get("sec-websocket-key");
            if ("GET".equalsIgnoreCase(method) && "/ws".equals(path) && upgrade != null && upgrade.equalsIgnoreCase("websocket") && wsKey != null) {
                String accept = LanProtocol.computeAcceptKey(wsKey);
                String response = "HTTP/1.1 101 Switching Protocols\r\n"
                    + "Upgrade: websocket\r\n"
                    + "Connection: Upgrade\r\n"
                    + "Sec-WebSocket-Accept: " + accept + "\r\n\r\n";
                synchronized (out) {
                    out.write(response.getBytes(StandardCharsets.ISO_8859_1));
                    out.flush();
                }
                socket.setSoTimeout(0);
                runWebSocket(socket, in, out);
                return;
            }

            sendHttp(out, "404 Not Found", "application/json", "{\"error\":\"not_found\"}");
            socket.close();
        } catch (Exception e) {
            try {
                socket.close();
            } catch (IOException ignored) {
                // Ignore.
            }
        }
    }

    private void runWebSocket(Socket socket, InputStream in, OutputStream out) {
        String clientId = "c" + idSeq.getAndIncrement();
        String remoteIp = socket.getInetAddress() != null ? socket.getInetAddress().getHostAddress() : "";
        ClientConn conn = new ClientConn(clientId, socket, out);
        clients.put(clientId, conn);
        listener.onClientConnected(clientId, remoteIp);
        String reason = "closed";
        try {
            while (running.get() && !conn.closed.get()) {
                LanProtocol.Frame frame = LanProtocol.readFrame(in);
                if (frame == null) break;
                conn.lastSeen = System.currentTimeMillis();
                if (frame.opcode == LanProtocol.OP_CLOSE) {
                    reason = "client_closed";
                    break;
                } else if (frame.opcode == LanProtocol.OP_PING) {
                    LanProtocol.writeFrame(out, LanProtocol.OP_PONG, frame.payload, false);
                } else if (frame.opcode == LanProtocol.OP_PONG) {
                    // Heartbeat updated above.
                } else if (frame.opcode == LanProtocol.OP_TEXT) {
                    if (!conn.allowMessage()) {
                        reason = "rate_limited";
                        break;
                    }
                    listener.onClientMessage(clientId, frame.text());
                }
            }
        } catch (IOException e) {
            reason = e.getMessage() != null ? e.getMessage() : "io_error";
        } finally {
            clients.remove(clientId);
            conn.close(reason);
        }
    }

    private void sendHttp(OutputStream out, String status, String contentType, String body) throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        String res = "HTTP/1.1 " + status + "\r\n"
            + "Content-Type: " + contentType + "; charset=utf-8\r\n"
            + "Content-Length: " + bytes.length + "\r\n"
            + "Access-Control-Allow-Origin: *\r\n"
            + "Access-Control-Allow-Headers: Content-Type\r\n"
            + "Connection: close\r\n\r\n";
        synchronized (out) {
            out.write(res.getBytes(StandardCharsets.ISO_8859_1));
            if (bytes.length > 0) out.write(bytes);
            out.flush();
        }
    }

    private final class ClientConn {
        final String id;
        final Socket socket;
        final OutputStream out;
        final AtomicBoolean closed = new AtomicBoolean(false);
        volatile long lastSeen = System.currentTimeMillis();
        long windowStart = System.currentTimeMillis();
        int windowCount = 0;

        ClientConn(String id, Socket socket, OutputStream out) {
            this.id = id;
            this.socket = socket;
            this.out = out;
        }

        synchronized boolean allowMessage() {
            long now = System.currentTimeMillis();
            if (now - windowStart > RATE_WINDOW_MS) {
                windowStart = now;
                windowCount = 0;
            }
            windowCount++;
            return windowCount <= MAX_MESSAGES_PER_WINDOW;
        }

        void close(String reason) {
            if (!closed.compareAndSet(false, true)) return;
            clients.remove(id);
            try {
                socket.close();
            } catch (IOException ignored) {
                // Ignore.
            }
            listener.onClientDisconnected(id, reason);
        }
    }
}
