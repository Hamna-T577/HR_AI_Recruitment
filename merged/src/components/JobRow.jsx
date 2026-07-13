import React from 'react';

const JobRow = ({ job, onView, onPublish }) => {
  const status = job.status?.toLowerCase() || 'draft';
  const badgeClass = status === 'published' ? 'badge-success' : status === 'draft' ? 'badge-warning' : 'badge-danger';

  const copyLink = () => {
    const token = job.apply_link_token;
    if (token) {
      const link = `http://127.0.0.1:8501/apply/${token}`;
      navigator.clipboard.writeText(link);
      alert('Link copied!');
    } else {
      alert('No apply link available.');
    }
  };

  return (
    <tr>
      <td><strong>{job.title}</strong></td>
      <td>{job.company_name || '—'}</td>
      <td>{job.location || '—'}</td>
      <td>{job.employment_type || '—'}</td>
      <td><span className={`badge ${badgeClass}`}>{status}</span></td>
      <td>
        <div className="question-actions">
          <button className="btn btn-outline btn-sm" onClick={() => onView(job.id)}>View</button>
          {status === 'draft' && (
            <button className="btn btn-success btn-sm" onClick={() => onPublish(job.id)}>Publish</button>
          )}
          <button className="btn btn-outline btn-sm" onClick={copyLink}>Copy Link</button>
          <button className="btn btn-outline btn-sm" disabled>Close</button>
          <button className="btn btn-outline btn-sm" disabled>Delete</button>
        </div>
      </td>
    </tr>
  );
};

export default JobRow;