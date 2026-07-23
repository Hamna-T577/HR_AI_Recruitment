// frontend/src/pages/Candidates.jsx
import { useEffect, useState, useCallback } from "react";
import { getCandidates, searchCandidates } from "../api";
import TalentPoolSearch from "../components/talentpool/TalentPoolSearch";
import CandidateResultCard from "../components/talentpool/CandidateResultCard";
import CandidateProfileModal from "../components/talentpool/CandidateProfileModal";
import "./Candidates.css";
import "../components/talentpool/TalentPool.css";
import ScheduleInterviewModal from "../components/talentpool/ScheduleInterviewModal";

const PAGE_SIZE = 20;

const EMPTY_FILTERS = {
  query: "",
  experience: "",
  location: "",
  company: "",
  pipeline_status: "",
};

export default function Candidates() {
  // ----- existing default list -----
  const [candidates, setCandidates] = useState([]);
  const [loadingList, setLoadingList] = useState(true);

  // ----- talent pool search state -----
  const [searchActive, setSearchActive] = useState(false);
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [results, setResults] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState("");

  // ----- profile modal -----
  const [selected, setSelected] = useState(null);
  const [scheduleCandidate, setScheduleCandidate] = useState(null);

  // Load the normal candidate list once (unchanged behaviour).
  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        const data = await getCandidates();
        if (mounted) setCandidates(data.candidates || []);
      } catch (e) {
        console.error("Failed to load candidates", e);
      } finally {
        if (mounted) setLoadingList(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, []);

  const runSearch = useCallback(
    async (nextPage = 1) => {
      setSearching(true);
      setError("");
      try {
        const params = {
  query: filters.query,
  location: filters.location,
  company: filters.company,
  pipeline_status: filters.pipeline_status,
  page: nextPage,
  page_size: PAGE_SIZE,
};

// Only send experience if the user entered a value
if (
  filters.experience !== "" &&
  filters.experience !== null &&
  filters.experience !== undefined
) {
  params.experience = Number(filters.experience);
}

const data = await searchCandidates(params);
        setResults(data.results || []);
        setTotal(data.total || 0);
        setPage(data.page || nextPage);
        setSearchActive(true);
      } catch (e) {
        console.error(e);
        setError("Search failed. Please try again.");
      } finally {
        setSearching(false);
      }
    },
    [filters]
  );

  const handleSearch = () => runSearch(1);

  const handleReset = () => {
    setFilters(EMPTY_FILTERS);
    setResults([]);
    setTotal(0);
    setPage(1);
    setSearchActive(false);
    setError("");
  };

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return (
    <div className="candidates-page">
      <div className="candidates-header">
        <h1>Candidates</h1>
        <p className="candidates-subtitle">Talent Pool</p>
      </div>

      <TalentPoolSearch
        filters={filters}
        onChange={setFilters}
        onSearch={handleSearch}
        onReset={handleReset}
        searching={searching}
      />

      {error && <div className="talentpool-error">{error}</div>}

      {searchActive ? (
        <div className="talentpool-results">
          <div className="talentpool-results-meta">
            {searching
              ? "Searching..."
              : `${total} candidate${total === 1 ? "" : "s"} found`}
          </div>

          {!searching && results.length === 0 && (
            <div className="talentpool-empty">
              No candidates match your search.
            </div>
          )}

          <div className="talentpool-grid">
            {results.map((c) => (
              <CandidateResultCard
                key={c.id}
                candidate={c}
                onViewProfile={() => setSelected(c)}
                onScheduleInterview={() => setScheduleCandidate(c)}

              />
            ))}
          </div>

          {total > PAGE_SIZE && (
            <div className="talentpool-pagination">
              <button
                disabled={page <= 1 || searching}
                onClick={() => runSearch(page - 1)}
              >
                Previous
              </button>
              <span>
                Page {page} of {totalPages}
              </span>
              <button
                disabled={page >= totalPages || searching}
                onClick={() => runSearch(page + 1)}
              >
                Next
              </button>
            </div>
          )}
        </div>
      ) : (
        // ----- existing default candidate list (unchanged) -----
        <div className="candidates-list">
          {loadingList ? (
            <div className="talentpool-empty">Loading candidates...</div>
          ) : (
            candidates.map((c) => (
              <CandidateResultCard
                key={c.id}
                candidate={c}
                onViewProfile={() => setSelected(c)}
                onScheduleInterview={() => setScheduleCandidate(c)}

              />
            ))
          )}
        </div>
      )}

      {selected && (
        <CandidateProfileModal
          candidate={selected}
          onClose={() => setSelected(null)}
          showScheduleButton={false}

        />
      )}

      {scheduleCandidate && (

    <ScheduleInterviewModal

        candidate={scheduleCandidate}

        onClose={() => setScheduleCandidate(null)}

    />

)}
    </div>
  );
}
