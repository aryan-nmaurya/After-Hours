// Lets the static Android build succeed; the app has no online rooms and never opens this page.
export function generateStaticParams() {
  return process.env.NEXT_PUBLIC_NATIVE === "1" ? [{ code: "_" }] : [];
}

export default function Layout({ children }: { children: React.ReactNode }) {
  return children;
}
