import React, { useEffect,useState } from "react";

import {
    Link,
    useNavigate,
    useSearchParams,
} from "react-router-dom";
import { candidateLogin } from "../api/candidateApi";
export default function CandidateLogin() {

    const navigate = useNavigate();
    const [params] = useSearchParams();
    const [email, setEmail] = useState("");

    const [password, setPassword] = useState("");

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");
    useEffect(() => {

    const token = params.get("token");
        
    if (token) {

        localStorage.setItem(
            "job_token",
            token
        );

    }

}, [params]);

    const handleSubmit = async (e) => {

        e.preventDefault();

        setLoading(true);

        setError("");

        try {

            const params = new URLSearchParams(window.location.search);

// const jobToken = params.get("token");

// if (jobToken) {

//     await saveJobToken(jobToken);

// }

            const jobToken =
            params.get("token") ||
            localStorage.getItem("job_token");

        const response = await candidateLogin({
            email,
            password,
            job_token: jobToken,
        });

            localStorage.setItem(
                "candidate_token",
                response.data.access_token
            );

            localStorage.setItem(
                "candidate_user",
                JSON.stringify(response.data.user)
            );

            navigate("/candidate/chat");

        } catch (err) {

            console.log(err);

            setError(
                err.response?.data?.detail ||
                "Invalid email or password."
            );

        } finally {

            setLoading(false);

        }

    };

    return (

        <div
            style={{
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                height: "100vh",
                background: "#f5f7fb",
            }}
        >

            <div
                className="card"
                style={{ width: 420 }}
            >

                <h2
                    style={{
                        textAlign: "center",
                        marginBottom: 25,
                    }}
                >
                    Candidate Login
                </h2>

                <form onSubmit={handleSubmit}>

                    <div style={{ marginBottom: 15 }}>

                        <label>Email</label>

                        <input
                            className="input"
                            type="email"
                            value={email}
                            onChange={(e) =>
                                setEmail(e.target.value)
                            }
                            required
                        />

                    </div>

                    <div style={{ marginBottom: 15 }}>

                        <label>Password</label>

                        <input
                            className="input"
                            type="password"
                            value={password}
                            onChange={(e) =>
                                setPassword(e.target.value)
                            }
                            required
                        />

                    </div>

                    {error && (

                        <p
                            style={{
                                color: "red",
                                marginBottom: 15,
                            }}
                        >
                            {error}
                        </p>

                    )}

                    <button
                        className="btn btn-primary"
                        style={{ width: "100%" }}
                        disabled={loading}
                    >
                        {loading
                            ? "Logging in..."
                            : "Login"}
                    </button>

                </form>

                <p
                    style={{
                        marginTop: 20,
                        textAlign: "center",
                    }}
                >

                    Don't have an account?{" "}

                    <Link to="/candidate/register">

                        Register

                    </Link>

                </p>

            </div>

        </div>

    );

}