import { act, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { guardAgainstDuplicate, loadChat, newChat, saveChat } from "../src/state/session";
import type { UiMessage } from "../src/types";
import { body, json, log, openChat, panel, reply, stubApi } from "./helpers";

const input = () => screen.getByRole("textbox", { name: "Message" });
const bubbles = () => Array.from(document.querySelectorAll(".bubble-text"), (e) => e.textContent);
const closers: (() => void)[] = [];
const settle = () => new Promise((resolve) => setTimeout(resolve, 50));

afterEach(() => closers.splice(0).forEach((close) => close()));

function message(text: string, extra: Partial<UiMessage> = {}): UiMessage {
  return {
    id: text,
    sender: "patient",
    type: "text",
    text,
    campaign: null,
    created_at: "2026-11-28T10:00:00Z",
    ...extra,
  };
}

/** Reloading the page: the app is torn down and started again in the same tab. */
async function reload() {
  const { cleanup } = await import("@testing-library/react");
  cleanup();
  return openChat();
}

describe("tab storage", () => {
  it("keeps the session and messages after a refresh", async () => {
    const api = stubApi();
    const user = openChat();
    await user.type(input(), "Before refresh{Enter}");
    await log().findByText("Sure.");

    const again = await reload();
    expect(bubbles()).toEqual(["Before refresh", "Sure."]);
    await again.type(input(), "After refresh{Enter}");
    await waitFor(() => expect(api.chat).toHaveBeenCalledTimes(2));
    expect(body(api.chat, 1)).toMatchObject({
      expects_history: true,
      session_id: body(api.chat, 0).session_id,
    });
  });

  it("keeps campaign buttons working after a refresh", async () => {
    stubApi();
    const user = openChat();
    await user.click(await panel().findByRole("button", { name: "Free Dental Check-up Camp" }));
    await log().findByText("Free Dental Check-up Camp details");
    await reload();
    expect(log().getByRole("button", { name: "I'm Interested" })).toBeEnabled();
  });

  it("starts empty with a new id in a new tab", () => {
    const first = newChat();
    saveChat({ ...first, messages: [message("hello")], hasHistory: true });
    window.sessionStorage.clear();
    const second = loadChat();
    expect(second.messages).toEqual([]);
    expect(second.hasHistory).toBe(false);
    expect(second.sessionId).not.toBe(first.sessionId);
  });

  it("shows a message that was still being sent as delivered", () => {
    saveChat({ ...newChat(), messages: [message("hi", { status: "sending" })], hasHistory: false });
    expect(loadChat().messages[0].status).toBe("delivered");
  });

  it.each(["not json", "{}", '{"sessionId":"x","messages":"no"}'])(
    "ignores unusable storage: %s",
    (stored) => {
      saveChat(newChat());
      window.sessionStorage.setItem(window.sessionStorage.key(0)!, stored);
      expect(loadChat().messages).toEqual([]);
    },
  );
});

describe("duplicated tab", () => {
  it("tells only the newcomer that the session is taken", async () => {
    const original = vi.fn();
    const copy = vi.fn();
    closers.push(guardAgainstDuplicate("same-session", original, "tab-1"));
    closers.push(guardAgainstDuplicate("same-session", copy, "tab-2"));
    await waitFor(() => expect(copy).toHaveBeenCalled());
    await settle();
    expect(original).not.toHaveBeenCalled();
  });

  it("leaves different sessions alone", async () => {
    const first = vi.fn();
    const second = vi.fn();
    closers.push(guardAgainstDuplicate("session-a", first, "tab-1"));
    closers.push(guardAgainstDuplicate("session-b", second, "tab-2"));
    await settle();
    expect(first).not.toHaveBeenCalled();
    expect(second).not.toHaveBeenCalled();
  });

  it("starts empty with a new session id", async () => {
    const api = stubApi();
    const copied = { ...newChat(), messages: [message("Private words")], hasHistory: true };
    closers.push(guardAgainstDuplicate(copied.sessionId, () => {}, "the-original-tab"));
    saveChat(copied);

    const user = openChat();
    await waitFor(() => expect(bubbles()).toEqual([]));
    await user.clear(input());
    await user.type(input(), "Hi{Enter}");
    await waitFor(() => expect(api.chat).toHaveBeenCalled());
    expect(body(api.chat, 0).session_id).not.toBe(copied.sessionId);
    expect(body(api.chat, 0).expects_history).toBe(false);
  });
});

const NOTICE = "A new chat has started";
const resetReply = async () => {
  const data = await reply("Welcome back.").json();
  return json({ ...data, session_reset: true });
};

describe("lost memory", () => {
  it("shows the notice before the reply and disables earlier buttons", async () => {
    const api = stubApi();
    const user = openChat();
    await user.click(await panel().findByRole("button", { name: "Free Dental Check-up Camp" }));
    await log().findByText("Free Dental Check-up Camp details");
    api.chat.mockImplementation(resetReply);

    await user.type(input(), "Still there?{Enter}");
    await log().findByText("Welcome back.");

    const text = screen.getByRole("log").textContent!;
    expect(text.indexOf(NOTICE)).toBeGreaterThan(text.indexOf("Still there?"));
    expect(text.indexOf(NOTICE)).toBeLessThan(text.indexOf("Welcome back."));
    expect(log().getByRole("button", { name: "I'm Interested" })).toBeDisabled();
  });

  it("shows the notice before a campaign, whose buttons work", async () => {
    const api = stubApi();
    const normal = api.send.getMockImplementation()!;
    api.send.mockImplementation(async (url, init) => {
      const data = await (await normal(url, init)).json();
      return json({ ...data, session_reset: true });
    });
    const user = openChat();
    await user.click(await panel().findByRole("button", { name: "Free Dental Check-up Camp" }));
    await log().findByText("Free Dental Check-up Camp details");
    const text = screen.getByRole("log").textContent!;
    expect(text.indexOf(NOTICE)).toBeLessThan(text.indexOf("Free Dental Check-up Camp details"));
    expect(log().getByRole("button", { name: "I'm Interested" })).toBeEnabled();
  });

  it("is not announced for an ordinary reply", async () => {
    stubApi();
    const user = openChat();
    await user.type(input(), "Hi{Enter}");
    await log().findByText("Sure.");
    expect(log().queryByText(NOTICE)).toBeNull();
  });
});

describe("slow replies", () => {
  it("says it is connecting after five seconds, until the reply arrives", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      const api = stubApi();
      let finish!: (response: Response) => void;
      api.chat.mockReturnValue(new Promise<Response>((resolve) => (finish = resolve)));
      openChat();
      const { fireEvent } = await import("@testing-library/react");
      fireEvent.change(input(), { target: { value: "Hi" } });
      fireEvent.click(screen.getByRole("button", { name: "Send" }));

      await act(() => vi.advanceTimersByTimeAsync(4000));
      expect(screen.queryByText("Connecting to the clinic…")).toBeNull();
      await act(() => vi.advanceTimersByTimeAsync(1500));
      expect(screen.getByText("Connecting to the clinic…")).toBeVisible();

      await act(async () => finish(reply("Here now.")));
      await waitFor(() => expect(screen.queryByText("Connecting to the clinic…")).toBeNull());
    } finally {
      vi.useRealTimers();
    }
  });
});

describe("waking the service", () => {
  it("checks health when the website loads", async () => {
    const api = stubApi();
    const { render } = await import("@testing-library/react");
    const { createElement } = await import("react");
    const { default: App } = await import("../src/App");
    render(createElement(App));
    await waitFor(() => expect(api.health).toHaveBeenCalled());
    expect(api.health.mock.calls[0][0]).toMatch(/\/health$/);
  });
});
