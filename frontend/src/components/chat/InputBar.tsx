import { type FormEvent, useState } from "react";

import { COUNTER_FROM, MAX_TEXT_LENGTH } from "../../constants";
import { AttachIcon, CameraIcon, EmojiIcon, MicIcon, SendIcon } from "./icons";

export function InputBar({ onSend }: { onSend: (text: string) => void }) {
  const [text, setText] = useState("");
  const canSend = text.trim().length > 0;

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!canSend) return;
    onSend(text);
    setText("");
  }

  return (
    <form className="input-bar" onSubmit={submit}>
      <div className="input-field">
        <span aria-hidden="true">
          <EmojiIcon />
        </span>
        <input
          type="text"
          aria-label="Message"
          placeholder="Message"
          autoComplete="off"
          autoFocus
          maxLength={MAX_TEXT_LENGTH}
          value={text}
          onChange={(event) => setText(event.target.value)}
        />
        {text.length >= COUNTER_FROM && (
          <span className="counter">
            {text.length}/{MAX_TEXT_LENGTH}
          </span>
        )}
        <span aria-hidden="true">
          <AttachIcon />
        </span>
        <span aria-hidden="true">
          <CameraIcon />
        </span>
      </div>
      {canSend ? (
        <button type="submit" className="round-button" aria-label="Send">
          <SendIcon />
        </button>
      ) : (
        // Voice notes are not supported; the microphone is shown for the look only.
        <button type="button" className="round-button" aria-label="Voice messages are not available" disabled>
          <MicIcon />
        </button>
      )}
    </form>
  );
}
