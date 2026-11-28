import { waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { body, json, log, openChat, panel, reply, stubApi } from "./helpers";

async function withCampaign() {
  const api = stubApi();
  const user = openChat();
  await user.click(await panel().findByRole("button", { name: "Teeth Whitening Festive Offer" }));
  await log().findByText("Teeth Whitening Festive Offer details");
  const button = (name: string) => log().getByRole("button", { name });
  return { api, user, button };
}

const patientBubbles = () =>
  Array.from(document.querySelectorAll(".bubble.out .bubble-text"), (e) => e.textContent);

describe("reply buttons", () => {
  it.each([
    ["I'm Interested", "interested"],
    ["Not Interested", "not_interested"],
  ])("tapping %s shows it as the patient's bubble and sends the tap", async (label, action) => {
    const { api, user, button } = await withCampaign();
    api.chat.mockImplementation(async () => reply("Noted, thank you."));

    await user.click(button(label));

    expect(patientBubbles()).toEqual([label]);
    expect(await log().findByText("Noted, thank you.")).toBeVisible();
    expect(body(api.chat, 0)).toMatchObject({
      type: "button",
      expects_history: true,
      button: { campaign_id: "whitening-offer", campaign_message_id: "cm_1", action },
    });
    expect(body(api.chat, 0).session_id).toBe(body(api.send, 0).session_id);
  });

  it("is disabled while the reply is on its way, then works again", async () => {
    const { api, user, button } = await withCampaign();
    let finish!: (response: Response) => void;
    api.chat.mockReturnValue(new Promise<Response>((resolve) => (finish = resolve)));

    await user.click(button("I'm Interested"));
    expect(button("I'm Interested")).toBeDisabled();
    expect(button("Not Interested")).toBeDisabled();

    finish(reply("Here are the options."));
    await waitFor(() => expect(button("Not Interested")).toBeEnabled());
  });

  it("explains a tap on a campaign that is no longer active", async () => {
    const { api, user, button } = await withCampaign();
    api.chat.mockImplementation(async () =>
      json({ error: { code: "stale_button", message: "This campaign message is no longer active." } }, 409),
    );
    await user.click(button("I'm Interested"));
    expect(await log().findByText("This campaign message is no longer active.")).toBeVisible();
  });

  it("shows the fallback when the tap cannot be sent", async () => {
    const { api, user, button } = await withCampaign();
    api.chat.mockRejectedValue(new TypeError("down"));
    await user.click(button("Not Interested"));
    expect(await log().findByText(/\+91 73861 02171/)).toBeVisible();
  });
});
