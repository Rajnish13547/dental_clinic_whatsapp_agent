// Mirrors the models in specs/api-spec.md.

export type ButtonAction = "interested" | "not_interested";

export interface Button {
  action: ButtonAction;
  label: string;
}

export interface CampaignRef {
  id: string;
  campaign_message_id: string;
  buttons: Button[];
}

export interface ChatMessage {
  id: string;
  sender: "clinic" | "patient";
  type: "text" | "campaign";
  text: string;
  campaign: CampaignRef | null;
  created_at: string;
}

export interface Campaign {
  id: string;
  name: string;
  message: string;
  buttons: Button[];
}

export interface CampaignListResponse {
  campaigns: Campaign[];
}

export interface SendCampaignResponse {
  session_reset: boolean;
  active_campaign_id: string;
  message: ChatMessage;
}

export interface ButtonTap {
  campaign_id: string;
  campaign_message_id: string;
  action: ButtonAction;
}

export interface ChatResponse {
  session_reset: boolean;
  active_campaign_id: string | null;
  replies: ChatMessage[];
  fallback: boolean;
}

export type MessageStatus = "sending" | "delivered" | "read";

/** A message as shown on screen. Only the patient's messages have a tick status. */
export interface UiMessage extends ChatMessage {
  status?: MessageStatus;
  /** A system line such as "A new chat has started", not a chat bubble. */
  notice?: boolean;
}
