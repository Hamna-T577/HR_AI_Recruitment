import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getJobs, getQuestions, updateQuestion, deleteQuestion, addQuestion, reorderQuestions, callAIAssistant, publishJob } from '../api';

const JobDetails = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [job, setJob] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [newQuestion, setNewQuestion] = useState('');
  const [questionType, setQuestionType] = useState('technical');
  const [aiPrompt, setAiPrompt] = useState('');
  const [aiHistory, setAiHistory] = useState([]);
  const [published, setPublished] = useState(false);

  useEffect(() => {
    const fetchJob = async () => {
      try {
        // Assume GET /jobs with id filter, but no specific endpoint. We'll use jobs list and find.
        const res = await getJobs({ search: id }); // not ideal, but we will implement later maybe with /jobs/{id}?
        // Actually backend doesn't have single job endpoint, so we will load all jobs and find by id.
        // For simplicity, we'll just load all jobs and set the first one. That's not correct; in real we need an endpoint.
        // As a workaround, we'll fetch all jobs with page_size=100 and find the job.
        const allRes = await getJobs({ page_size: 100 });
        const found = allRes.data.jobs.find(j => j.id === id);
        setJob(found);
        if (found) {
          const qRes = await getQuestions(id);
          setQuestions(qRes.data);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchJob();
  }, [id]);

  const handlePublish = async () => {
    try {
      await publishJob(id);
      setPublished(true);
      alert('Job published');
    } catch (err) {
      alert('Publish failed');
    }
  };

  const handleCopyLink = () => {
    const token = job?.apply_link_token;
    if (token) {
      navigator.clipboard.writeText(`http://127.0.0.1:8501/apply/${token}`);
      alert('Link copied');
    }
  };

  const handleAddQuestion = async () => {
    if (newQuestion.trim()) {
      await addQuestion(id, newQuestion.trim(), questionType);
      const res = await getQuestions(id);
      setQuestions(res.data);
      setNewQuestion('');
    }
  };

  const handleUpdateQ = async (qId, newText) => {
    await updateQuestion(qId, newText);
    const res = await getQuestions(id);
    setQuestions(res.data);
  };

  const handleDeleteQ = async (qId) => {
    await deleteQuestion(qId);
    const res = await getQuestions(id);
    setQuestions(res.data);
  };

  const handleMove = async (index, direction) => {
    const newArr = [...questions];
    const targetIndex = direction === 'up' ? index - 1 : index + 1;
    if (targetIndex < 0 || targetIndex >= newArr.length) return;
    [newArr[index], newArr[targetIndex]] = [newArr[targetIndex], newArr[index]];
    const ids = newArr.map(q => q.id);
    await reorderQuestions(id, ids);
    const res = await getQuestions(id);
    setQuestions(res.data);
  };

  const handleAIAssistant = async () => {
    if (aiPrompt.trim()) {
      try {
        const res = await callAIAssistant(id, aiPrompt.trim());
        setQuestions(res.data.questions);
        setAiHistory([...aiHistory, { role: 'hr', content: aiPrompt }, { role: 'ai', content: 'Questions updated.' }]);
        setAiPrompt('');
      } catch (err) {
        alert('AI request failed');
      }
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!job) return <div>Job not found</div>;

  return (
    <div>
      <div className="card">
        <h2>{job.title} <span className={`badge badge-${job.status === 'published' ? 'success' : job.status === 'draft' ? 'warning' : 'danger'}`}>{job.status}</span></h2>
        <p><strong>Company:</strong> {job.company_name} | <strong>Location:</strong> {job.location} | <strong>Type:</strong> {job.employment_type}</p>
        <div style={{ marginTop: '12px' }}>
          {!published && job.status === 'draft' && (
            <button className="btn btn-success" onClick={handlePublish}>Publish</button>
          )}
          <button className="btn btn-outline" onClick={handleCopyLink}>Copy Apply Link</button>
        </div>
      </div>

      <div className="card">
        <h4>Summary</h4>
        <p>{job.summary}</p>
        <h4>Responsibilities</h4>
        <p>{job.responsibilities}</p>
        <h4>Requirements</h4>
        <p>{job.requirements}</p>
        <h4>Benefits</h4>
        <p>{job.benefits}</p>
        <h4>Skills</h4>
        <p>{(job.required_skills || []).join(', ')}</p>
      </div>

      <div className="card">
        <h3>Screening Questions</h3>
        {questions.map((q, idx) => (
          <ScreeningQuestion
            key={q.id}
            question={q}
            index={idx}
            onUpdate={handleUpdateQ}
            onDelete={handleDeleteQ}
            onMoveUp={() => handleMove(idx, 'up')}
            onMoveDown={() => handleMove(idx, 'down')}
          />
        ))}
        <div style={{ marginTop: '16px' }}>
          <textarea className="input" placeholder="New question..." value={newQuestion} onChange={e => setNewQuestion(e.target.value)} rows={2} />
          <select className="select" value={questionType} onChange={e => setQuestionType(e.target.value)}>
            <option value="technical">Technical</option>
            <option value="experience">Experience</option>
            <option value="behavioral">Behavioral</option>
            <option value="hr">HR</option>
          </select>
          <button className="btn btn-primary btn-sm" onClick={handleAddQuestion}>Add</button>
        </div>

        <div className="copilot-container">
          <h4>AI HR Copilot</h4>
          <textarea className="input" placeholder="Ask AI to modify questions..." value={aiPrompt} onChange={e => setAiPrompt(e.target.value)} rows={3} />
          <button className="btn btn-primary btn-sm" onClick={handleAIAssistant}>Ask AI</button>
          {aiHistory.map((entry, idx) => (
            <div key={idx} style={{ background: '#fff', color: '#333', padding: '8px', marginTop: '8px' }}>
              <strong>{entry.role === 'hr' ? 'HR' : 'AI'}:</strong> {entry.content}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

// Reusing ScreeningQuestion component but with move buttons. We'll create a local version.
const ScreeningQuestion = ({ question, index, onUpdate, onDelete, onMoveUp, onMoveDown }) => {
  const [editing, setEditing] = useState(false);
  const [editText, setEditText] = useState(question.question);

  return (
    <div className="question-card">
      <div className="question-header">Question {index + 1}</div>
      {editing ? (
        <>
          <textarea className="input" value={editText} onChange={e => setEditText(e.target.value)} rows={2} />
          <button className="btn btn-primary btn-sm" onClick={() => { onUpdate(question.id, editText); setEditing(false); }}>Save</button>
          <button className="btn btn-outline btn-sm" onClick={() => setEditing(false)}>Cancel</button>
        </>
      ) : (
        <>
          <p>{question.question}</p>
          <div className="question-actions">
            <button className="btn btn-outline btn-sm" onClick={() => setEditing(true)}>Edit</button>
            <button className="btn btn-outline btn-sm" onClick={() => onDelete(question.id)}>Delete</button>
            <button className="btn btn-outline btn-sm" onClick={onMoveUp}>↑</button>
            <button className="btn btn-outline btn-sm" onClick={onMoveDown}>↓</button>
          </div>
        </>
      )}
    </div>
  );
};

export default JobDetails;