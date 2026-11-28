import { screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { body, CAMPAIGNS, json, log, openChat, panel, stubApi } from "./helpers";

const find = (name: string) => panel().findByRole("button", { name });

describe("campaign panel", () => {
  it("offers the three campaigns and a random one, outside the phone", async () => {
    stubApi();
    openChat();
    for (const campaign of CAMPAIGNS) expect(await find(campaign.name)).toBeEnabled();
    expect(await find("Random campaign")).toBeEnabled();
    expect(screen.getByTestId("phone-frame")).not.toContainElement(
      screen.getByRole("complementary", { name: "Send a campaign" }),
    );
  });

  it("can try again when the campaigns do not load", async () => {
    const api = stubApi();
    api.list.mockRejectedValueOnce(new TypeError("down"));
    const user = openChat();
    await user.click(await panel().findByRole("button", { name: "Try again" }));
    expect(await find("Random campaign")).toBeEnabled();
  });

  it("posts a campaign as the clinic with exactly two buttons", async () => {
    const api = stubApi();
    const user = openChat();
    await user.click(await find("Teeth Whitening Festive Offer"));

    expect(await log().findByText("Teeth Whitening Festive Offer details")).toBeVisible();
    expect(log().getAllByRole("button").map((b) => b.textContent)).toEqual([
      "I'm Interested",
      "Not Interested",
    ]);
    expect(api.send.mock.calls[0][0]).toMatch(/\/campaigns\/whitening-offer\/send$/);
    expect(body(api.send, 0)).toMatchObject({ expects_history: false });
    expect(body(api.send, 0).session_id).toMatch(/^[0-9a-f-]{36}$/);
    expect(document.querySelector(".bubble.in")).not.toBeNull();
  });

  it.each([
    [0, "checkup-camp"],
    [0.5, "whitening-offer"],
    [0.99, "braces-aligners"],
  ])("sends a random campaign (%s gives %s)", async (draw, id) => {
    const api = stubApi();
    const user = openChat();
    const random = await find("Random campaign");
    vi.spyOn(Math, "random").mockReturnValue(draw);
    await user.click(random);
    await waitFor(() => expect(api.send).toHaveBeenCalled());
    expect(api.send.mock.calls[0][0]).toContain(`/campaigns/${id}/send`);
  });

  it("disables the buttons of older campaigns", async () => {
    stubApi();
    const user = openChat();
    await user.click(await find("Teeth Whitening Festive Offer"));
    await log().findByText("Teeth Whitening Festive Offer details");
    await user.click(await find("Braces and Aligners Consultation"));
    await log().findByText("Braces and Aligners Consultation details");

    const buttons = log().getAllByRole("button");
    expect(buttons).toHaveLength(4);
    expect(buttons.map((b) => (b as HTMLButtonElement).disabled)).toEqual([true, true, false, false]);
  });

  it("is disabled while a campaign is being sent", async () => {
    const api = stubApi();
    let finish!: (response: Response) => void;
    api.send.mockReturnValue(new Promise<Response>((resolve) => (finish = resolve)));
    const user = openChat();
    await user.click(await find("Free Dental Check-up Camp"));
    expect(await find("Random campaign")).toBeDisabled();
    finish(json({ error: { code: "server_error", message: "x" } }, 500));
    await waitFor(async () => expect(await find("Random campaign")).toBeEnabled());
    expect(log().getByText(/\+91 73861 02171/)).toBeVisible();
  });

  it("opens and closes from the Campaigns bar", async () => {
    stubApi();
    const user = openChat();
    const toggle = await panel().findByRole("button", { name: "Campaigns" });
    expect(toggle).toHaveAttribute("aria-expanded", "false");
    await user.click(toggle);
    expect(toggle).toHaveAttribute("aria-expanded", "true");
    await user.click(await find("Free Dental Check-up Camp"));
    expect(toggle).toHaveAttribute("aria-expanded", "false");
  });
});
