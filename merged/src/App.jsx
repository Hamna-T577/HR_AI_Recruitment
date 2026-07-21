import CandidateLogin from "./pages/CandidateLogin";
import CandidateRegister from "./pages/CandidateRegister";
import CandidateChat from "./pages/CandidateChat";

import React, { useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import CandidateDetails from "./pages/CandidateDetails";
import Sidebar from "./components/Sidebar";
import TopNavbar from "./components/TopNavbar";

import Dashboard from "./pages/Dashboard";
import AIAssistant from "./pages/AIAssistant";
import Jobs from "./pages/Jobs";
import JobDetails from "./pages/JobDetails";
import Candidates from "./pages/Candidates";
import Analytics from "./pages/Analytics";

import Login from "./pages/Login";
import Register from "./pages/Register";

import ProtectedRoute from "./components/ProtectedRoute";
import { useAuth } from "./context/AuthContext";

const MainLayout = ({
  children,
  title,
  noPadding,
}) => {

  const [collapsed, setCollapsed] = useState(false);

  return (
    <div className="app-container">

      <Sidebar
        collapsed={collapsed}
        onToggle={() => setCollapsed(!collapsed)}
      />

      <div className="main-content">

        <TopNavbar title={title} />

        <div
          className={`content-area${
            noPadding
              ? " content-area--flush"
              : ""
          }`}
        >
          {children}
        </div>

      </div>

    </div>
  );
};

function App() {

  const { isAuthenticated } = useAuth();

  return (

    <BrowserRouter>



      <Routes>


      
                <Route
              path="/candidate/login"
              element={<CandidateLogin />}
          />

          <Route
              path="/candidate/register"
              element={<CandidateRegister />}
          />

          <Route
              path="/candidate/chat"
              element={<CandidateChat />}
          />
        {/* ---------------- Public Routes ---------------- */}
        <Route
    path="/hr/dashboard"
    element={
        <ProtectedRoute>
            <MainLayout title="Dashboard">
                <Dashboard />
            </MainLayout>
        </ProtectedRoute>
    }
/>

        <Route
    path="/hr/login"
    element={<Login />}
/>

<Route
    path="/hr/register"
    element={<Register />}
/>
        {/* ---------------- Protected Routes ---------------- */}

        <Route
          path="/"
          element={
            <ProtectedRoute>

              <MainLayout
                title="AI HR Assistant"
                noPadding
              >
                <AIAssistant />
              </MainLayout>

            </ProtectedRoute>
          }
        />

        <Route
          path="/assistant"
          element={
            <ProtectedRoute>

              <MainLayout
                title="AI HR Assistant"
                noPadding
              >
                <AIAssistant />
              </MainLayout>

            </ProtectedRoute>
          }
        />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>

              <MainLayout title="Dashboard">
                <Dashboard />
              </MainLayout>

            </ProtectedRoute>
          }
        />

        <Route
          path="/jobs"
          element={
            <ProtectedRoute>

              <MainLayout title="Jobs">
                <Jobs />
              </MainLayout>

            </ProtectedRoute>
          }
        />

        <Route
          path="/jobs/:id"
          element={
            <ProtectedRoute>

              <MainLayout title="Job Details">
                <JobDetails />
              </MainLayout>

            </ProtectedRoute>
          }
        />

        <Route
          path="/candidates"
          element={
            <ProtectedRoute>

              <MainLayout title="Candidates">
                <Candidates />
              </MainLayout>

            </ProtectedRoute>
          }
        />
        <Route
            path="/candidate/:id"
            element={<CandidateDetails />}
        />

        <Route
          path="/analytics"
          element={
            <ProtectedRoute>

              <MainLayout title="Analytics">
                <Analytics />
              </MainLayout>

            </ProtectedRoute>
          }
        />

      </Routes>

    </BrowserRouter>

  );
}




export default App;