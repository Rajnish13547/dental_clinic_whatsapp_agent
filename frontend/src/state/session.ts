// One browser tab is one session. Tab storage survives a refresh and ends with the tab.
import type { UiMessage } from "../types";

const STORAGE_KEY = "srishti-dental-chat";
const CHANNEL_NAME = "srishti-dental-tabs";
const UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;

export interface StoredChat {
  sessionId: string;
  messages: UiMessage[];
  /** True once the service has answered, so it should remember this session. */
  hasHistory: boolean;
}

// crypto.randomUUID needs HTTPS or localhost, so build the id from random bytes instead.
export function newId(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export function newChat(): StoredChat {
  return { sessionId: newId(), messages: [], hasHistory: false };
}

export function loadChat(): StoredChat {
  try {
    const stored = JSON.parse(window.sessionStorage.getItem(STORAGE_KEY) ?? "null");
    if (stored && UUID.test(stored.sessionId) && Array.isArray(stored.messages)) {
      return {
        sessionId: stored.sessionId,
        // A refresh ends any request in flight, so nothing is still sending.
        messages: (stored.messages as UiMessage[]).map((m) =>
          m.status === "sending" ? { ...m, status: "delivered" } : m,
        ),
        hasHistory: stored.hasHistory === true,
      };
    }
  } catch {
    // Storage is blocked or unreadable: start again.
  }
  return newChat();
}

export function saveChat(chat: StoredChat): void {
  try {
    window.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(chat));
  } catch {
    // Storage is blocked or full: the chat still works until the page is refreshed.
  }
}

const PAGE_ID = newId();

type TabMessage =
  | { type: "claim"; sessionId: string; from: string }
  | { type: "taken"; sessionId: string; to: string };

/**
 * Duplicating a tab copies its storage. Each page announces its session; a page already using it
 * answers, and the newcomer is told to start again. Returns a function that stops listening.
 */
export function guardAgainstDuplicate(
  sessionId: string,
  onDuplicate: () => void,
  tabId: string = PAGE_ID,
): () => void {
  if (typeof BroadcastChannel === "undefined") return () => {};
  const channel = new BroadcastChannel(CHANNEL_NAME);
  channel.onmessage = ({ data }: MessageEvent<TabMessage>) => {
    if (data.sessionId !== sessionId) return;
    if (data.type === "claim" && data.from !== tabId) {
      channel.postMessage({ type: "taken", sessionId, to: data.from } satisfies TabMessage);
    } else if (data.type === "taken" && data.to === tabId) {
      onDuplicate();
    }
  };
  channel.postMessage({ type: "claim", sessionId, from: tabId } satisfies TabMessage);
  return () => channel.close();
}
