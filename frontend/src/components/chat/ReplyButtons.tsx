import type { Button } from "../../types";

interface Props {
  buttons: Button[];
  disabled: boolean;
  onTap: (button: Button) => void;
}

export function ReplyButtons({ buttons, disabled, onTap }: Props) {
  return (
    <div className="reply-buttons">
      {buttons.map((button) => (
        <button key={button.action} type="button" disabled={disabled} onClick={() => onTap(button)}>
          {button.label}
        </button>
      ))}
    </div>
  );
}
