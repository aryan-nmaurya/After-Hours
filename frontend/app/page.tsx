"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

// Client-side, so that the static Android build has a start page.
export default function RootPage() {
  const router = useRouter();
  useEffect(() => {
    router.replace("/home");
  }, [router]);
  return null;
}
