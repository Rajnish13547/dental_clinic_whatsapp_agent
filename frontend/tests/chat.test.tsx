import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import App from "../src/App";
import { body, openChat, reply, stubApi } from "./helpers";

/** Stands in for POST /chat; the campaign list is answered separately. */
function stubFetch() {
  return stubApi().chat;
}

const input = () => screen.getByRole("textbox", { name: "Message" });
describe("website to chat", () => {
  it("opens the chat with one tap on the WhatsApp icon", async () => {
    render(<App />);
    const user = userEvent.setup();
    expect(screen.getByRole("heading", { level: 1, name: /Srishti Dental Clinic/ })).toBeVisible();
    expect(document.body).not.toHaveTextContent(/demo|sample/i);

    await user.click(screen.getByRole("link", { name: "Chat with us on WhatsApp" }));

    expect(window.location.pathname).toBe("/chat");
    expect(input()).toHaveFocus();
  });

  it("keeps the website visible and usable while the chat is open", async () => {
    render(<App />);
    const user = userEvent.setup();
    await user.click(screen.getByRole("link", { name: "Chat with us on WhatsApp" }));

    expect(screen.getByRole("dialog", { name: "Chat with Srishti Dental Clinic" })).toBeVisible();
    expect(screen.getByRole("heading", { level: 1, name: /Srishti Dental Clinic/ })).toBeVisible();
    expect(screen.getByRole("table", { name: "Opening hours" })).toBeVisible();
    // The floating button would sit under the chat, so it is taken away.
    expect(screen.queryByRole("link", { name: "Chat with us on WhatsApp" })).toBeNull();
    expect(screen.getByRole("dialog")).not.toHaveAttribute("aria-modal", "true");
  });

  it("does not move the page when the chat opens or closes", async () => {
    render(<App />);
    const user = userEvent.setup();
    const scroll = vi.spyOn(window, "scrollTo");
    await user.click(screen.getByRole("link", { name: "Chat with us on WhatsApp" }));
    await user.click(screen.getByRole("button", { name: "Close chat" }));
    expect(scroll).not.toHaveBeenCalled();
  });

  it.each(["the back arrow", "the Escape key"])("closes with %s", async (way) => {
    const user = openChat();
    if (way === "the back arrow") await user.click(screen.getByRole("button", { name: "Close chat" }));
    else await user.keyboard("{Escape}");

    expect(window.location.pathname).toBe("/");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(screen.getByRole("link", { name: "Chat with us on WhatsApp" })).toHaveFocus();
  });

  it("keeps the conversation when the chat is closed and opened again", async () => {
    stubFetch().mockImplementation(async () => reply("Sure."));
    const user = openChat();
    await user.type(input(), "Hello{Enter}");
    await screen.findByText("Sure.");
    await user.click(screen.getByRole("button", { name: "Close chat" }));
    await user.click(screen.getByRole("link", { name: "Chat with us on WhatsApp" }));
    expect(screen.getByText("Hello")).toBeVisible();
    expect(screen.getByText("Sure.")).toBeVisible();
  });

  it("opens over the website when /chat is loaded directly", () => {
    openChat();
    expect(screen.getByRole("dialog")).toBeVisible();
    expect(screen.getByRole("heading", { level: 2, name: "Our services" })).toBeVisible();
  });

  it("lets visitors call the clinic", () => {
    render(<App />);
    expect(screen.getByRole("link", { name: "73861 02171" })).toHaveAttribute("href", "tel:+917386102171");
    expect(screen.getByRole("link", { name: "040 484 431 46" })).toHaveAttribute("href", "tel:+914048443146");
  });

  it("shows the published hours", () => {
    render(<App />);
    expect(screen.getByText("Monday").closest("tr")).toHaveTextContent("Closed");
    expect(screen.getByText("Sunday").closest("tr")).toHaveTextContent("11:00 AM to 5:00 PM");
  });
});

