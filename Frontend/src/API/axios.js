import axios from "axios";

const base_URL = import.meta.env.VITE_BASE_URL;

const api = axios.create({
  baseURL: base_URL,
});

let getTokenFn = null;

export const setTokenGetter = (fn) => {
  getTokenFn = fn;
};

api.interceptors.request.use(
  async (config) => {
    config.headers = config.headers ?? {};

    if (config.data instanceof FormData) {
      delete config.headers["Content-Type"];
      if (config.headers.post) {
        delete config.headers.post["Content-Type"];
      }
      if (config.headers.common) {
        delete config.headers.common["Content-Type"];
      }
    } else if (!config.headers["Content-Type"] && config.data != null) {
      config.headers["Content-Type"] = "application/json";
    }

    if (getTokenFn) {
      try {
        const token = await getTokenFn();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
      } catch (error) {
        console.error("Error while acquiring token for request", error);

        if (error?.error === "login_required") {
          console.warn(
            "user session expired or missing. Redirecting to login....",
          );
        }
      }
    }
    return config;
  },
  (error) => Promise.reject(error),
);

export default api;
