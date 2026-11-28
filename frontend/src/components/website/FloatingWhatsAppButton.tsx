import type { Ref } from "react";

interface Props {
  ref?: Ref<HTMLAnchorElement>;
  onOpen: () => void;
}

export function FloatingWhatsAppButton({ ref, onOpen }: Props) {
  return (
    <a
      ref={ref}
      className="whatsapp-fab"
      href="/chat"
      aria-label="Chat with us on WhatsApp"
      onClick={(event) => {
        // Let the browser handle "open in a new tab".
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.button !== 0) return;
        event.preventDefault();
        onOpen();
      }}
    >
      <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
        <path
          fill="none"
          stroke="#fff"
          strokeWidth="2.4"
          strokeLinejoin="round"
          d="M16 4a12 12 0 0 0-10.3 18.2L4 28l6-1.6A12 12 0 1 0 16 4z"
        />
        <path
          fill="#fff"
          d="M12 10h2.2l1.4 3.6-1.4 1.6a9 9 0 0 0 4.6 4.4l1.5-1.6 3.3 1.6c0 2-1.6 3.2-3.4 3.2C15 22.8 9.5 17.4 9.5 13c0-1.8 1.2-3 2.5-3z"
        />
      </svg>
    </a>
  );
}
