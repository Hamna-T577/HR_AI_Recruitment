import axios from 'axios';


const BASE_URL = 'http://127.0.0.1:8000/hr';

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
});

// Request interceptor: attach auth token if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("hr_token");

  console.log("JWT Token:", token);

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
    console.log("Authorization Header:", config.headers.Authorization);
  }

  return config;
});
// ---- Chat ----
export const getChats = () => api.get('/chats');
export const createNewChat = () => api.post('/new-chat');
export const getChat = (chatId) => api.get(`/chat/${chatId}`);
export const deleteChat = (chatId) => api.delete(`/chat/${chatId}`);
export const sendMessage = (chatId, message) =>
  api.post('/chat', { chat_id: chatId, message });
export const saveJob = (chatId) =>
  api.post('/save-job', { chat_id: chatId });
export const publishJob = (jobId) =>
  api.post(`/jobs/${jobId}/publish`);

// ---- Screening Questions ----
export const getQuestions = (jobId) => api.get(`/questions/${jobId}`);
export const updateQuestion = (questionId, question) =>
  api.put(`/questions/${questionId}`, { question });
export const deleteQuestion = (questionId) =>
  api.delete(`/questions/${questionId}`);
export const addQuestion = (jobId, question, questionType) =>
  api.post('/questions', { job_id: jobId, question, question_type: questionType });
export const reorderQuestions = (jobId, questionIds) =>
  api.patch('/questions/reorder', { job_id: jobId, question_ids: questionIds });
export const callAIAssistant = (jobId, prompt) =>
  api.post('/questions/assistant', { job_id: jobId, prompt });

// ---- Dashboard ----
export const getDashboard = () => api.get('/dashboard');

// ---- Jobs ----
export const getJobs = (params) => api.get('/jobs', { params });

// ---- Companies ----
export const getCompanies = () => api.get('/companies');

// ---- Candidates ----
export const getCandidates = () => api.get('/candidates');

// ---- Analytics ----
export const getAnalytics = () => api.get('/analytics');

export default api;




// ---------------------------------------------------------------------------
// Talent Pool Search  (GET /hr/candidates/search)
// ---------------------------------------------------------------------------

/**
 * Search candidates in the Talent Pool.
 *
 * @param {Object} params
 * @param {string} [params.query]
 * @param {number} [params.experience]      minimum years
 * @param {string} [params.location]
 * @param {string} [params.company]
 * @param {string} [params.pipeline_status]
 * @param {number} [params.page=1]
 * @param {number} [params.page_size=20]
 * @returns {Promise<{results: Array, total: number, page: number, page_size: number}>}
 */
// ---- Talent Pool Search ----
export const searchCandidates = async (params) => {
    const response = await api.get("/candidates/search", {
        params,
    });

    return response.data;
};
export const rescheduleInterview = (id, body) =>
  api.put(`/interviews/${id}/reschedule`, body);
export const getInterviews = () =>
  api.get("/interviews");

// ---------------------------------------------------------------------------
// Recruiter Notes
// ---------------------------------------------------------------------------

/**
 * Get all recruiter notes for a candidate
 */
export const getCandidateNotes = async (candidateId) => {
  const response = await api.get(
    `/candidates/${candidateId}/notes`
  );

  return response.data;
};


/**
 * Add a recruiter note
 */
export const addCandidateNote = async (
  candidateId,
  noteText
) => {

  const response = await api.post(
    `/candidates/${candidateId}/notes`,
    {
      note_text: noteText,
    }
  );

 

  return response.data;
};
 export const scheduleInterview = (body) =>
  api.post("/interviews/schedule", body);


 

 export const cancelInterview = (id) =>
  api.delete(`/interviews/${id}`);