import { useEffect, useState, useRef } from "react";
import { useNavigate } from "react-router";
import "../app.css";
import MoreIcon from "../assets/more_icon.svg";
import FileUpload from "../assets/file-upload.avif";
import { useDocStore } from "../stores/useDocStore.js";
import { useAuth0 } from "@auth0/auth0-react";

function Sidebar({
  chatID,
  isSessionLoading,
  showSidebar,
  fetchMessages,
  chatSessions,
  currentSessionID,
  setCurrentSessionID,
  createChatSession,
  updateSessionTitle,
  deleteChatSession,
  currentUser,
  llmMode,
  setLlmMode,
}) {
  const { user } = useAuth0();

  const navigate = useNavigate()

  const [openMenuID, setOpenMenuID] = useState(null);
  const [renamingSession, setRenamingSession] = useState(null);
  const [renamingTitle, setRenamingTitle] = useState("");

  const isDemoUser =
    (user?.email.toLowerCase() || "").toLowerCase() === "demo@docgossip.com";
  const nextMode = llmMode === "local" ? "cloud" : "local";
  const toDisplayMode = (mode) => (mode === "local" ? "Local" : "Cloud");

  const [documentName, setDocumentName] = useState("");

  const [sessionFiles, setSessionFiles] = useState({});

  const uploadFile = useDocStore((state) => state.uploadFile);
  const deleteFile = useDocStore((state) => state.deleteFile);
  const isUploading = useDocStore((state) => state.isUploading);

  const activeFileName = currentSessionID
    ? sessionFiles[currentSessionID]
    : null;

  const fileInputRef = useRef(null);
  const canUpload = Boolean(currentSessionID) && !isUploading;

  const handleImageClick = () => {
    if (!canUpload) return;
    fileInputRef.current?.click();
  };

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (openMenuID !== null && !event.target.closest(".menu-container")) {
        setOpenMenuID(null);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [openMenuID]);

  const handleSessionClick = (session) => {
    const nextID = session.id
    fetchMessages(nextID);
    console.log(chatID)
    setCurrentSessionID(nextID);
    navigate(`/chat/${session.id}`)
    setDocumentName(session?.document);
    setOpenMenuID(null);
  };

  const toggleMore = (e, sessionID) => {
    e.stopPropagation();
    setOpenMenuID(openMenuID === sessionID ? null : sessionID);
  };

  const handleOpenRename = (session) => {
    setRenamingSession(session);
    setRenamingTitle(session.title);
    setOpenMenuID(null);
  };

  const handleRenameSubmit = () => {
    if (renamingTitle.trim() === "") {
      alert("Give your conversation a name");
      return;
    }
    updateSessionTitle(renamingSession.id, renamingTitle);
    setRenamingSession(null);
  };

  const handleDocumentDelete = async () => {
    if (!chatID) return;
    const key = chatID
    const res = await deleteFile(chatID);
    console.log(res)
    if (res?.success) {
      setSessionFiles((prev) => {
        const next = {...prev}
        delete next[key]
        delete next[Number(key)]
        return next;
      })
      setDocumentName(null)
    } else {
      console.error("Error while deleting document");
    }
  };

  const handleSelect = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (isDemoUser) {
      alert(
        "Demo users cannot upload wihtout a valid Local or Cloud LLM configured. Please refer the PDF provided in the Demo Chat",
      );
      e.target.value = "";
      return;
    }

    if (!currentSessionID) {
      alert("Select or create a conversation first before uploading a file");
      e.target.value = "";
      return;
    }

    const user_email = (user?.email || "").trim().toLowerCase();

    const result = await uploadFile(
      file,
      currentSessionID,
      llmMode,
      user_email,
    );

    if (result?.success) {
      setSessionFiles((prev) => ({
        ...prev,
        [currentSessionID]: file.name,
      }));
    }
    e.target.value = "";
  };

  const handleLLMSelect = (mode) => {
    if (isDemoUser) {
      alert("Demo Users don't have access to Local LLM");
      return;
    }
    setLlmMode(mode);
  };

  return (
    <aside
      className={`h-full bg-[#2d4a3e] border-2 transition-all duration-300 ease-in-out shrink-0 ${
        showSidebar
          ? "w-full sm:w-1/2 md:w-1/2 lg:w-1/5"
          : "w-0 overflow-hidden border-none"
      }`}
    >
      <div className="flex flex-col w-full h-[70%] text-zinc-200 p-2 ">
        {/* <button className="cursor-pointer bg-black/30" onClick={() => setCurrentSessionID(null)} >Clear Current Session</button> */}
        <button
          type="button"
          onClick={() => handleLLMSelect(nextMode)}
          className="border-2 bg-black/25"
        >
          Mode: {toDisplayMode(llmMode)}
        </button>
        <div className="flex w-full bg-black/30 justify-between items-center my-4 p-1">
          <h5
            className={`flex justify-center text-md transition-transform duration-300 ease-in  ${showSidebar ? "" : " -translate-x-50"}`}
          >
            Conversations
          </h5>
          <button
            className="cursor-pointer"
            onClick={() => createChatSession(currentUser?.id)}
          >
            ➕
          </button>
        </div>
        {isSessionLoading ? (
          <div>Loading...</div>
        ) : (
          <ul className="space-y-6 overflow-y-auto scrollbar-none pb-48">
            {Array.isArray(chatSessions) &&
              chatSessions.map((session, index) => {
                const isMenuOpen = openMenuID === session.id;
                return (
                  <div
                    key={session.id || index}
                    className={`menu-container relative flex group hover:bg-amber-50 p-1 hover:text-black rounded-2xl pl-3 cursor-pointer transition-all duration-300 ease-in ${currentSessionID == session.id ? "bg-white/15" : ""} ${showSidebar ? "" : " -translate-x-50"}`}
                  >
                    <button
                      className={`w-full flex justify-start text-lg cursor-pointer`}
                      onClick={() => handleSessionClick(session)}
                    >
                      {session.title}
                    </button>
                    <button
                      onClick={(e) => toggleMore(e, session.id)}
                      className=" opacity-0 mr-1 hover:bg-black/80 bg-black/50 px-1 rounded-full group-hover:opacity-100 transition-opacity duration-200 text-bold "
                    >
                      <img src={MoreIcon} alt="More" width={25} />
                    </button>
                    {isMenuOpen && (
                      <div className="absolute right-10 top-12 w-48 bg-zinc-800 rounded-xl z-50 hover:text-white text-white">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleOpenRename(session);
                          }}
                          className="w-full text-left  px-4 py-2 text-lg hover:bg-zinc-500/50 rounded-t-xl hover:text-blue-300"
                        >
                          Rename
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            deleteChatSession(session.id);
                            setCurrentSessionID(null);
                            setOpenMenuID(null);
                          }}
                          className="w-full text-left  px-4 py-2 text-lg hover:bg-zinc-500/50 rounded-b-xl hover:text-red-300"
                        >
                          Delete
                        </button>
                      </div>
                    )}
                    {renamingSession && (
                      <div className="fixed inset-0  z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs">
                        <div className="flex flex-col justify-between bg-zinc-900 text-zinc-100 p-6 rounded-2xl shadow-2xl border border-zinc-700 w-[90vw] sm:w-[50vw] md:w-[60vw] lg:w-[50vw] h-fit gap-3">
                          <h3 className="text-2xl font-bold mb-2">
                            Rename Conversation
                          </h3>
                          <input
                            type="text"
                            className="flex w-full text-2xl py-2 px-4 bg-white/10 rounded-2xl placeholder:opacity-50 focus:placeholder:opacity-0"
                            value={renamingTitle}
                            onChange={(e) => setRenamingTitle(e.target.value)}
                            required
                          />
                          <div className="flex w-full p-2 flex-col sm:flex-row sm:justify-end justify-center sm:gap-6 gap-4 text-2xl">
                            <button
                              className="text-red-400 font-bold hover:scale-105"
                              onClick={() => setRenamingSession(null)}
                            >
                              Cancel
                            </button>
                            <button
                              className="text-blue-300 font-bold hover:scale-105"
                              onClick={handleRenameSubmit}
                            >
                              Rename
                            </button>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
          </ul>
        )}
      </div>
      <div className="flex flex-col flex-1 w-full h-full bg-black/40 border-t-4 items-center">
        <div className="flex w-full justify-end p-1 text-2xl text-red-600">
          <button
            className="cursor-pointer"
            onClick={() => handleDocumentDelete()}
          >
            X
          </button>
        </div>
        <img
          src={FileUpload}
          alt="Upload PDF document"
          onClick={handleImageClick}
          className={`w-40 h-40 object-contain transition-transform ${
            canUpload ? "cursor-pointer" : "opacity-50 cursor-not-allowed"
          }`}
        />
        <input
          ref={fileInputRef}
          type="file"
          name="upload_file"
          id="upload_file"
          accept=".pdf, application/pdf"
          disabled={!canUpload}
          onChange={handleSelect}
          className="hidden"
        />
        <p
          className={`flex justify-center text-white transition-transform duration-300 ease-in  ${showSidebar ? "" : " -translate-x-50"}`}
        >
          {!currentSessionID
            ? "Select a conversation to attach a PDF"
            : isUploading
              ? `Uploading to session #${currentSessionID}...`
              : activeFileName
                ? `${activeFileName}`
                : documentName
                  ? `${documentName}`
                  : "No file selected"}
        </p>
      </div>
    </aside>
  );
}

export default Sidebar;
