package io.github.aryannmaurya.afterhours;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Pure Java RFC 6455 WebSocket client so joining Android phones connect over ws://ip:port/ws
 * without WebView mixed-content blocks or browser restrictions.
 */
final class LanClient {

    interface Listener {
        void onOpen();
        void onMessage(String text);
        void onClose(String reason);
        void onError(String message);
    }

    private final Listener listener;
    private final AtomicBoolean connected = new AtomicBoolean(false);
    private ExecutorService worker;
    private Socket socket;
    private OutputStream out;

    LanClient(Listener listener) {
        this.listener = listener;
    }

    synchronized void connect(String host, int port) {
        disconnect();
        worker = Executors.newSingleThreadExecutor();
        worker.execute(() -> runClient(host, port));
    }

    private void runClient(String host, int port) {
        String closeReason = "closed";
        try {
            Socket s = new Socket();
            s.setTcpNoDelay(true);
            s.connect(new InetSocketAddress(host, port), 5000);
            socket = s;
            InputStream in = s.getInputStream();
            OutputStream o = s.getOutputStream();
            out = o;

            String wsKey = LanProtocol.randomWebSocketKey();
            String handshake = "GET /ws HTTP/1.1\r\n"
                + "Host: " + host + ":" + port + "\r\n"
                + "Upgrade: websocket\r\n"
                + "Connection: Upgrade\r\n"
                + "Sec-WebSocket-Key: " + wsKey + "\r\n"
                + "Sec-WebSocket-Version: 13\r\n\r\n";
            o.write(handshake.getBytes(StandardCharsets.ISO_8859_1));
            o.flush();

            String headers = LanProtocol.readHttpHeaders(in);
            if (headers == null || !headers.startsWith("HTTP/1.1 101")) {
                listener.onError("Could not connect to host room. Check Wi-Fi or hotspot settings.");
                closeReason = "handshake_failed";
                return;
            }
            String expectedAccept = LanProtocol.computeAcceptKey(wsKey);
            if (!headers.toLowerCase().contains(expectedAccept.toLowerCase())) {
                listener.onError("Host verification failed.");
                closeReason = "bad_accept";
                return;
            }

            connected.set(true);
            listener.onOpen();

            while (connected.get()) {
                LanProtocol.Frame frame = LanProtocol.readFrame(in);
                if (frame == null) break;
                if (frame.opcode == LanProtocol.OP_CLOSE) {
                    closeReason = "host_closed";
                    break;
                } else if (frame.opcode == LanProtocol.OP_PING) {
                    LanProtocol.writeFrame(o, LanProtocol.OP_PONG, frame.payload, true);
                } else if (frame.opcode == LanProtocol.OP_TEXT) {
                    listener.onMessage(frame.text());
                }
            }
        } catch (IOException e) {
            if (connected.get()) {
                closeReason = e.getMessage() != null ? e.getMessage() : "connection_lost";
            } else {
                listener.onError("Could not reach the host phone. Make sure both phones are on the same Wi-Fi or hotspot.");
                closeReason = "connect_failed";
            }
        } finally {
            connected.set(false);
            closeQuietly();
            listener.onClose(closeReason);
        }
    }

    void send(String text) {
        OutputStream o = out;
        if (!connected.get() || o == null) return;
        new Thread(() -> {
            try {
                LanProtocol.sendText(o, text, true);
            } catch (IOException e) {
                connected.set(false);
                closeQuietly();
            }
        }).start();
    }

    synchronized void disconnect() {
        connected.set(false);
        closeQuietly();
        if (worker != null) {
            worker.shutdownNow();
            worker = null;
        }
    }

    private void closeQuietly() {
        Socket s = socket;
        socket = null;
        out = null;
        if (s != null) {
            try {
                s.close();
            } catch (IOException ignored) {
                // Ignore.
            }
        }
    }
}
