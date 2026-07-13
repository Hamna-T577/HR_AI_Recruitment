import React from 'react';

const FilterBar = ({ search, onSearchChange, companies, selectedCompany, onCompanyChange, statuses, selectedStatus, onStatusChange }) => {
  return (
    <div style={{ display: 'flex', gap: '12px', marginBottom: '16px', flexWrap: 'wrap' }}>
      <input
        className="input"
        placeholder="🔍 Search..."
        value={search}
        onChange={(e) => onSearchChange(e.target.value)}
        style={{ flex: 2, minWidth: '200px' }}
      />
      {companies && (
        <select
          className="select"
          value={selectedCompany}
          onChange={(e) => onCompanyChange(e.target.value)}
          style={{ flex: 1, minWidth: '150px' }}
        >
          <option value="">All Companies</option>
          {companies.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      )}
      {statuses && (
        <select
          className="select"
          value={selectedStatus}
          onChange={(e) => onStatusChange(e.target.value)}
          style={{ flex: 1, minWidth: '120px' }}
        >
          <option value="">All Statuses</option>
          {statuses.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      )}
    </div>
  );
};

export default FilterBar;