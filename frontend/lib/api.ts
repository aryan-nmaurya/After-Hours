export function getApiBaseUrl(): string {
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL;
  }
  if (typeof window !== "undefined") {
    return `${window.location.protocol}//${window.location.hostname}:8000/api/v1`;
  }
  return "http://localhost:8000/api/v1";
}

function getCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie
    .split("; ")
    .find((row) => row.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.split("=")[1]) : null;
}

export class ApiError extends Error {
  status: number;
  code: string;
  details: unknown;

  constructor(status: number, code: string, message: string, details?: unknown) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

let bootstrapPromise: Promise<void> | null = null;
let bootstrapped = false;

/** Call after deleting the workspace so the next request creates a new guest. */
export function resetWorkspace(): void {
  bootstrapped = false;
}

export async function ensureWorkspaceReady(): Promise<void> {
  if (typeof window === "undefined" || bootstrapped) return;
  if (!bootstrapPromise) {
    bootstrapPromise = fetch(`${getApiBaseUrl()}/auth/me/`, {
      credentials: "include",
    })
      .then((res) => {
        if (res.ok) bootstrapped = true;
      })
      .catch(() => undefined)
      .finally(() => {
        bootstrapPromise = null;
      });
  }
  await bootstrapPromise;
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit & { roomToken?: string } = {}
): Promise<T> {
  const isBootstrap = path.startsWith("/auth/me") || path.startsWith("/health");
  if (!isBootstrap && !options.roomToken) {
    await ensureWorkspaceReady();
  }

  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (options.roomToken) {
    headers.set("X-Room-Participant-Token", options.roomToken);
  }
  if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
    const csrf = getCookie("csrftoken");
    if (csrf) {
      headers.set("X-CSRFToken", csrf);
    }
  }

  const res = await fetch(`${getApiBaseUrl()}${path}`, {
    ...options,
    headers,
    credentials: "include",
  });

  if (res.status === 204) {
    return undefined as T;
  }

  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const err = body?.error;
    throw new ApiError(
      res.status,
      err?.code || "API_ERROR",
      // Some views answer with a bare {detail} instead of the {error} envelope.
      err?.message || body?.detail || `Request failed (${res.status})`,
      err?.details ?? body
    );
  }

  return body as T;
}
