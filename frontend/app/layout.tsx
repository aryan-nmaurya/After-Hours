import type { Metadata, Viewport } from "next";
import { Bricolage_Grotesque, Figtree } from "next/font/google";
import "./globals.css";
import { AppProviders } from "@/components/providers/AppProviders";

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  variable: "--font-bricolage",
});

const body = Figtree({
  subsets: ["latin"],
  variable: "--font-figtree",
});

// Apply the saved theme before first paint.
const THEME_SCRIPT = `try{var t=JSON.parse(localStorage.getItem("afterhours_ui")).state.theme;if(t)document.documentElement.dataset.theme=t}catch(e){}`;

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
  themeColor: "#140D22",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      data-theme="dark"
      className={`${display.variable} ${body.variable}`}
      suppressHydrationWarning
    >
      <body className="antialiased selection:bg-brand/30">
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
        <AppProviders>{children}</AppProviders>
      </body>
    </html>
  );
}
