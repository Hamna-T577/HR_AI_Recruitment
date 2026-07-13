import React, { useEffect, useState } from 'react';
import { getJobs, getCompanies, publishJob } from '../api';
import FilterBar from '../components/FilterBar';
import Pagination from '../components/Pagination';
import JobRow from '../components/JobRow';
import { useNavigate } from 'react-router-dom';

const Jobs = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [company, setCompany] = useState('');
  const [status, setStatus] = useState('');
  const [companies, setCompanies] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const navigate = useNavigate();

  const fetchJobs = async () => {
    setLoading(true);
    try {
      const res = await getJobs({
        search: search || undefined,
        company: company || undefined,
        status: status || undefined,
        page,
        page_size: 10,
      });
      setJobs(res.data.jobs || []);
      setTotalPages(res.data.total_pages || 1);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const getCompaniesList = async () => {
      try {
        const res = await getCompanies();
        setCompanies(res.data.companies || []);
      } catch (err) {}
    };
    getCompaniesList();
  }, []);

  useEffect(() => {
    fetchJobs();
  }, [search, company, status, page]);

  const handlePublish = async (jobId) => {
    try {
      await publishJob(jobId);
      fetchJobs();
    } catch (err) {
      alert('Publish failed');
    }
  };

  const handleView = (jobId) => {
    navigate(`/jobs/${jobId}`);
  };

  return (
    <div>
      <FilterBar
        search={search}
        onSearchChange={setSearch}
        companies={companies}
        selectedCompany={company}
        onCompanyChange={setCompany}
        statuses={['draft', 'published', 'closed']}
        selectedStatus={status}
        onStatusChange={setStatus}
      />

      {loading ? (
        <div>Loading...</div>
      ) : (
        <>
          <table className="table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Company</th>
                <th>Location</th>
                <th>Type</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {jobs.map((job) => (
                <JobRow key={job.id} job={job} onView={handleView} onPublish={handlePublish} />
              ))}
            </tbody>
          </table>
          <Pagination currentPage={page} totalPages={totalPages} onPageChange={setPage} />
        </>
      )}
    </div>
  );
};

export default Jobs;