import { useCallback, useEffect, useState } from "react";

import { ChatWindow } from "./components/chat/ChatWindow";
import { WebsitePage } from "./pages/WebsitePage";
import { useChat } from "./state/useChat";

/** Two routes do not need a routing library. */
function useRoute() {
  const [path, setPath] = useState(() => window.location.pathname);

  useEffect(() => {
    const onChange = () => setPath(window.location.pathname);
    window.addEventListener("popstate", onChange);
    return () => window.removeEventListener("popstate", onChange);
  }, []);

  // The page is not scrolled: the visitor keeps their place while the chat opens and closes.
  const navigate = useCallback((to: string) => {
    window.history.pushState({}, "", to);
    setPath(to);
  }, []);

  return { path, navigate };
}

export default function App() {
  const { path, navigate } = useRoute();
  // Held here so the conversation survives closing the chat.
  const chat = useChat();
  const chatOpen = path.replace(/\/$/, "") === "/chat";

  function openChat() {
    if (!chatOpen) return navigate("/chat");
    document.querySelector<HTMLTextAreaElement>('[aria-label="Message"]')?.focus();
  }

  return (
    <>
      <WebsitePage chatOpen={chatOpen} onOpenChat={openChat} />
      {chatOpen && <ChatWindow chat={chat} onClose={() => navigate("/")} />}
    </>
  );
}
