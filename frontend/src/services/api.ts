import type {
  ButtonTap,
  CampaignListResponse,
  ChatResponse,
  SendCampaignResponse,
} from "../types";

const BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

// Long enough for a free backend to wake up.
export const REQUEST_TIMEOUT_MS = 75_000;

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch(`${BASE_URL}${path}`, { ...init, signal: controller.signal });
    if (!response.ok) {
      const body = await response.json().catch(() => null);
      throw new ApiError(
        response.status,
        body?.error?.code ?? "server_error",
        body?.error?.message ?? "Request failed",
      );
    }
    return (await response.json()) as T;
  } finally {
    window.clearTimeout(timer);
  }
}

function post<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function sendText(
  sessionId: string,
  text: string,
  expectsHistory: boolean,
): Promise<ChatResponse> {
  return post<ChatResponse>("/chat", {
    session_id: sessionId,
    expects_history: expectsHistory,
    type: "text",
    text,
  });
}

export function tapButton(
  sessionId: string,
  button: ButtonTap,
  expectsHistory: boolean,
): Promise<ChatResponse> {
  return post<ChatResponse>("/chat", {
    session_id: sessionId,
    expects_history: expectsHistory,
    type: "button",
    button,
  });
}

export function getCampaigns(): Promise<CampaignListResponse> {
  return request<CampaignListResponse>("/campaigns");
}

export function sendCampaign(
  campaignId: string,
  sessionId: string,
  expectsHistory: boolean,
): Promise<SendCampaignResponse> {
  return post<SendCampaignResponse>(`/campaigns/${encodeURIComponent(campaignId)}/send`, {
    session_id: sessionId,
    expects_history: expectsHistory,
  });
}

/** Wakes a sleeping service early. Failures do not matter here. */
export function pingHealth(): void {
  request("/health").catch(() => {});
}
