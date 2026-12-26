import "../app.css";
import { useEffect, useState } from "react";
import Navbar from "../Components/Navbar.jsx";
import Sidebar from "../Components/Sidebar.jsx";
import ChatScreen from "../Components/ChatScreen.jsx";
import { useChatStore } from "../stores/useChatStore.js";
import { useParams } from "react-router";

function Chat({ currentUser }) {
  const { chatID } = useParams();
  const [showSidebar, setShowSidebar] = useState(true);
  const [llmMode, setLlmMode] = useState("local");
  const activeSession = chatID ?? null
  const {
    messages,
    isSessionLoading,
    isMessagesLoading,
    llm_processing,
    currentSessionID,
    setCurrentSessionID,
    fetchMessages,
    chatSessions,
    fetchChatSessions,
    createChatSession,
    updateSessionTitle,
    deleteChatSession,
    createMessage,
  } = useChatStore();

  useEffect(() => {
    fetchChatSessions();
  }, [fetchChatSessions]);

  useEffect(() => {
    if (!activeSession) {
      setCurrentSessionID(null)
      return
    }
    setCurrentSessionID(activeSession)
    fetchMessages(activeSession)
  }, [activeSession])

  return (
    <div className="flex w-screen h-screen bg-[#f4f1ea] overflow-hidden">
      <Navbar
        showSidebar={showSidebar}
        toggleSidebar={() => setShowSidebar((prev) => !prev)}
      />
      <div className="flex w-full h-full pt-16">
        <Sidebar
        chatID={chatID}
          isSessionLoading={isSessionLoading}
          showSidebar={showSidebar}
          fetchMessages={fetchMessages}
          chatSessions={chatSessions}
          currentSessionID={currentSessionID}
          setCurrentSessionID={setCurrentSessionID}
          createChatSession={createChatSession}
          updateSessionTitle={updateSessionTitle}
          deleteChatSession={deleteChatSession}
          currentUser={currentUser}
          llmMode={llmMode}
          setLlmMode={setLlmMode}
        />
        <ChatScreen
          isMessagesLoading={isMessagesLoading}
          showSidebar={showSidebar}
          messages={messages}
          createMessage={createMessage}
          currentSessionID={currentSessionID}
          llm_processing={llm_processing}
        />
      </div>
    </div>
  );
}

export default Chat;
