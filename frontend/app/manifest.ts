import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "After Hours — Social Party Games",
    short_name: "After Hours",
    description:
      "Relationship-aware social party games with pass-the-phone, mixed rotation, and English prompts.",
    start_url: "/home",
    display: "standalone",
    background_color: "#0D0D14",
    theme_color: "#0D0D14",
    icons: [
      {
        src: "/icons/icon-192.svg",
        sizes: "192x192",
        type: "image/svg+xml",
        purpose: "any",
      },
      {
        src: "/icons/icon-512.svg",
        sizes: "512x512",
        type: "image/svg+xml",
        purpose: "maskable",
      },
    ],
  };
}
