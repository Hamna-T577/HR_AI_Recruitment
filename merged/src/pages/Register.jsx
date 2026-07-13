import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { register } from "../api/auth";

export default function Register() {

  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {

    e.preventDefault();

    setLoading(true);
    setError("");

    try {

      await register({
        full_name: fullName,
        email,
        password,
      });

      alert("Registration successful!");

      navigate("/login");

    } catch (err) {

      console.error(err);

      setError(
        err?.response?.data?.detail ||
        "Registration failed."
      );

    } finally {

      setLoading(false);

    }

  }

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

        <h2 style={{ textAlign: "center" }}>
          HR Registration
        </h2>

        <form onSubmit={handleSubmit}>

          <div style={{ marginBottom: 15 }}>

            <label>Full Name</label>

            <input
              className="input"
              value={fullName}
              onChange={(e) =>
                setFullName(e.target.value)
              }
              required
            />

          </div>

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
            <p style={{ color: "red" }}>
              {error}
            </p>
          )}

          <button
            className="btn btn-primary"
            style={{ width: "100%" }}
            disabled={loading}
          >
            {loading
              ? "Creating..."
              : "Register"}
          </button>

        </form>

        <p
          style={{
            textAlign: "center",
            marginTop: 20,
          }}
        >
          Already have an account?{" "}
          <Link to="/login">
            Login
          </Link>
        </p>

      </div>

    </div>

  );
}