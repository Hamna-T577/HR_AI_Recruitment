import React, { useEffect, useState } from 'react';
import { getAnalytics } from '../api';
import StatCard from '../components/StatCard';

const Analytics = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await getAnalytics();
        setData(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetch();
  }, []);

  if (loading) return <div>Loading...</div>;

  const totals = data?.totals || {};

  return (
    <div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px' }}>
        <StatCard label="Total Jobs" value={totals.total_jobs} emoji="💼" />
        <StatCard label="Published" value={totals.published_jobs} emoji="🟢" />
        <StatCard label="Draft" value={totals.draft_jobs} emoji="📝" />
        <StatCard label="Closed" value={totals.closed_jobs} emoji="🔒" />
        <StatCard label="Candidates" value={totals.total_candidates} emoji="👥" />
      </div>

      <div className="card">
        <h3>Jobs per Company</h3>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          {data.jobs_per_company?.map((item) => (
            <div key={item.company} style={{ background: '#eef2ff', padding: '8px 16px', borderRadius: '8px' }}>
              {item.company}: {item.count}
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <h3>Published vs Draft</h3>
        {data.published_vs_draft?.map((item) => (
          <div key={item.status} style={{ display: 'flex', alignItems: 'center', marginBottom: '8px' }}>
            <span style={{ width: '100px' }}>{item.status}</span>
            <div style={{ flex: 1, background: '#e5e7eb', borderRadius: '8px', height: '24px' }}>
              <div style={{ width: `${(item.count / totals.total_jobs) * 100}%`, background: '#2563EB', height: '100%', borderRadius: '8px' }}></div>
            </div>
            <span style={{ marginLeft: '8px' }}>{item.count}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Analytics;