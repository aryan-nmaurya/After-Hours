import type { Metadata, Viewport } from "next";
import { Inter, Space_Grotesk } from "next/font/google";
import "./globals.css";
import { AppProviders } from "@/components/providers/AppProviders";

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-space-grotesk",
});

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: {
    default: "After Hours",
    template: "%s · After Hours",
  },
  description:
    "Relationship-aware social party games for friends, couples, families, and college nights.",
  applicationName: "After Hours",
  appleWebApp: {
    capable: true,
    statusBarStyle: "black-translucent",
    title: "After Hours",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#0D0D14",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      data-theme="dark"
      className={`${spaceGrotesk.variable} ${inter.variable}`}
      suppressHydrationWarning
    >
      <body className="antialiased selection:bg-violet-500/30">
        <AppProviders>{children}</AppProviders>
      </body>
    </html>
  );
}
