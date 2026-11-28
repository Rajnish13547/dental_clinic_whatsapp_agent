import { CLINIC_NAME } from "../../constants";

export function TypingIndicator() {
  return (
    <div className="bubble in tail typing" role="img" aria-label={`${CLINIC_NAME} is typing`}>
      <i />
      <i />
      <i />
    </div>
  );
}
