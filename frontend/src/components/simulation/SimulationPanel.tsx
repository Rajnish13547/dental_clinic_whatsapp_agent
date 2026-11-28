import { useState } from "react";

import type { Campaign } from "../../types";

interface Props {
  campaigns: Campaign[];
  failed: boolean;
  busy: boolean;
  onRetry: () => void;
  onSend: (campaignId: string) => void;
  onRandom: () => void;
}

/** Sends campaigns into the chat as if the clinic had sent them. */
export function SimulationPanel({ campaigns, failed, busy, onRetry, onSend, onRandom }: Props) {
  // Only used on small screens, where the list opens from a bar above the chat.
  const [open, setOpen] = useState(false);

  function choose(send: () => void) {
    setOpen(false);
    send();
  }

  return (
    <aside className="campaign-panel" aria-labelledby="campaign-panel-title">
      <button
        type="button"
        className="panel-toggle"
        aria-expanded={open}
        aria-controls="campaign-panel-body"
        onClick={() => setOpen((value) => !value)}
      >
        Campaigns
      </button>
      <div id="campaign-panel-body" className={`panel-body${open ? " open" : ""}`}>
        <h2 id="campaign-panel-title">Send a campaign</h2>
        {campaigns.length > 0 ? (
          <>
            {campaigns.map((campaign) => (
              <button
                key={campaign.id}
                type="button"
                disabled={busy}
                onClick={() => choose(() => onSend(campaign.id))}
              >
                {campaign.name}
              </button>
            ))}
            <button type="button" className="random" disabled={busy} onClick={() => choose(onRandom)}>
              Random campaign
            </button>
          </>
        ) : failed ? (
          <>
            <p role="alert">The campaigns could not be loaded.</p>
            <button type="button" onClick={onRetry}>
              Try again
            </button>
          </>
        ) : (
          <p role="status">Loading campaigns…</p>
        )}
      </div>
    </aside>
  );
}
