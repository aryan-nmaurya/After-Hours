import type { MetadataRoute } from "next";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "After Hours: Social Party Games",
    short_name: "After Hours",
    description:
      "Relationship-aware social party games with pass-the-phone, mixed rotation, and English prompts.",
    start_url: "/home",
    display: "standalone",
    background_color: "#140d22",
    theme_color: "#140d22",
    icons: [
      { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png", purpose: "any" },
      { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png", purpose: "any" },
      { src: "/icons/maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
