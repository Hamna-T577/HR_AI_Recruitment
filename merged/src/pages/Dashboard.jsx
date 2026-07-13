import React, { useEffect, useState } from 'react';
import { getDashboard, getJobs, getCompanies } from '../api';
import StatCard from '../components/StatCard';
import FilterBar from '../components/FilterBar';
import LoadingSkeleton from '../components/LoadingSkeleton';
import { useNavigate } from 'react-router-dom';

const Dashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [company, setCompany] = useState('');
  const [companies, setCompanies] = useState([]);
  const [jobs, setJobs] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await getDashboard();
        setData(res.data);
        const compRes = await getCompanies();
        setCompanies(compRes.data.companies || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  useEffect(() => {
    const fetchFilteredJobs = async () => {
      try {
        const res = await getJobs({ search: search || undefined, company: company || undefined, page: 1, page_size: 5 });
        setJobs(res.data.jobs || []);
      } catch (err) {
        console.error(err);
      }
    };
    if (!loading) fetchFilteredJobs();
  }, [search, company, loading]);

  if (loading) return <div><LoadingSkeleton height="200px" /> <LoadingSkeleton height="200px" /></div>;

  const totals = data?.totals || data || {};

  return (
    <div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px' }}>
        <StatCard label="Total Jobs" value={totals.total_jobs || 0} emoji="💼" />
        <StatCard label="Published" value={totals.published_jobs || 0} emoji="🟢" />
        <StatCard label="Draft" value={totals.draft_jobs || 0} emoji="📝" />
        <StatCard label="Closed" value={totals.closed_jobs || 0} emoji="🔒" />
        <StatCard label="Total Candidates" value={totals.total_candidates || 0} emoji="👥" />
      </div>

      <FilterBar
        search={search}
        onSearchChange={setSearch}
        companies={companies}
        selectedCompany={company}
        onCompanyChange={setCompany}
      />

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
        <div className="card">
          <h3>Recent Jobs</h3>
          {jobs.length === 0 ? <p>No jobs found.</p> : (
            jobs.map((job) => (
              <div key={job.id} style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
                <strong>{job.title}</strong> - {job.company_name} ({job.status})
              </div>
            ))
          )}
        </div>
        <div className="card">
          <h3>Recent Candidates</h3>
          {data.recent_candidates?.length === 0 ? <p>No candidates yet.</p> : (
            data.recent_candidates?.map((c) => (
              <div key={c.id} style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
                <strong>{c.name}</strong> - {c.email}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;