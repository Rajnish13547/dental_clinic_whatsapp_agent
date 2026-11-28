import { type FormEvent, type KeyboardEvent, useEffect, useLayoutEffect, useRef } from "react";

import { COUNTER_FROM, MAX_TEXT_LENGTH } from "../../constants";
import { AttachIcon, CameraIcon, EmojiIcon, MicIcon, SendIcon } from "./icons";

interface Props {
  text: string;
  onChange: (text: string) => void;
  onSend: (text: string) => void;
}

export function InputBar({ text, onChange, onSend }: Props) {
  const canSend = text.trim().length > 0;
  const input = useRef<HTMLTextAreaElement>(null);

  // Ready for typing when the chat opens, with the cursor after any text already there.
  useEffect(() => {
    const field = input.current;
    field?.focus({ preventScroll: true });
    field?.setSelectionRange(field.value.length, field.value.length);
  }, []);

  // The box grows with its text, as WhatsApp's does. CSS sets the most it can grow.
  useLayoutEffect(() => {
    const field = input.current;
    if (!field) return;
    field.style.height = "auto";
    if (field.scrollHeight) field.style.height = `${field.scrollHeight}px`;
  }, [text]);

  function submit(event?: FormEvent) {
    event?.preventDefault();
    if (!canSend) return;
    onSend(text);
    onChange("");
  }

  function sendOnEnter(event: KeyboardEvent) {
    // Shift+Enter starts a new line; Enter while composing a character is left alone.
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) return;
    event.preventDefault();
    submit();
  }

  return (
    <form className="input-bar" onSubmit={submit}>
      <div className="input-field">
        <span aria-hidden="true">
          <EmojiIcon />
        </span>
        <textarea
          ref={input}
          rows={1}
          aria-label="Message"
          placeholder="Message"
          autoComplete="off"
          maxLength={MAX_TEXT_LENGTH}
          value={text}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={sendOnEnter}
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
