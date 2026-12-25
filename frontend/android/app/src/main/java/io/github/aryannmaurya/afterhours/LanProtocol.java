package io.github.aryannmaurya.afterhours;

import android.util.Base64;
import java.io.ByteArrayOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Enumeration;
import java.util.List;
import java.util.Locale;

/**
 * Pure Java RFC 6455 WebSocket framing and local Wi-Fi / hotspot IPv4 discovery helpers.
 * Zero third-party dependencies.
 */
final class LanProtocol {

    static final String WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
    static final int MAX_FRAME_BYTES = 64 * 1024;
    static final int OP_CONTINUATION = 0x0;
    static final int OP_TEXT = 0x1;
    static final int OP_CLOSE = 0x8;
    static final int OP_PING = 0x9;
    static final int OP_PONG = 0xA;

    private static final SecureRandom RNG = new SecureRandom();

    private LanProtocol() {}

    static String computeAcceptKey(String clientKey) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-1");
            byte[] digest = md.digest((clientKey.trim() + WS_GUID).getBytes(StandardCharsets.US_ASCII));
            return Base64.encodeToString(digest, Base64.NO_WRAP);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-1 unavailable", e);
        }
    }

    static String randomWebSocketKey() {
        byte[] bytes = new byte[16];
        RNG.nextBytes(bytes);
        return Base64.encodeToString(bytes, Base64.NO_WRAP);
    }

    static String randomToken(int byteLen) {
        byte[] bytes = new byte[byteLen];
        RNG.nextBytes(bytes);
        return Base64.encodeToString(bytes, Base64.URL_SAFE | Base64.NO_WRAP | Base64.NO_PADDING);
    }

    static final class Frame {
        final int opcode;
        final byte[] payload;

        Frame(int opcode, byte[] payload) {
            this.opcode = opcode;
            this.payload = payload;
        }

        String text() {
            return new String(payload, StandardCharsets.UTF_8);
        }
    }

    static void writeFrame(OutputStream out, int opcode, byte[] payload, boolean mask) throws IOException {
        ByteArrayOutputStream buf = new ByteArrayOutputStream(payload.length + 14);
        buf.write(0x80 | (opcode & 0x0F));
        int len = payload.length;
        int maskBit = mask ? 0x80 : 0x00;
        if (len <= 125) {
            buf.write(maskBit | len);
        } else if (len <= 65535) {
            buf.write(maskBit | 126);
            buf.write((len >> 8) & 0xFF);
            buf.write(len & 0xFF);
        } else {
            buf.write(maskBit | 127);
            long longLen = len;
            for (int shift = 56; shift >= 0; shift -= 8) {
                buf.write((int) ((longLen >> shift) & 0xFF));
            }
        }
        if (mask) {
            byte[] maskKey = new byte[4];
            RNG.nextBytes(maskKey);
            buf.write(maskKey);
            for (int i = 0; i < len; i++) {
                buf.write(payload[i] ^ maskKey[i & 3]);
            }
        } else {
            buf.write(payload);
        }
        synchronized (out) {
            out.write(buf.toByteArray());
            out.flush();
        }
    }

    static void sendText(OutputStream out, String text, boolean mask) throws IOException {
        writeFrame(out, OP_TEXT, text.getBytes(StandardCharsets.UTF_8), mask);
    }

    static Frame readFrame(InputStream in) throws IOException {
        int b0 = in.read();
        if (b0 < 0) return null;
        int b1 = in.read();
        if (b1 < 0) throw new EOFException("Truncated WebSocket frame");

        boolean fin = (b0 & 0x80) != 0;
        int opcode = b0 & 0x0F;
        boolean masked = (b1 & 0x80) != 0;
        long len = b1 & 0x7F;
        if (len == 126) {
            len = ((readByte(in) & 0xFF) << 8) | (readByte(in) & 0xFF);
        } else if (len == 127) {
            len = 0;
            for (int i = 0; i < 8; i++) {
                len = (len << 8) | (readByte(in) & 0xFF);
            }
        }
        if (len < 0 || len > MAX_FRAME_BYTES) {
            throw new IOException("WebSocket frame exceeds limit");
        }
        byte[] maskKey = null;
        if (masked) {
            maskKey = readExact(in, 4);
        }
        byte[] payload = readExact(in, (int) len);
        if (maskKey != null) {
            for (int i = 0; i < payload.length; i++) {
                payload[i] = (byte) (payload[i] ^ maskKey[i & 3]);
            }
        }
        if (!fin && opcode == OP_TEXT) {
            ByteArrayOutputStream combined = new ByteArrayOutputStream();
            combined.write(payload);
            while (true) {
                Frame cont = readFrame(in);
                if (cont == null) throw new EOFException("Truncated continuation frame");
                if (combined.size() + cont.payload.length > MAX_FRAME_BYTES) {
                    throw new IOException("Message exceeds limit");
                }
                combined.write(cont.payload);
                if (cont.opcode == OP_CONTINUATION && cont.payload.length >= 0) {
                    break;
                }
            }
            return new Frame(OP_TEXT, combined.toByteArray());
        }
        return new Frame(opcode, payload);
    }

    private static int readByte(InputStream in) throws IOException {
        int b = in.read();
        if (b < 0) throw new EOFException("Unexpected end of stream");
        return b;
    }

    private static byte[] readExact(InputStream in, int length) throws IOException {
        byte[] data = new byte[length];
        int offset = 0;
        while (offset < length) {
            int n = in.read(data, offset, length - offset);
            if (n < 0) throw new EOFException("Unexpected end of stream");
            offset += n;
        }
        return data;
    }

    static String readHttpHeaders(InputStream in) throws IOException {
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        int match = 0;
        while (buf.size() < 16384) {
            int b = in.read();
            if (b < 0) return buf.size() == 0 ? null : buf.toString(StandardCharsets.ISO_8859_1.name());
            buf.write(b);
            if ((match == 0 || match == 2) && b == '\r') {
                match++;
            } else if ((match == 1 || match == 3) && b == '\n') {
                match++;
                if (match == 4) {
                    return buf.toString(StandardCharsets.ISO_8859_1.name());
                }
            } else {
                match = (b == '\r') ? 1 : 0;
            }
        }
        throw new IOException("HTTP headers too large");
    }

    /** Returns local private IPv4 addresses sorted with hotspot/Wi-Fi interfaces first. */
    static List<String> getLocalIpv4Addresses() {
        List<ScoredIp> found = new ArrayList<>();
        try {
            Enumeration<NetworkInterface> ifaces = NetworkInterface.getNetworkInterfaces();
            if (ifaces == null) return Collections.emptyList();
            while (ifaces.hasMoreElements()) {
                NetworkInterface nif = ifaces.nextElement();
                if (!nif.isUp() || nif.isLoopback() || nif.isVirtual()) continue;
                String name = nif.getName().toLowerCase(Locale.US);
                int score = scoreInterface(name);
                if (score <= 0) continue;
                Enumeration<InetAddress> addrs = nif.getInetAddresses();
                while (addrs.hasMoreElements()) {
                    InetAddress addr = addrs.nextElement();
                    if (addr instanceof Inet4Address && !addr.isLoopbackAddress() && addr.isSiteLocalAddress()) {
                        found.add(new ScoredIp(score, addr.getHostAddress()));
                    }
                }
            }
        } catch (Exception ignored) {
            // Return whatever we found.
        }
        Collections.sort(found, (a, b) -> Integer.compare(b.score, a.score));
        List<String> out = new ArrayList<>();
        for (ScoredIp s : found) {
            if (!out.contains(s.ip)) out.add(s.ip);
        }
        return out;
    }

    private static int scoreInterface(String name) {
        // Mobile hotspot AP interfaces first, then Wi-Fi, then USB tethering/ethernet.
        if (name.startsWith("ap") || name.startsWith("swlan") || name.startsWith("softap")) return 100;
        if (name.startsWith("wlan") || name.startsWith("wifi")) return 80;
        if (name.startsWith("rndis") || name.startsWith("eth")) return 50;
        if (name.startsWith("rmnet") || name.startsWith("ccmni") || name.startsWith("pdp") || name.startsWith("tun")) return 0;
        return 10;
    }

    private static final class ScoredIp {
        final int score;
        final String ip;

        ScoredIp(int score, String ip) {
            this.score = score;
            this.ip = ip;
        }
    }
}
