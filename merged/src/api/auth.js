import axios from "axios";

const authApi = axios.create({
    baseURL: "http://127.0.0.1:8000",
});


export const register = (data) =>
    authApi.post("/auth/register", data);

export const login = async (email, password) => {

    const response = await authApi.post("/auth/login", {
        email,
        password,
    });

    return response.data;
};

export const getCurrentUser = async () => {

    const token = localStorage.getItem("hr_token");

    const response = await authApi.get("/auth/me", {
        headers: {
            Authorization: `Bearer ${token}`,
        },
    });

    return response.data;
};