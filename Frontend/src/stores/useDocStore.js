import { create } from "zustand";
import api from "../API/axios";

export const useDocStore = create((set) => ({
  isUploading: false,
  uploadError: null,
  totalChunks: 0,

  uploadFile: async (file, chatID, llm_mode, user_email) => {
    set({ isUploading: true, uploadError: null });
    console.log(file)

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("file_name", file.name)
      formData.append("llm_mode", llm_mode)
      formData.append("user_email", user_email)

      const res = await api.post(`/api/doc_upload/${chatID}`, formData);
      const payload = res.data;

      if (payload?.success === false) {
        throw new Error(payload.message || "Failed to upload document");
      }

      set({ isUploading: false, totalChunks: payload?.total_chunks ?? 0 });
      return { success: true, data: payload };
    } catch (error) {
      const message =
        error?.response?.data?.message ||
        (error instanceof Error ? error.message : "Error while uploading");

      console.error("Error while uploading:", message);
      set({ isUploading: false, uploadError: message });
      return { success: false, message };
    }
  },

  deleteFile: async (chatID, user_email) => {
    try {
      const res = await api.delete(`/api/doc_upload/${chatID}`, {
        data: {user_email: user_email},
        headers: { "Content-Type": "application/json"}
      })

      if (res.data) {
        return res.data
      }
      
    } catch (error) {
      console.log("Error while deleting document", error)
    }
    
  }
}));
