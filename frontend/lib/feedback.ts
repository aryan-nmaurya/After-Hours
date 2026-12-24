/** Haptics and short synthesized sounds. No audio files, so they work offline. */

export type Cue = "tap" | "lock" | "reveal" | "win" | "tick" | "timeup";

const VIBRATION: Record<Cue, number | number[]> = {
  tap: 8,
  lock: 18,
  reveal: [12, 40, 24],
  win: [20, 50, 20, 50, 40],
  tick: 6,
  timeup: [60, 60, 120],
};

/** [frequency Hz, start s, length s] */
const NOTES: Record<Cue, [number, number, number][]> = {
  tap: [[520, 0, 0.04]],
  lock: [[440, 0, 0.06], [660, 0.05, 0.08]],
  reveal: [[392, 0, 0.08], [523, 0.07, 0.08], [659, 0.14, 0.16]],
  win: [[523, 0, 0.1], [659, 0.09, 0.1], [784, 0.18, 0.1], [1047, 0.27, 0.3]],
  tick: [[880, 0, 0.03]],
  timeup: [[330, 0, 0.16], [220, 0.16, 0.3]],
};

let prefs = { sound: true, haptics: true };
let audio: AudioContext | null = null;

export function setFeedbackPrefs(next: { sound: boolean; haptics: boolean }) {
  prefs = next;
}

export function feedback(cue: Cue) {
  // Browsers block vibration and audio until the person has touched the page.
  if (typeof window === "undefined" || navigator.userActivation?.hasBeenActive === false) return;
  if (prefs.haptics) navigator.vibrate?.(VIBRATION[cue]);
  if (!prefs.sound || !window.AudioContext) return;
  audio ??= new AudioContext();
  if (audio.state === "suspended") void audio.resume();
  const now = audio.currentTime;
  for (const [freq, at, length] of NOTES[cue]) {
    const osc = audio.createOscillator();
    const gain = audio.createGain();
    osc.type = "triangle";
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.0001, now + at);
    gain.gain.exponentialRampToValueAtTime(0.12, now + at + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + at + length);
    osc.connect(gain).connect(audio.destination);
    osc.start(now + at);
    osc.stop(now + at + length + 0.02);
  }
}
