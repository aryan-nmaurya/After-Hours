import { useEffect } from "react";

/**
 * Marks <html data-keyboard> while an on-screen keyboard is taking up the screen, so that fixed bars can get
 * out of the way of the field being typed in. A keyboard shows up as the visible height shrinking.
 */
export function useKeyboard() {
  useEffect(() => {
    const view = window.visualViewport;
    let width = 0;
    let tallest = 0;
    let open = false;
    const update = () => {
      const height = view?.height ?? window.innerHeight;
      if (window.innerWidth !== width) {
        width = window.innerWidth; // rotated or resized: learn the full height again
        tallest = 0;
      }
      tallest = Math.max(tallest, height);
      const next = tallest - height > 150;
      document.documentElement.toggleAttribute("data-keyboard", next);
      if (next && !open) {
        // Once the layout has settled, bring the field into the space that is left.
        requestAnimationFrame(() => document.activeElement?.scrollIntoView({ block: "center" }));
      }
      open = next;
    };
    update();
    const target: VisualViewport | Window = view ?? window;
    target.addEventListener("resize", update);
    return () => target.removeEventListener("resize", update);
  }, []);
}
