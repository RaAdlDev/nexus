
export class ApiError extends Error {
  constructor(readonly status: number, message: string) {
    super(message);
  }
}

// Kept in memory only. After a reload, the HttpOnly refresh cookie restores the session.
let accessToken: string | null = null;
let refreshing: Promise<boolean> | null = null;

export const setAccessToken = (token: string | null) => {
  accessToken = token;
};

function send(path: string, body?: unknown, method = body === undefined ? "GET" : "POST") {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
  return fetch(path, { method, headers, body: JSON.stringify(body), signal: AbortSignal.timeout(8000) });
}

/** Get a new access token. Shared, because each refresh token works only once. */
export function refreshSession(): Promise<boolean> {
  const run = async () => {
    const response = await send("/api/v1/auth/refresh", undefined, "POST");
    accessToken = response.ok ? ((await response.json()) as { access_token: string }).access_token : null;
    return response.ok;
  };
  // The lock stops two open tabs from using the same cookie at once.
  const locked = async (): Promise<boolean> =>
    navigator.locks ? await navigator.locks.request("nexus-refresh", run) : run();
  refreshing ??= locked()
    .catch(() => false)
    .finally(() => (refreshing = null));
  return refreshing;
}

async function request<T>(path: string, body?: unknown, method?: string): Promise<T> {
  let response = await send(path, body, method);
  if (response.status === 401 && accessToken && (await refreshSession())) {
    response = await send(path, body, method);
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    const message = typeof data?.detail === "string" ? data.detail : "Something went wrong. Try again.";
    throw new ApiError(response.status, message);
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

export const apiGet = <T>(path: string) => request<T>(path);
export const apiPost = <T>(path: string, body?: unknown) => request<T>(path, body, "POST");
