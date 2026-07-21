import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { candidateRegister } from "../api/candidateApi";

export default function CandidateRegister() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const changeHandler = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const submitHandler = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");

    try {
      await candidateRegister(form);

      alert("Registration Successful");

      navigate("/candidate/login");

    } catch (err) {

      console.log(err);

      setError(
        err?.response?.data?.detail ||
        "Registration Failed"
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
        style={{
          width: 420,
        }}
      >
        <h2
          style={{
            textAlign: "center",
            marginBottom: 25,
          }}
        >
          Candidate Registration
        </h2>

        <form onSubmit={submitHandler}>

          <div style={{ marginBottom: 15 }}>
            <label>Full Name</label>

            <input
              className="input"
              name="full_name"
              value={form.full_name}
              onChange={changeHandler}
              required
            />
          </div>

          <div style={{ marginBottom: 15 }}>
            <label>Email</label>

            <input
              className="input"
              type="email"
              name="email"
              value={form.email}
              onChange={changeHandler}
              required
            />
          </div>

          <div style={{ marginBottom: 15 }}>
            <label>Password</label>

            <input
              className="input"
              type="password"
              name="password"
              value={form.password}
              onChange={changeHandler}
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
            style={{
              width: "100%",
            }}
            disabled={loading}
          >
            {loading ? "Creating..." : "Register"}
          </button>

        </form>

        <p
          style={{
            marginTop: 20,
            textAlign: "center",
          }}
        >
          Already have an account?{" "}
          <Link to="/candidate/login">
            Login
          </Link>
        </p>

      </div>
    </div>
  );
}