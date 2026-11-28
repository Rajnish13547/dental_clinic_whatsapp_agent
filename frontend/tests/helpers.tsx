import { fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import App from "../src/App";
import type { Button, Campaign, ChatMessage } from "../src/types";

export const BUTTONS: Button[] = [
  { action: "interested", label: "I'm Interested" },
  { action: "not_interested", label: "Not Interested" },
];

export const CAMPAIGNS: Campaign[] = [
  ["checkup-camp", "Free Dental Check-up Camp"],
  ["whitening-offer", "Teeth Whitening Festive Offer"],
  ["braces-aligners", "Braces and Aligners Consultation"],
].map(([id, name]) => ({ id, name, message: `${name} details`, buttons: BUTTONS }));

export function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function clinicMessage(text: string): ChatMessage {
  return {
    id: `msg_${Math.random()}`,
    sender: "clinic",
    type: "text",
    text,
    campaign: null,
    created_at: "2026-11-28T10:15:00Z",
  };
}

export function reply(text: string) {
  return json({
    session_reset: false,
    active_campaign_id: null,
    fallback: false,
    replies: [clinicMessage(text)],
  });
}

type Handler = (url: string, init: RequestInit) => Promise<Response>;

/** Replaces the backend. Each endpoint has its own mock so a test can change one. */
export function stubApi() {
  let sent = 0;
  const chat = vi.fn<Handler>(async () => reply("Sure."));
  const list = vi.fn<Handler>(async () => json({ campaigns: CAMPAIGNS }));
  const health = vi.fn<Handler>(async () => json({ status: "ok", model_configured: true }));
  const send = vi.fn<Handler>(async (url) => {
    const campaign = CAMPAIGNS.find((c) => url.endsWith(`/campaigns/${c.id}/send`))!;
    const message: ChatMessage = {
      ...clinicMessage(campaign.message),
      type: "campaign",
      campaign: { id: campaign.id, campaign_message_id: `cm_${++sent}`, buttons: BUTTONS },
    };
    return json({ session_reset: false, active_campaign_id: campaign.id, message });
  });
  vi.stubGlobal("fetch", (url: string, init: RequestInit) => {
    if (url.endsWith("/health")) return health(url, init);
    if (url.endsWith("/campaigns")) return list(url, init);
    if (url.endsWith("/send")) return send(url, init);
    return chat(url, init);
  });
  return { chat, list, send, health };
}

/** Opens the chat. Unless asked to keep it, the opening message is cleared for typing. */
export function openChat({ keepOpening = false } = {}) {
  window.history.pushState({}, "", "/chat");
  render(<App />);
  if (!keepOpening) {
    fireEvent.change(screen.getByRole("textbox", { name: "Message" }), { target: { value: "" } });
  }
  return userEvent.setup();
}

export const panel = () => within(screen.getByRole("complementary", { name: "Send a campaign" }));
export const log = () => within(screen.getByRole("log"));
export const body = (mock: { mock: { calls: unknown[][] } }, call: number) =>
  JSON.parse((mock.mock.calls[call][1] as RequestInit).body as string);
