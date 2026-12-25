"use client";

import { Camera, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Button, Notice } from "@/components/ui";

interface BarcodeDetectorLike {
  detect(source: HTMLVideoElement): Promise<{ rawValue?: string }[]>;
}

interface QrScannerProps {
  onScan: (rawValue: string) => void;
  onClose: () => void;
}

/**
 * Lightweight camera QR scanner using the platform BarcodeDetector API when available.
 * Fails gracefully to manual IP/invite entry on devices without BarcodeDetector or camera permission.
 */
export function QrScanner({ onScan, onClose }: QrScannerProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [error, setError] = useState<string | null>(null);
  const scanned = useRef(false);

  useEffect(() => {
    let active = true;
    let stream: MediaStream | null = null;
    let timer: ReturnType<typeof setInterval> | null = null;

    const start = async () => {
      const Detector = (window as unknown as { BarcodeDetector?: new (opts: { formats: string[] }) => BarcodeDetectorLike }).BarcodeDetector;
      if (!Detector) {
        setError("Camera QR scan is not supported on this phone. Enter the host IP and room code instead.");
        return;
      }
      if (!navigator.mediaDevices?.getUserMedia) {
        setError("Camera access is not available here. Enter the host IP and room code instead.");
        return;
      }
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
        if (!active) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        const video = videoRef.current;
        if (!video) return;
        video.srcObject = stream;
        await video.play();
        const detector = new Detector({ formats: ["qr_code"] });
        timer = setInterval(async () => {
          if (!active || scanned.current || !videoRef.current) return;
          try {
            const codes = await detector.detect(videoRef.current);
            const value = codes.find((c) => c.rawValue)?.rawValue;
            if (value) {
              scanned.current = true;
              onScan(value);
            }
          } catch {
            // Keep scanning.
          }
        }, 300);
      } catch {
        setError("Camera permission denied. Enter the host IP and room code instead.");
      }
    };

    void start();
    return () => {
      active = false;
      if (timer) clearInterval(timer);
      stream?.getTracks().forEach((t) => t.stop());
    };
  }, [onScan]);

  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center gap-4 bg-black/90 p-5 text-white">
      <div className="flex w-full max-w-sm items-center justify-between">
        <span className="inline-flex items-center gap-2 font-extrabold">
          <Camera className="h-5 w-5" aria-hidden /> Scan host QR code
        </span>
        <button
          type="button"
          aria-label="Close scanner"
          onClick={onClose}
          className="flex h-10 w-10 items-center justify-center rounded-full bg-white/15"
        >
          <X className="h-5 w-5" />
        </button>
      </div>
      {error ? (
        <div className="w-full max-w-sm space-y-3">
          <Notice>{error}</Notice>
          <Button variant="secondary" className="w-full" onClick={onClose}>
            Use manual join
          </Button>
        </div>
      ) : (
        <div className="relative w-full max-w-sm overflow-hidden rounded-3xl bg-black ring-4 ring-white/25">
          <video ref={videoRef} playsInline muted className="aspect-square w-full object-cover" />
          <div className="pointer-events-none absolute inset-10 rounded-2xl border-4 border-brand/80" />
        </div>
      )}
    </div>
  );
}
