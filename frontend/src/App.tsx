import { useCallback, useEffect, useState } from "react";

import { ChatPage } from "./pages/ChatPage";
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

  const navigate = useCallback((to: string) => {
    window.history.pushState({}, "", to);
    setPath(to);
    window.scrollTo?.(0, 0);
  }, []);

  return { path, navigate };
}

export default function App() {
  const { path, navigate } = useRoute();
  // Held here so the conversation survives a visit back to the website.
  const chat = useChat();

  if (path.replace(/\/$/, "") === "/chat") {
    return <ChatPage chat={chat} onBack={() => navigate("/")} />;
  }
  return <WebsitePage onOpenChat={() => navigate("/chat")} />;
}
