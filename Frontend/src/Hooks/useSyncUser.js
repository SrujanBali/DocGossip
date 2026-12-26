import { useEffect, useState } from "react";
import { useAuth0 } from "@auth0/auth0-react";
import { useChatStore } from "../stores/useChatStore";
import axios from "axios";
import { useNavigate } from "react-router";

const base_URL = import.meta.env.VITE_BASE_URL;

function useSyncUser() {
  const {
    isAuthenticated,
    user,
    getAccessTokenSilently,
    isLoading: authLoading,
    loginWithRedirect,
  } = useAuth0();
  const [currentUser, setCurrentUser] = useState(null);
  const [userLoading, setUserLoading] = useState(true);
  const [authError, setAuthError] = useState(null);
  const navigate = useNavigate()

  const { fetchChatSessions } = useChatStore();

  useEffect(() => {
    if (authLoading) return;
    async function sync() {
      if (isAuthenticated && user) {
        try {
          const token = await getAccessTokenSilently();
          const res = await axios.post(
            `${base_URL}/api/auth/`,
            { email: user.email, name: user.name, nickname: user.nickname },
            {
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${token}`,
              },
            },
          );
          // console.log("Full Axios Response:", res);
          // console.log("Response Data:", res.data);
          // console.log("User Data", res.data.user);
          setCurrentUser(res.data.user);
          await fetchChatSession();
        } catch (error) {
          setCurrentUser(null);
          setAuthError(error);
          // console.log(authError);
          const isMIssingSession =
            error?.error == "login_required" ||
            error?.error == "invalid_grant" ||
            error?.message?.includes("Missing Refresh Token");

          if (isMIssingSession) {
            alert("Your Sesssion has expired. Please login again");
            loginWithRedirect();
          }
        } finally {
          setUserLoading(false);
        }
      } else {
        setUserLoading(false);
      }
    }
    sync();
  }, [isAuthenticated, user, getAccessTokenSilently, authLoading]);
  return { currentUser, userLoading };
}

export default useSyncUser;
