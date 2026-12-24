import type { User } from "../types/auth";
import { apiGet, apiPost, refreshSession, setAccessToken } from "./api-client";

const base = "/api/v1/auth";

export async function login(email: string, password: string): Promise<User> {
  const { access_token } = await apiPost<{ access_token: string }>(`${base}/login`, { email, password });
  setAccessToken(access_token);
  return apiGet<User>(`${base}/me`);
}

export async function register(data: { full_name: string; email: string; password: string }) {
  await apiPost(`${base}/register`, data);
  return login(data.email, data.password);
}

export async function restore(): Promise<User | null> {
  return (await refreshSession()) ? apiGet<User>(`${base}/me`) : null;
}

export async function logout() {
  await apiPost(`${base}/logout`);
  setAccessToken(null);
}