describe("chat screen", () => {
  it("shows the clinic header and no test wording", () => {
    openChat();
    const phone = screen.getByTestId("phone-frame");
    expect(within(phone).getByText("Srishti Dental Clinic")).toBeVisible();
    expect(within(phone).getByText("Business account")).toBeVisible();
    expect(document.body).not.toHaveTextContent(/demo|sample/i);
  });

  it("cannot send an empty message", async () => {
    const fetchMock = stubFetch();
    const user = openChat();
    expect(screen.queryByRole("button", { name: "Send" })).toBeNull();
    await user.type(input(), "   {Enter}");
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("shows the bubble, typing indicator, reply and blue ticks", async () => {
    const fetchMock = stubFetch();
    let answer!: (response: Response) => void;
    fetchMock.mockReturnValue(new Promise<Response>((resolve) => (answer = resolve)));
    const user = openChat();

    await user.type(input(), "When are you open?");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(screen.getByText("When are you open?")).toBeVisible();
    expect(input()).toHaveValue("");
    expect(screen.getByLabelText("Srishti Dental Clinic is typing")).toBeVisible();
    expect(screen.getByText("typing…")).toBeVisible();
    expect(screen.getByRole("img", { name: /Sending|Delivered/ })).toBeVisible();

    answer(reply("We are closed on Mondays."));

    expect(await screen.findByText("We are closed on Mondays.")).toBeVisible();
    expect(screen.queryByLabelText("Srishti Dental Clinic is typing")).toBeNull();
    expect(screen.getByRole("img", { name: "Read" })).toBeVisible();
  });

  it("sends the session fields and keeps one session id", async () => {
    const fetchMock = stubFetch();
    fetchMock.mockImplementation(async () => reply("Sure."));
    const user = openChat();

    await user.type(input(), "First{Enter}");
    await screen.findByText("Sure.");
    await user.type(input(), "Second{Enter}");
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));

    const [first, second] = [body(fetchMock, 0), body(fetchMock, 1)];
    expect(fetchMock.mock.calls[0][0]).toMatch(/\/chat$/);
    expect(first).toMatchObject({ type: "text", text: "First", expects_history: false });
    expect(first.session_id).toMatch(/^[0-9a-f-]{36}$/);
    expect(second).toMatchObject({ expects_history: true, session_id: first.session_id });
  });

  it("renders WhatsApp formatting and never raw HTML", async () => {
    stubFetch().mockImplementation(async () =>
      reply("*Bold* and _italic_ <img src=x onerror=alert(1)>\nfile_name_here"),
    );
    const user = openChat();
    await user.type(input(), "Hi{Enter}");

    expect((await screen.findByText("Bold")).tagName).toBe("STRONG");
    expect(screen.getByText("italic").tagName).toBe("EM");
    expect(screen.getByText(/<img src=x onerror=alert\(1\)>/)).toBeVisible();
    expect(screen.getByText(/file_name_here/)).toBeVisible();
    expect(document.querySelector("img[src='x']")).toBeNull();
  });

  it("shows a polite fallback with the clinic number when the request fails", async () => {
    stubFetch().mockRejectedValue(new TypeError("network down"));
    const user = openChat();
    await user.type(input(), "Hi{Enter}");

    expect(await screen.findByText(/\+91 73861 02171/)).toBeVisible();
    expect(screen.queryByText(/network down/)).toBeNull();
    expect(screen.queryByLabelText("Srishti Dental Clinic is typing")).toBeNull();
  });

  it("limits messages to 1,000 characters and counts near the limit", () => {
    openChat();
    expect(input()).toHaveAttribute("maxlength", "1000");
    fireEvent.change(input(), { target: { value: "a".repeat(899) } });
    expect(screen.queryByText("899/1000")).toBeNull();
    fireEvent.change(input(), { target: { value: "a".repeat(900) } });
    expect(screen.getByText("900/1000")).toBeVisible();
  });
});
