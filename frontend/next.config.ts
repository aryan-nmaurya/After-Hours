import type { NextConfig } from "next";

// The Android build is plain files inside the app; the web build is a server.
const nextConfig: NextConfig =
  process.env.NEXT_PUBLIC_NATIVE === "1"
    ? { output: "export", trailingSlash: true }
    : {
        output: "standalone",
        async headers() {
          return [
            {
              source: "/(.*)",
              headers: [
                { key: "X-Content-Type-Options", value: "nosniff" },
                { key: "X-Frame-Options", value: "DENY" },
                { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
              ],
            },
          ];
        },
      };

export default nextConfig;
