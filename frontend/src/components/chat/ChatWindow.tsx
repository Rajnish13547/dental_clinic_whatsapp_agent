import { useEffect } from "react";

import { CLINIC_NAME } from "../../constants";
import type { Chat } from "../../state/useChat";
import { SimulationPanel } from "../simulation/SimulationPanel";
import { ChatHeader } from "./ChatHeader";
import { InputBar } from "./InputBar";
import { MessageList } from "./MessageList";
import { PhoneFrame } from "./PhoneFrame";

/** The chat floating over the website, which stays visible and usable behind it. */
export function ChatWindow({ chat, onClose }: { chat: Chat; onClose: () => void }) {
  const { loadCampaigns } = chat;
  useEffect(() => loadCampaigns(), [loadCampaigns]);

  return (
    <div
      className="chat-window"
      role="dialog"
      aria-label={`Chat with ${CLINIC_NAME}`}
      onKeyDown={(event) => {
        if (event.key === "Escape") onClose();
      }}
    >
      <SimulationPanel
        campaigns={chat.campaigns}
        failed={chat.campaignsFailed}
        busy={chat.isSendingCampaign}
        onRetry={chat.loadCampaigns}
        onSend={chat.postCampaign}
        onRandom={chat.postRandomCampaign}
      />
      <PhoneFrame>
        <ChatHeader typing={chat.isTyping} onClose={onClose} />
        <MessageList
          messages={chat.messages}
          typing={chat.isTyping}
          connecting={chat.isConnecting}
          onTap={chat.tap}
        />
        <InputBar text={chat.draft} onChange={chat.setDraft} onSend={chat.send} />
      </PhoneFrame>
    </div>
  );
}
