import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import App from "../src/App";
import { body, log, openChat, panel, stubApi } from "./helpers";

const OPENING = "Hello, I would like to make an appointment.";
const input = () => screen.getByRole("textbox", { name: "Message" }) as HTMLInputElement;
const fresh = () => openChat({ keepOpening: true });
const reopen = async (user: ReturnType<typeof userEvent.setup>) => {
  await user.click(screen.getByRole("button", { name: "Close chat" }));
  await user.click(screen.getByRole("link", { name: "Chat with us on WhatsApp" }));
};

describe("opening message", () => {
  it("waits unsent in the box of a new chat, with the cursor at its end", () => {
    const api = stubApi();
    fresh();
    expect(input()).toHaveValue(OPENING);
    expect(input()).toHaveFocus();
    expect(input().selectionStart).toBe(OPENING.length);
    expect(screen.getByRole("button", { name: "Send" })).toBeEnabled();
    expect(api.chat).not.toHaveBeenCalled();
    expect(document.querySelectorAll(".bubble.out")).toHaveLength(0);
  });

  it("is sent with one tap, leaving the box empty", async () => {
    const api = stubApi();
    const user = fresh();
    await user.click(screen.getByRole("button", { name: "Send" }));
    await waitFor(() => expect(api.chat).toHaveBeenCalled());
    expect(body(api.chat, 0)).toMatchObject({ type: "text", text: OPENING });
    expect(input()).toHaveValue("");
  });

  it("can be changed, and the change survives closing the chat", async () => {
    const api = stubApi();
    const user = fresh();
    await user.clear(input());
    await user.type(input(), "Do you open on Sunday?");
    await reopen(user);
    expect(input()).toHaveValue("Do you open on Sunday?");
    await user.type(input(), "{Enter}");
    await waitFor(() => expect(api.chat).toHaveBeenCalled());
    expect(body(api.chat, 0).text).toBe("Do you open on Sunday?");
  });

  it("takes a new line with Shift and Enter, without sending", async () => {
    const api = stubApi();
    const user = fresh();
    await user.keyboard("{Shift>}{Enter}{/Shift}Thank you");
    expect(input().tagName).toBe("TEXTAREA");
    expect(input()).toHaveValue(`${OPENING}\nThank you`);
    expect(api.chat).not.toHaveBeenCalled();
  });

  it("stays cleared once the patient clears it", async () => {
    stubApi();
    const user = fresh();
    await user.clear(input());
    await reopen(user);
    expect(input()).toHaveValue("");
  });

  it("makes way for a campaign", async () => {
    stubApi();
    const user = fresh();
    await user.click(await panel().findByRole("button", { name: "Free Dental Check-up Camp" }));
    await log().findByText("Free Dental Check-up Camp details");
    expect(input()).toHaveValue("");
  });

  it("does not wipe the patient's own words when a campaign arrives", async () => {
    stubApi();
    const user = fresh();
    await user.clear(input());
    await user.type(input(), "My own words");
    await user.click(await panel().findByRole("button", { name: "Free Dental Check-up Camp" }));
    await log().findByText("Free Dental Check-up Camp details");
    expect(input()).toHaveValue("My own words");
  });

  it("is not offered again in a chat that has messages", async () => {
    stubApi();
    const user = fresh();
    await user.click(screen.getByRole("button", { name: "Send" }));
    await log().findByText("Sure.");
    cleanup();
    fresh();
    expect(input()).toHaveValue("");
  });
});

describe("website actions", () => {
  it("opens the chat from Book an appointment and returns focus there", async () => {
    stubApi();
    render(<App />);
    const user = userEvent.setup();
    const book = screen.getByRole("button", { name: "Book an appointment" });
    await user.click(book);
    expect(screen.getByRole("dialog")).toBeVisible();
    expect(input()).toHaveValue(OPENING);
    await user.keyboard("{Escape}");
    expect(screen.getByRole("button", { name: "Book an appointment" })).toHaveFocus();
  });

  it("moves to the message box if the chat is already open", async () => {
    stubApi();
    const user = fresh();
    const length = window.history.length;
    await user.click(screen.getByRole("button", { name: "Book an appointment" }));
    expect(input()).toHaveFocus();
    expect(window.history.length).toBe(length);
  });

  it("offers call and direction links", () => {
    render(<App />);
    for (const name of ["Call the clinic on 73861 02171", "Call 73861 02171"])
      expect(screen.getByRole("link", { name })).toHaveAttribute("href", "tel:+917386102171");
    const directions = screen.getByRole("link", { name: "Get directions" });
    expect(directions).toHaveAttribute("href", "https://maps.app.goo.gl/fiW9HkfxWQ7UdNx67");
    expect(directions).toHaveAttribute("rel", "noreferrer");
  });
});
