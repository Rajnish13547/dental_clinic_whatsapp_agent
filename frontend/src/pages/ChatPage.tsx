import { useEffect } from "react";

import { ChatHeader } from "../components/chat/ChatHeader";
import { InputBar } from "../components/chat/InputBar";
import { MessageList } from "../components/chat/MessageList";
import { PhoneFrame } from "../components/chat/PhoneFrame";
import { SimulationPanel } from "../components/simulation/SimulationPanel";
import type { Chat } from "../state/useChat";

export function ChatPage({ chat, onBack }: { chat: Chat; onBack: () => void }) {
  const { loadCampaigns } = chat;
  useEffect(() => loadCampaigns(), [loadCampaigns]);

  return (
    <main className="chat-page">
      <SimulationPanel
        campaigns={chat.campaigns}
        failed={chat.campaignsFailed}
        busy={chat.isSendingCampaign}
        onRetry={chat.loadCampaigns}
        onSend={chat.postCampaign}
        onRandom={chat.postRandomCampaign}
      />
      <PhoneFrame>
        <ChatHeader typing={chat.isTyping} onBack={onBack} />
        <MessageList
          messages={chat.messages}
          typing={chat.isTyping}
          connecting={chat.isConnecting}
          onTap={chat.tap}
        />
        <InputBar onSend={chat.send} />
      </PhoneFrame>
    </main>
  );
}
