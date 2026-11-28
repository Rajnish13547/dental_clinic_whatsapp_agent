import { useEffect, useRef } from "react";

import { CONNECTING_TEXT } from "../../constants";
import type { Button, CampaignRef, UiMessage } from "../../types";
import { MessageBubble } from "./MessageBubble";
import { SystemNotice } from "./SystemNotice";
import { TypingIndicator } from "./TypingIndicator";

interface Props {
  messages: UiMessage[];
  typing: boolean;
  connecting: boolean;
  onTap: (campaign: CampaignRef, button: Button) => void;
}

export function MessageList({ messages, typing, connecting, onTap }: Props) {
  const list = useRef<HTMLDivElement>(null);
  // Only the newest campaign message accepts taps, and none from before a new chat started.
  const current = messages.slice(messages.findLastIndex((m) => m.notice) + 1);
  const newest = current.findLast((m) => m.campaign)?.campaign?.campaign_message_id;

  useEffect(() => {
    const element = list.current;
    if (element) element.scrollTop = element.scrollHeight;
  }, [messages, typing, connecting]);

  return (
    <div className="message-list" ref={list} role="log" aria-label="Chat messages" tabIndex={0}>
      <p className="date-chip">Today</p>
      <p className="encryption-note">
        Ask Srishti Dental Clinic about services, timings or booking.
      </p>
      {messages.map((message, index) => {
        if (message.notice) return <SystemNotice key={message.id} text={message.text} />;
        const previous = messages[index - 1];
        return (
          <MessageBubble
            key={message.id}
            message={message}
            tail={!previous || previous.notice === true || previous.sender !== message.sender}
            buttonsDisabled={typing || message.campaign?.campaign_message_id !== newest}
            onTap={onTap}
          />
        );
      })}
      {connecting && (
        <p className="system-notice" role="status">
          {CONNECTING_TEXT}
        </p>
      )}
      {typing && <TypingIndicator />}
    </div>
  );
}
