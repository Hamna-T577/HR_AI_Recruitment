import React, { useEffect, useState } from "react";
import { getCandidateNotes, addCandidateNote } from "../../api";
import ScheduleInterviewModal from "./ScheduleInterviewModal";
const Badge = ({ children, color = "#2563eb" }) => (
  <span
    style={{
      display: "inline-block",
      background: color,
      color: "#fff",
      padding: "6px 12px",
      borderRadius: "20px",
      fontSize: "12px",
      margin: "4px",
      fontWeight: 600,
    }}
  >
    {children}
  </span>
);

const Section = ({ title, children }) => (
  <div className="profile-section">
    <h3>{title}</h3>
    {children}
  </div>
);

export default function CandidateProfileModal({
  candidate,
  onClose,
  showScheduleButton = false,
}) {
  if (!candidate) return null;

  // 2. State variables for Recruiter Notes
  const [notes, setNotes] = useState([]);
  const [noteText, setNoteText] = useState("");
  const [loadingNotes, setLoadingNotes] = useState(false);
  const [savingNote, setSavingNote] = useState(false);
  const [showScheduleModal, setShowScheduleModal] = useState(false);

  // 3. Functions for loading and adding notes
  const loadNotes = async () => {
    if (!candidate?.id) return;
    try {
      setLoadingNotes(true);
      const data = await getCandidateNotes(candidate.id);
      setNotes(data.notes || []);
    } catch (error) {
      console.error(error);
    } finally {
      setLoadingNotes(false);
    }
  };

  const handleAddNote = async () => {
    if (!noteText.trim()) return;
    try {
      setSavingNote(true);
      await addCandidateNote(candidate.id, noteText);
      setNoteText("");
      await loadNotes();
    } catch (error) {
      console.error(error);
      alert("Failed to save note.");
    } finally {
      setSavingNote(false);
    }
  };

  useEffect(() => {
    loadNotes();
  }, [candidate?.id]);

  const skills = candidate.skills || [];
  const certifications = candidate.certifications || [];
  const education = candidate.education || [];
  const experience = candidate.experience || [];
  const projects = candidate.projects || [];

  return (
    <div className="modal-overlay">
      <div className="candidate-modal">
        {/* Header */}
        <div className="candidate-modal-header">
          <div>
            <h2>{candidate.name}</h2>
            <p>{candidate.email}</p>
            <p>{candidate.phone || "-"}</p>
          </div>
          <button className="close-btn" onClick={onClose}>
            ✕
          </button>
        </div>

        {/* Basic Info */}
        <Section title="Basic Information">
          <div className="profile-grid">
            <div>
              <strong>Location</strong>
              <p>{candidate.location || "-"}</p>
            </div>
            <div>
              <strong>Experience</strong>
              <p>{candidate.experience_years || 0} Years</p>
            </div>
            <div>
              <strong>Current Company</strong>
              <p>{candidate.current_company || "-"}</p>
            </div>
            <div>
              <strong>Expected Salary</strong>
              <p>{candidate.expected_salary || "-"}</p>
            </div>
            <div>
              <strong>Notice Period</strong>
              <p>{candidate.notice_period_days || "-"} Days</p>
            </div>
            <div>
              <strong>Pipeline</strong>
              <p>{candidate.pipeline_status}</p>
            </div>
          </div>
        </Section>

        {/* ATS */}
        <Section title="Evaluation">
          <Badge color="#16a34a">
            ATS Score : {candidate.ats_score || "--"}%
          </Badge>
          <Badge color="#2563eb">
            Match Score : {candidate.match_score || "--"}%
          </Badge>
        </Section>

        {/* Skills */}
        <Section title="Skills">
          {skills.length === 0 ? (
            <p>No skills available.</p>
          ) : (
            <div className="chip-container">
              {skills.map((skill, index) => (
                <Badge key={index} color="#2563eb">
                  {skill}
                </Badge>
              ))}
            </div>
          )}
        </Section>

        {/* Certifications */}
        <Section title="Certifications">
          {certifications.length === 0 ? (
            <p>No certifications.</p>
          ) : (
            <div className="chip-container">
              {certifications.map((cert, index) => (
                <Badge key={index} color="#7c3aed">
                  {cert}
                </Badge>
              ))}
            </div>
          )}
        </Section>

        {/* Experience */}
        <Section title="Experience">
          {experience.length === 0 ? (
            <p>No experience records.</p>
          ) : (
            experience.map((exp, index) => (
              <div key={index} className="timeline-card">
                <h4>{exp.designation || exp.role || "Role"}</h4>
                <p>
                  <strong>Company:</strong> {exp.company}
                </p>
                <p>
                  <strong>Duration:</strong> {exp.duration}
                </p>
                <p>{exp.description}</p>
              </div>
            ))
          )}
        </Section>

        {/* Education */}
        <Section title="Education">
          {education.length === 0 ? (
            <p>No education records.</p>
          ) : (
            education.map((edu, index) => (
              <div key={index} className="timeline-card">
                <h4>{edu.degree}</h4>
                <p>{edu.institution}</p>
                <p>{edu.year}</p>
              </div>
            ))
          )}
        </Section>

        {/* Projects */}
        <Section title="Projects">
          {projects.length === 0 ? (
            <p>No projects available.</p>
          ) : (
            projects.map((project, index) => (
              <div key={index} className="timeline-card">
                <h4>{project.title || project.name}</h4>
                <p>{project.description}</p>
                {project.technologies && (
                  <div className="chip-container">
                    {project.technologies.map((tech, i) => (
                      <Badge key={i} color="#0f766e">
                        {tech}
                      </Badge>
                    ))}
                  </div>
                )}
              </div>
            ))
          )}
        </Section>

        {/* Resume */}
        <Section title="Resume Summary">
          <div className="resume-box">
            {candidate.resume_summary || "Resume summary unavailable."}
          </div>
        </Section>

        {/* 4. Recruiter Notes UI */}
        <Section title="Recruiter Notes">
          <textarea
            rows={4}
            className="note-textarea"
            placeholder="Write a recruiter note..."
            value={noteText}
            onChange={(e) => setNoteText(e.target.value)}
          />

          <button
            className="btn-primary"
            onClick={handleAddNote}
            disabled={savingNote}
            style={{ marginTop: "12px" }}
          >
            {savingNote ? "Saving..." : "Add Note"}
          </button>

          <hr style={{ margin: "20px 0" }} />

          {loadingNotes ? (
            <p>Loading notes...</p>
          ) : notes.length === 0 ? (
            <p>No recruiter notes yet.</p>
          ) : (
            notes.map((note) => (
              <div key={note.id} className="timeline-card">
                <h4>{note.hr_name}</h4>
                <small>
                  {new Date(note.created_at).toLocaleString()}
                </small>
                <p style={{ marginTop: "10px" }}>{note.note_text}</p>
              </div>
            ))
          )}
        </Section>

        {/* Footer */}
        <div className="modal-footer">

  {showScheduleButton && (
  <button
    className="btn-primary"
    onClick={() => setShowScheduleModal(true)}
  >
    Schedule Interview
  </button>
)}

  {/* {candidate.resume_storage_path && (
    <button
      className="btn-primary"
      onClick={() =>
        window.open(candidate.resume_storage_path, "_blank")
      }
    >
      View Resume
    </button>
  )} */}

  <button
    className="btn-secondary"
    onClick={onClose}
  >
    Close
  </button>

</div>
        {showScheduleButton && showScheduleModal && (
  <ScheduleInterviewModal
    candidate={candidate}
    onClose={() => setShowScheduleModal(false)}
  />
)}

      </div>
    </div>
  );
}