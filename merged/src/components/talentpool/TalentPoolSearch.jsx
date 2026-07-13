import React from "react";

const PIPELINE_OPTIONS = [
  "",
  "applied",
  "screening",
  "shortlisted",
  "interview",
  "selected",
  "rejected",
];

export default function TalentPoolSearch({
  filters,
  onChange,
  onSearch,
  onReset,
  searching,
}) {
  const handleChange = (field, value) => {
    onChange({
      ...filters,
      [field]: value,
    });
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      onSearch();
    }
  };

  return (
    <div className="talentpool-search-card">

      <div className="search-header">
        <div>
          <h2>Talent Pool Search</h2>
          <p>
            Search candidates using skills, projects, experience,
            company, or location.
          </p>
        </div>
      </div>

      <div className="search-grid">

        {/* Keyword */}

        <div className="search-field">
          <label>Keyword</label>

          <input
            type="text"
            placeholder="Python, FastAPI, AI Developer..."
            value={filters.query}
            onChange={(e) =>
              handleChange("query", e.target.value)
            }
            onKeyDown={handleKeyDown}
          />
        </div>

        {/* Experience */}

        <div className="search-field">
          <label>Minimum Experience</label>

          <input
            type="number"
            min="0"
            placeholder="Years"
            value={filters.experience}
            onChange={(e) =>
              handleChange(
                "experience",
                e.target.value
              )
            }
          />
        </div>

        {/* Location */}

        <div className="search-field">
          <label>Location</label>

          <input
            type="text"
            placeholder="Kochi"
            value={filters.location}
            onChange={(e) =>
              handleChange(
                "location",
                e.target.value
              )
            }
          />
        </div>

        {/* Company */}

        <div className="search-field">
          <label>Current Company</label>

          <input
            type="text"
            placeholder="Infosys"
            value={filters.company}
            onChange={(e) =>
              handleChange(
                "company",
                e.target.value
              )
            }
          />
        </div>

        {/* Pipeline */}

        <div className="search-field">
          <label>Pipeline Status</label>

          <select
            value={filters.pipeline_status}
            onChange={(e) =>
              handleChange(
                "pipeline_status",
                e.target.value
              )
            }
          >
            {PIPELINE_OPTIONS.map((item) => (
              <option
                key={item}
                value={item}
              >
                {item === ""
                  ? "All"
                  : item.charAt(0).toUpperCase() +
                    item.slice(1)}
              </option>
            ))}
          </select>
        </div>

      </div>

      <div className="search-actions">

        <button
          className="btn-primary"
          disabled={searching}
          onClick={onSearch}
        >
          {searching
            ? "Searching..."
            : "Search Candidates"}
        </button>

        <button
          className="btn-secondary"
          disabled={searching}
          onClick={onReset}
        >
          Reset
        </button>

      </div>

    </div>
  );
}