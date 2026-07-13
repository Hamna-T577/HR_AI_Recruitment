import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {

  const navigate = useNavigate();

  const { login } = useAuth();

  const [email, setEmail] = useState("");

  const [password, setPassword] = useState("");

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const handleSubmit = async (e) => {

    e.preventDefault();

    setError("");

    setLoading(true);

    try {

      await login(email, password);

      navigate("/dashboard");

    } catch (err) {

      console.error(err);

      setError(
        err?.response?.data?.detail ||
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
        style={{ width: "380px" }}
      >

        <h2
          style={{
            textAlign: "center",
            marginBottom: 24,
          }}
        >
          HR Login
        </h2>

        <form onSubmit={handleSubmit}>

          <div style={{ marginBottom: 16 }}>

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

          <div style={{ marginBottom: 16 }}>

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
                marginBottom: 12,
              }}
            >
              {error}
            </p>

          )}

          <button
            className="btn btn-primary"
            type="submit"
            disabled={loading}
            style={{ width: "100%" }}
          >
            {loading ? "Logging in..." : "Login"}
          </button>

        </form>

        <p
          style={{
            textAlign: "center",
            marginTop: 20,
          }}
        >
          Don't have an account?{" "}
          <Link to="/register">
            Register
          </Link>
        </p>

      </div>

    </div>

  );
}