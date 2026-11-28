import { useCallback, useEffect, useRef, useState } from "react";

import {
  FALLBACK_TEXT,
  MAX_TEXT_LENGTH,
  NEW_CHAT_NOTICE,
  OPENING_MESSAGE,
} from "../constants";
import { ApiError, getCampaigns, sendCampaign, sendText, tapButton } from "../services/api";
import type {
  Button,
  Campaign,
  CampaignRef,
  ChatResponse,
  MessageStatus,
  UiMessage,
} from "../types";
import { guardAgainstDuplicate, loadChat, newChat, newId, saveChat } from "./session";

// How long a message shows one grey tick before it shows two.
const DELIVERED_AFTER_MS = 400;
// After this long without a reply, the chat says it is connecting.
const SLOW_AFTER_MS = 5000;
// Errors whose own explanation is meant for the patient.
const EXPLAINED_ERRORS = ["message_too_long", "stale_button"];

function textMessage(sender: UiMessage["sender"], text: string): UiMessage {
  return {
    id: `local_${newId()}`,
    sender,
    type: "text",
    text,
    campaign: null,
    created_at: new Date().toISOString(),
  };
}

function failureMessage(error: unknown): UiMessage {
  const explained = error instanceof ApiError && EXPLAINED_ERRORS.includes(error.code);
  return textMessage("clinic", explained ? error.message : FALLBACK_TEXT);
}

/** The new chat notice, if the service says it had lost this session. */
function noticeIfReset(sessionReset: boolean): UiMessage[] {
  return sessionReset ? [{ ...textMessage("clinic", NEW_CHAT_NOTICE), notice: true }] : [];
}

export interface Chat {
  messages: UiMessage[];
  isTyping: boolean;
  isConnecting: boolean;
  /** What is typed but not yet sent. */
  draft: string;
  setDraft: (text: string) => void;
  send: (text: string) => void;
  tap: (campaign: CampaignRef, button: Button) => void;
  campaigns: Campaign[];
  campaignsFailed: boolean;
  isSendingCampaign: boolean;
  loadCampaigns: () => void;
  postCampaign: (campaignId: string) => void;
  postRandomCampaign: () => void;
}

export function useChat(): Chat {
  const [stored] = useState(loadChat);
  const [sessionId, setSessionId] = useState(stored.sessionId);
  const [messages, setMessages] = useState<UiMessage[]>(stored.messages);
  // A new chat offers the opening message, so reaching the clinic takes one tap.
  const [draft, setDraft] = useState(stored.messages.length ? "" : OPENING_MESSAGE);
  const [isConnecting, setConnecting] = useState(false);
  const [pending, setPending] = useState(0);
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [campaignsFailed, setCampaignsFailed] = useState(false);
  const [sendingCampaigns, setSendingCampaigns] = useState(0);
  const hasHistory = useRef(stored.hasHistory);
  const campaignsRequested = useRef(false);
  // Requests run one after another so replies keep the order of the questions.
  const queue = useRef<Promise<void>>(Promise.resolve());

  const append = useCallback((...added: UiMessage[]) => {
    setMessages((all) => [...all, ...added]);
  }, []);

  const setStatus = useCallback((id: string, status: MessageStatus) => {
    setMessages((all) => all.map((m) => (m.id === id ? { ...m, status } : m)));
  }, []);

  useEffect(() => {
    saveChat({ sessionId, messages, hasHistory: hasHistory.current });
  }, [sessionId, messages]);

  useEffect(
    () =>
      guardAgainstDuplicate(sessionId, () => {
        // This tab is a copy of another one, so it starts empty.
        const fresh = newChat();
        hasHistory.current = fresh.hasHistory;
        setMessages(fresh.messages);
        setDraft(OPENING_MESSAGE);
        setSessionId(fresh.sessionId);
      }),
    [sessionId],
  );

  /** Runs a task after the earlier ones. Tasks handle their own errors. */
  const enqueue = useCallback((task: () => Promise<void>) => {
    setPending((count) => count + 1);
    queue.current = queue.current.then(async () => {
      const slow = window.setTimeout(() => setConnecting(true), SLOW_AFTER_MS);
      try {
        await task();
      } finally {
        window.clearTimeout(slow);
        setConnecting(false);
        setPending((count) => count - 1);
      }
    });
  }, []);

  /** Shows the patient's bubble, sends it and adds the replies. */
  const exchange = useCallback(
    (text: string, request: () => Promise<ChatResponse>) => {
      const message: UiMessage = { ...textMessage("patient", text), status: "sending" };
      append(message);
      enqueue(async () => {
        const delivered = window.setTimeout(
          () => setStatus(message.id, "delivered"),
          DELIVERED_AFTER_MS,
        );
        try {
          const response = await request();
          window.clearTimeout(delivered);
          hasHistory.current = true;
          setStatus(message.id, "read");
          append(...noticeIfReset(response.session_reset), ...response.replies);
        } catch (error) {
          window.clearTimeout(delivered);
          append(failureMessage(error));
        }
      });
    },
    [append, enqueue, setStatus],
  );

  const send = useCallback(
    (raw: string) => {
      const text = raw.trim();
      if (!text || text.length > MAX_TEXT_LENGTH) return;
      exchange(text, () => sendText(sessionId, text, hasHistory.current));
    },
    [exchange, sessionId],
  );

  const tap = useCallback(
    (campaign: CampaignRef, button: Button) => {
      exchange(button.label, () =>
        tapButton(
          sessionId,
          {
            campaign_id: campaign.id,
            campaign_message_id: campaign.campaign_message_id,
            action: button.action,
          },
          hasHistory.current,
        ),
      );
    },
    [exchange, sessionId],
  );

  const loadCampaigns = useCallback(() => {
    if (campaignsRequested.current) return;
    campaignsRequested.current = true;
    setCampaignsFailed(false);
    getCampaigns().then(
      (response) => setCampaigns(response.campaigns),
      () => {
        campaignsRequested.current = false;
        setCampaignsFailed(true);
      },
    );
  }, []);

  const postCampaign = useCallback(
    (campaignId: string) => {
      setSendingCampaigns((count) => count + 1);
      enqueue(async () => {
        try {
          const response = await sendCampaign(campaignId, sessionId, hasHistory.current);
          hasHistory.current = true;
          append(...noticeIfReset(response.session_reset), response.message);
          // The patient will now answer the campaign. Their own words are left alone.
          setDraft((text) => (text === OPENING_MESSAGE ? "" : text));
        } catch (error) {
          append(failureMessage(error));
        } finally {
          setSendingCampaigns((count) => count - 1);
        }
      });
    },
    [append, enqueue, sessionId],
  );

  const postRandomCampaign = useCallback(() => {
    const campaign = campaigns[Math.floor(Math.random() * campaigns.length)];
    if (campaign) postCampaign(campaign.id);
  }, [campaigns, postCampaign]);

  return {
    messages,
    isTyping: pending > 0,
    isConnecting,
    draft,
    setDraft,
    send,
    tap,
    campaigns,
    campaignsFailed,
    isSendingCampaign: sendingCampaigns > 0,
    loadCampaigns,
    postCampaign,
    postRandomCampaign,
  };
}
