import React from "react";

const getPipelineColor = (status = "") => {
  switch (status.toLowerCase()) {
    case "applied":
      return "#2563eb";

    case "screening":
      return "#f59e0b";

    case "shortlisted":
      return "#7c3aed";

    case "interview":
      return "#0891b2";

    case "selected":
      return "#16a34a";

    case "rejected":
      return "#dc2626";

    default:
      return "#6b7280";
  }
};

const ScoreBadge = ({ label, value, color }) => (
  <div
    style={{
      background: color,
      color: "#fff",
      padding: "6px 12px",
      borderRadius: "20px",
      fontSize: "12px",
      fontWeight: 600,
      display: "inline-flex",
      alignItems: "center",
      gap: 6,
    }}
  >
    {label}: {value ?? "-"}
  </div>
);

export default function CandidateResultCard({
  candidate,
  onViewProfile,
  onScheduleInterview,

}) {
  return (
    <div className="candidate-card">

      {/* Header */}

      <div className="candidate-card-header">

        <div>
          <h3>{candidate.name}</h3>

          <p className="candidate-email">
            {candidate.email}
          </p>

        </div>

        <span
          className="pipeline-badge"
          style={{
            background: getPipelineColor(
              candidate.pipeline_status
            ),
          }}
        >
          {candidate.pipeline_status}
        </span>

      </div>

      {/* ATS + Match */}

      <div className="candidate-score-row">

        <ScoreBadge
          label="ATS"
          value={
            candidate.ats_score
              ? `${candidate.ats_score}%`
              : "--"
          }
          color="#16a34a"
        />

        <ScoreBadge
          label="Match"
          value={
            candidate.match_score
              ? `${candidate.match_score}%`
              : "--"
          }
          color="#2563eb"
        />

      </div>

      {/* Details */}

      <div className="candidate-details">

        <div>
          <strong>Experience</strong>

          <p>
            {candidate.experience_years || 0} Years
          </p>

        </div>

        <div>
          <strong>Current Company</strong>

          <p>
            {candidate.current_company || "-"}
          </p>

        </div>

        <div>
          <strong>Location</strong>

          <p>
            {candidate.location || "-"}
          </p>

        </div>

      </div>

      {/* Skills */}

      {candidate.skills &&
        candidate.skills.length > 0 && (
          <>

            <h4 className="section-title">
              Skills
            </h4>

            <div className="skills-container">

              {candidate.skills.map((skill, index) => (
                <span
                  key={index}
                  className="skill-chip"
                >
                  {skill}
                </span>
              ))}

            </div>

          </>
        )}

      {/* Resume Summary */}

      {candidate.resume_summary && (
        <>

          <h4 className="section-title">
            Resume Summary
          </h4>

          <p className="resume-summary">
            {candidate.resume_summary}
          </p>

        </>
      )}

      {/* Matched Terms */}

      {candidate.matched_terms &&
        candidate.matched_terms.length > 0 && (
          <>

            <h4 className="section-title">
              Matched On
            </h4>

            <div className="skills-container">

              {candidate.matched_terms.map(
                (term, index) => (
                  <span
                    key={index}
                    className="matched-chip"
                  >
                    {term}
                  </span>
                )
              )}

            </div>

          </>
        )}

      {/* Buttons */}

      <div className="candidate-actions">

        <button
          className="btn-primary"
          onClick={() => onViewProfile(candidate)}
        >
          View Profile
        </button>

        {candidate.resume_storage_path && (
          <button
            className="btn-secondary"
            onClick={() =>
              window.open(
                candidate.resume_storage_path,
                "_blank"
              )
            }
          >
            View Resume
          </button>
        
          
        )}
        

      </div>

    </div>
  );
}