import logoMark from "../../assets/clinic/logo-mark.png";
import { CLINIC_NAME } from "../../constants";
import { BackIcon, MenuIcon, PhoneIcon, VideoIcon } from "./icons";

export function ChatHeader({ typing, onClose }: { typing: boolean; onClose: () => void }) {
  return (
    <header className="chat-header">
      <button type="button" className="icon-button" aria-label="Close chat" onClick={onClose}>
        <BackIcon />
      </button>
      <span className="avatar" aria-hidden="true">
        <img src={logoMark} alt="" width="30" height="30" />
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
