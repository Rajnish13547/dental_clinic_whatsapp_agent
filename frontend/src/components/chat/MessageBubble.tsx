import type { Button, CampaignRef, MessageStatus, UiMessage } from "../../types";
import { formatText } from "./formatText";
import { TickIcon } from "./icons";
import { ReplyButtons } from "./ReplyButtons";

const STATUS_LABELS: Record<MessageStatus, string> = {
  sending: "Sending",
  delivered: "Delivered",
  read: "Read",
};

function time(iso: string): string {
  return new Date(iso).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
}

interface Props {
  message: UiMessage;
  tail: boolean;
  buttonsDisabled: boolean;
  onTap: (campaign: CampaignRef, button: Button) => void;
}

export function MessageBubble({ message, tail, buttonsDisabled, onTap }: Props) {
  const outgoing = message.sender === "patient";
  const campaign = message.campaign;
  const bubble = (
    <div className={`bubble ${outgoing ? "out" : "in"}${tail ? " tail" : ""}`}>
      <span className="bubble-text">{formatText(message.text)}</span>
      <span className="bubble-meta">
        <time dateTime={message.created_at}>{time(message.created_at)}</time>
        {message.status && (
          <span
            className={`ticks ${message.status}`}
            role="img"
            aria-label={STATUS_LABELS[message.status]}
          >
            <TickIcon double={message.status !== "sending"} />
          </span>
        )}
      </span>
    </div>
  );

  if (!campaign) return bubble;
  return (
    <div className="campaign-message">
      {bubble}
      <ReplyButtons
        buttons={campaign.buttons}
        disabled={buttonsDisabled}
        onTap={(button) => onTap(campaign, button)}
      />
    </div>
  );
}
