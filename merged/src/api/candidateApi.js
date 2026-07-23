import axios from "axios";

const api = axios.create({
    baseURL: "http://localhost:8000",
    timeout: 30000,
    withCredentials: true,
});

// ----------------------------------
// Attach Candidate JWT
// ----------------------------------
export const saveJobToken = (token) =>
    api.post(`/candidate/save-job-token/${token}`);


api.interceptors.request.use((config) => {

    const token = localStorage.getItem("candidate_token");

    if (token) {

        config.headers.Authorization = `Bearer ${token}`;

    }

    return config;

});


// ----------------------------------
// Authentication
// ----------------------------------


export const candidateRegister = (data) =>
    api.post("/candidate/api/register", data);

export const candidateLogin = (data) =>
    api.post("/candidate/api/login", data);
export const candidateLogout = async () => {

    await api.post("/candidate/api/logout");

    localStorage.removeItem("candidate_token");
    localStorage.removeItem("candidate_user");
    localStorage.removeItem("job_token");
};
// ----------------------------------
// Greeting
// ----------------------------------

export const getGreeting = () =>
    api.get("/candidate/chat/greeting");


// ----------------------------------
// Send Chat
// ----------------------------------

export const sendMessage = (message) =>
    api.post("/candidate/chat", {
        message,
    });


// ----------------------------------
// Upload Resume
// ----------------------------------

export const uploadResume = (formData) =>
    api.post("/candidate/upload-resume", formData, {
        headers: {
            "Content-Type": "multipart/form-data",
        },
    });


// ----------------------------------
// Logout
// // ----------------------------------
// export const candidateLogout = () => {
//     localStorage.removeItem("candidate_token");
//     localStorage.removeItem("candidate_user");
//     localStorage.removeItem("job_token");
// };

export default api;