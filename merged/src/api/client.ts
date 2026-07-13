import axios from "axios";

// Same base URL the original Streamlit app used.
export const API_URL = "http://127.0.0.1:8000/hr";

export const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 30000,
});

// Attach JWT to every request
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("hr_token");

    console.log("JWT:", token);

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

export function extractErrorMessage(
  error: unknown,
  fallback = "Something went wrong."
): string {
  if (axios.isAxiosError(error)) {
    if (error.code === "ECONNABORTED")
      return "Request timed out. Please try again.";

    const detail = error.response?.data?.detail;

    if (typeof detail === "string")
      return detail;

    if (error.message)
      return `Connection error: ${error.message}`;
  }

  if (error instanceof Error)
    return error.message;

  return fallback;
}