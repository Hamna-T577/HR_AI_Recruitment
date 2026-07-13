import React from 'react';

const CandidateRow = ({ candidate }) => {
  const pipelineStatus = candidate.pipeline_status?.toLowerCase() || 'applied';
  const badgeClass = {
    applied: 'badge-primary',
    screening: 'badge-primary',
    shortlisted: 'badge-success',
    interview: 'badge-warning',
    selected: 'badge-success',
    rejected: 'badge-danger',
  }[pipelineStatus] || 'badge-primary';

  return (
    <tr>
      <td><strong>{candidate.name}</strong></td>
      <td>{candidate.email}</td>
      <td>{candidate.applied_job_title || '—'}</td>
      <td>
        <span className={`badge ${badgeClass}`}>{pipelineStatus}</span>
      </td>
      <td>{candidate.ats_score ?? '—'}</td>
      <td>
        <div className="question-actions">
          <button className="btn btn-outline btn-sm" disabled>View Profile</button>
          <button className="btn btn-outline btn-sm" disabled>Resume</button>
        </div>
      </td>
    </tr>
  );
};

export default CandidateRow;