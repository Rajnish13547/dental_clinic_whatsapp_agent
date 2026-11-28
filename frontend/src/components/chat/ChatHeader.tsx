import { CLINIC_NAME } from "../../constants";
import { BackIcon, MenuIcon, PhoneIcon, VideoIcon } from "./icons";

export function ChatHeader({ typing, onBack }: { typing: boolean; onBack: () => void }) {
  return (
    <header className="chat-header">
      <button type="button" className="icon-button" aria-label="Back to website" onClick={onBack}>
        <BackIcon />
      </button>
      <span className="avatar" aria-hidden="true">
        🦷
      </span>
      <div className="chat-title">
        <strong>{CLINIC_NAME}</strong>
        <span>{typing ? "typing…" : "Business account"}</span>
      </div>
      <div className="header-icons" aria-hidden="true">
        <VideoIcon />
        <PhoneIcon />
        <MenuIcon />
      </div>
    </header>
  );
}
