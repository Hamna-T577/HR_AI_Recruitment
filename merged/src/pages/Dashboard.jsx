// import React, { useEffect, useState } from 'react';
// import {
//   getDashboard,
//   getJobs,
//   getCompanies,
//   getCandidates,
//   getInterviews,
//   rescheduleInterview,
// } from "../api";
// import StatCard from '../components/StatCard';
// import FilterBar from '../components/FilterBar';
// import LoadingSkeleton from '../components/LoadingSkeleton';
// import { useNavigate } from 'react-router-dom';
// import CandidateProfileModal from "../components/talentpool/CandidateProfileModal";
// const Dashboard = () => {
//   const [data, setData] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [search, setSearch] = useState('');
//   const [company, setCompany] = useState('');
//   const [companies, setCompanies] = useState([]);
//   const [jobs, setJobs] = useState([]);

//     // Candidate Shortlisting
//   const [allCandidates, setAllCandidates] = useState([]);
//   const [selectedInterview, setSelectedInterview] = useState(null);
//   const [newDateTime, setNewDateTime] = useState("");
//   const [showRescheduleModal, setShowRescheduleModal] = useState(false);
//   const [candidateSearch, setCandidateSearch] = useState("");
//   const [shortlistedCandidates, setShortlistedCandidates] = useState([]);
//   const [selectedCandidate, setSelectedCandidate] = useState(null);
//   const [interviews, setInterviews] = useState([]);
//   const [showInterviews, setShowInterviews] = useState(false);
//   const ATS_THRESHOLD = 50;
//   const navigate = useNavigate();
//   const fetchShortlistedCandidates = async () => {
//   try {
//     const res = await getCandidates();

//     // Get all candidates
//     const candidates = res.data.candidates || [];

//     // Filter using ATS score and search text
//     const filtered = candidates.filter((candidate) => {
//       const ats = Number(candidate.ats_score || 0);

//       const jobTitle = (
//           candidate.applied_job_title || ""
//       ).toLowerCase();

//       return (
//         ats >= ATS_THRESHOLD &&
//         jobTitle.includes(candidateSearch.toLowerCase())
//       );
//     });

//     setShortlistedCandidates(filtered);

//   } catch (err) {
//     console.error("Failed to fetch candidates", err);
//   }
// };

  

//   useEffect(() => {
//     const fetchDashboard = async () => {
//       try {
//         const res = await getDashboard();
//         setData(res.data);
//         const compRes = await getCompanies();
//         setCompanies(compRes.data.companies || []);
//         const candidateRes = await getCandidates();
//         setAllCandidates(candidateRes.data.candidates || []);
//       } catch (err) {
//         console.error(err);
//       } finally {
//         setLoading(false);
//       }
//     };
//     fetchDashboard();
//   }, []);
//   useEffect(() => {
//     fetchInterviews();
// }, []);
//   useEffect(() => {
    
//     const fetchFilteredJobs = async () => {
//       try {
//         const res = await getJobs({ search: search || undefined, company: company || undefined, page: 1, page_size: 5 });
//         setJobs(res.data.jobs || []);
//       } catch (err) {
//         console.error(err);
//       }
//     };
//     if (!loading) fetchFilteredJobs();
//   }, [search, company, loading]);
//   useEffect(() => {
//   if (candidateSearch.trim() !== "") {
//     fetchShortlistedCandidates();
    
//   } else {
//     setShortlistedCandidates([]);
//   }
// }, [candidateSearch]);
// const fetchInterviews = async () => {
//   try {
//     const res = await getInterviews();
//     setInterviews(res.data.interviews || []);
//   } catch (err) {
//     console.error("Failed to fetch interviews", err);
//   }
// };
// const handleReschedule = (interview) => {
//   console.log(interview);

//   setSelectedInterview(interview);
//   setShowRescheduleModal(true);
// };
// const saveReschedule = async () => {

//   try {

//     await rescheduleInterview(
//       selectedInterview.id,
//       {
//         interview_datetime: newDateTime,
//       }
//     );

//     alert("Interview rescheduled.");

//     setShowRescheduleModal(false);

//     fetchInterviews();

//   } catch (err) {

//     console.error(err);

//     alert("Failed.");

//   }

// };

//   if (loading) return <div><LoadingSkeleton height="200px" /> <LoadingSkeleton height="200px" /></div>;

//   const totals = data?.totals || data || {};
//   const filteredCandidates =
//   candidateSearch.trim() === ""
//     ? []
//     : shortlistedCandidates.filter((candidate) =>
//         (candidate.applied_job_title || "")
//           .toLowerCase()
//           .includes(candidateSearch.toLowerCase())
//       );
// const thStyle = {
//   border: "1px solid #ddd",
//   padding: "12px",
//   textAlign: "left",
//   fontWeight: "bold",
// };

// const tdStyle = {
//   border: "1px solid #ddd",
//   padding: "12px",
// };
  

//   return (
//     <div>
//       <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '24px' }}>
//         <StatCard label="Total Jobs" value={totals.total_jobs || 0} emoji="💼" />
//         <StatCard label="Published" value={totals.published_jobs || 0} emoji="🟢" />
//         <StatCard label="Draft" value={totals.draft_jobs || 0} emoji="📝" />
//         <StatCard label="Closed" value={totals.closed_jobs || 0} emoji="🔒" />
//         <StatCard label="Total Candidates" value={totals.total_candidates || 0} emoji="👥" />
//       </div>

      

//       <FilterBar
//         search={search}
//         onSearchChange={setSearch}
//         companies={companies}
//         selectedCompany={company}
//         onCompanyChange={setCompany}
//       />

//       <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
//         <div className="card">
//           <h3>Recent Jobs</h3>
//           {jobs.length === 0 ? <p>No jobs found.</p> : (
//             jobs.map((job) => (
//               <div key={job.id} style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
//                 <strong>{job.title}</strong> - {job.company_name} ({job.status})
//               </div>
//             ))
//           )}
//         </div>
//         <div className="card">
//           <h3>Recent Candidates</h3>
//           {data.recent_candidates?.length === 0 ? <p>No candidates yet.</p> : (
//             data.recent_candidates?.map((c) => (
//               <div key={c.id} style={{ padding: '12px 0', borderBottom: '1px solid #e5e7eb' }}>
//                 <strong>{c.name}</strong> - {c.email}
//               </div>
//             ))
//           )}
//         </div>
//       </div>


//       <div className="card" style={{ marginTop: "30px" }}>

//   <h2>Candidate Shortlisting</h2>

//   <input
//     type="text"
//     placeholder="Search Job Title..."
//     value={candidateSearch}
//     onChange={(e) => setCandidateSearch(e.target.value)}
//     style={{
//       width: "100%",
//       padding: "10px",
//       marginTop: "15px",
//       marginBottom: "20px",
//       borderRadius: "8px",
//       border: "1px solid #ccc",
//     }}
//   />

//   {candidateSearch.trim() === "" ? (

//     <p>Type a Job Title to search shortlisted candidates.</p>

// ) : filteredCandidates.length === 0 ? (

//     <p>No shortlisted candidates found.</p>

// ): (

//     filteredCandidates.map((candidate) => (

//       <div
//         key={candidate.id}
//         style={{
//           border: "1px solid #ddd",
//           borderRadius: "8px",
//           padding: "15px",
//           marginBottom: "15px",
//         }}
//       >

//         <h3>{candidate.name}</h3>

//         <p>
//           <strong>Applied Job:</strong>{" "}
//           {candidate.applied_job_title}
//         </p>

//         <p>
//           <strong>ATS Score:</strong>{" "}
//           {candidate.ats_score}
//         </p>

//         <button
//             onClick={() => setSelectedCandidate(candidate)}
//           >
//             View Details
//           </button>

//       </div>


//     ))

//   )}
  


// </div>
//       {selectedCandidate && (
//   <CandidateProfileModal
//     candidate={selectedCandidate}
//     onClose={() => setSelectedCandidate(null)}
//   />
// )}

// <div className="card" style={{ marginTop: "30px" }}>

//   <div
//     style={{
//       display: "flex",
//       justifyContent: "space-between",
//       alignItems: "center",
//       marginBottom: "20px"
//     }}
//   >
//     <h2>Scheduled Interviews</h2>

//     <button
//       onClick={() => setShowInterviews(!showInterviews)}
//     >
//       {showInterviews ? "Hide Interviews" : "View Interviews"}
//     </button>
//   </div>

//   {showInterviews && (

//     interviews.length === 0 ?

//       <p>No interviews scheduled.</p>

//     :

//       <div style={{ overflowX: "auto" }}>

//         <table
//           style={{
//             width: "100%",
//             borderCollapse: "collapse",
//           }}
//         >

//           <thead>

//             <tr style={{ background: "#f3f4f6" }}>

//               <th style={thStyle}>Candidate</th>

//               <th style={thStyle}>Job</th>

//               <th style={thStyle}>Date</th>

//               <th style={thStyle}>Time</th>

//               <th style={thStyle}>Status</th>

//               <th style={thStyle}>Meeting</th>

//               <th style={thStyle}>Actions</th>

//             </tr>

//           </thead>

//           <tbody>

//             {interviews.map((item) => (

//               <tr key={item.id}>

//                 <td style={tdStyle}>
//                   {item.candidates?.name}
//                 </td>

//                 <td style={tdStyle}>
//                   {item.jobs?.title}
//                 </td>

//                 <td style={tdStyle}>
//                   {item.interview_date}
//                 </td>

//                 <td style={tdStyle}>
//                   {item.interview_time}
//                 </td>

//                 <td style={tdStyle}>

//                   <span
//                     style={{
//                       padding: "5px 12px",
//                       borderRadius: "20px",
//                       color: "white",
//                       background:
//                         item.status === "Scheduled"
//                           ? "#2563eb"
//                           : item.status === "Completed"
//                           ? "#16a34a"
//                           : "#dc2626"
//                     }}
//                   >
//                     {item.status}
//                   </span>

//                 </td>

//                 <td style={tdStyle}>

//                   <a
//                     href={item.meet_link}
//                     target="_blank"
//                     rel="noreferrer"
//                   >
//                     Join Meet
//                   </a>

//                 </td>

//                 <td style={tdStyle}>

//                   <button
//                     style={{ marginRight: "8px" }}
//                     onClick={() => {
//                       console.log("Reschedule button clicked");
//                       handleReschedule(item);
//                     }}
                  

//                   >
//                     Reschedule
//                   </button>

//                   <button
//                     style={{
//                       background: "#ef4444",
//                       color: "white"
//                     }}
//                   >
//                     Cancel
//                   </button>

//                 </td>

//               </tr>

//             ))}

//           </tbody>

//         </table>

//       </div>

//   )}

// </div>


// {showRescheduleModal && (

// <div
//   style={{
//     position: "fixed",
//     top: "20%",
//     left: "35%",
//     background: "white",
//     padding: "20px",
//     border: "2px solid black",
//     zIndex: 9999,
//   }}
// >

//   <h3>Reschedule Interview</h3>

//   <input
//     type="datetime-local"
//     value={newDateTime}
//     onChange={(e) => setNewDateTime(e.target.value)}
//   />

//   <button onClick={saveReschedule}>
//     Save
//   </button>

//   <button
//     onClick={() => setShowRescheduleModal(false)}
//   >
//     Cancel
//   </button>

// </div>

// )}
//     </div>
//   );
// };

// export default Dashboard;

































import React, { useEffect, useState } from 'react';
import {
  getDashboard,
  getJobs,
  getCompanies,
  getCandidates,
  getInterviews,
  rescheduleInterview,
  cancelInterview,
} from "../api";
import StatCard from '../components/StatCard';
import FilterBar from '../components/FilterBar';
import LoadingSkeleton from '../components/LoadingSkeleton';
import { useNavigate } from 'react-router-dom';
import CandidateProfileModal from "../components/talentpool/CandidateProfileModal";
const Dashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [company, setCompany] = useState('');
  const [companies, setCompanies] = useState([]);
  const [jobs, setJobs] = useState([]);

    // Candidate Shortlisting
  const [allCandidates, setAllCandidates] = useState([]);
  const [selectedInterview, setSelectedInterview] = useState(null);
  const [newDateTime, setNewDateTime] = useState("");
  const [showRescheduleModal, setShowRescheduleModal] = useState(false);
  const [candidateSearch, setCandidateSearch] = useState("");
  const [shortlistedCandidates, setShortlistedCandidates] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [interviews, setInterviews] = useState([]);
  const [showInterviews, setShowInterviews] = useState(false);
  const ATS_THRESHOLD = 50;
  const navigate = useNavigate();
  const fetchShortlistedCandidates = async () => {
  try {
    const res = await getCandidates();

    // Get all candidates
    const candidates = res.data.candidates || [];

    // Filter using ATS score and search text
    const filtered = candidates.filter((candidate) => {
      const ats = Number(candidate.ats_score || 0);

      const jobTitle = (
          candidate.applied_job_title || ""
      ).toLowerCase();

      return (
        ats >= ATS_THRESHOLD &&
        jobTitle.includes(candidateSearch.toLowerCase())
      );
    });

    setShortlistedCandidates(filtered);

  } catch (err) {
    console.error("Failed to fetch candidates", err);
  }
};

  

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const res = await getDashboard();
        setData(res.data);
        const compRes = await getCompanies();
        setCompanies(compRes.data.companies || []);
        const candidateRes = await getCandidates();
        setAllCandidates(candidateRes.data.candidates || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);
  useEffect(() => {
    fetchInterviews();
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
  useEffect(() => {
  if (candidateSearch.trim() !== "") {
    fetchShortlistedCandidates();
    
  } else {
    setShortlistedCandidates([]);
  }
}, [candidateSearch]);
const fetchInterviews = async () => {
  try {
    const res = await getInterviews();
    setInterviews(res.data.interviews || []);
  } catch (err) {
    console.error("Failed to fetch interviews", err);
  }
};
const handleReschedule = (interview) => {
  console.log(interview);

  setSelectedInterview(interview);
  setShowRescheduleModal(true);
};
const saveReschedule = async () => {

  try {

    await rescheduleInterview(
      selectedInterview.id,
      {
        interview_datetime: newDateTime,
      }
    );

    alert("Interview rescheduled.");

    setShowRescheduleModal(false);

    fetchInterviews();

  } catch (err) {

    console.error(err);

    alert("Failed.");

  }

};


const handleCancelInterview = async (interviewId) => {

  const ok = window.confirm(
    "Are you sure you want to cancel this interview?"
  );

  if (!ok) return;

  try {

    await cancelInterview(interviewId);

    alert("Interview Cancelled Successfully");

    fetchInterviews();

  }

  catch (err) {

    console.error(err);

    alert("Failed to cancel interview");

  }

};

  if (loading) return <div><LoadingSkeleton height="200px" /> <LoadingSkeleton height="200px" /></div>;

  const totals = data?.totals || data || {};
  const filteredCandidates =
  candidateSearch.trim() === ""
    ? []
    : shortlistedCandidates.filter((candidate) =>
        (candidate.applied_job_title || "")
          .toLowerCase()
          .includes(candidateSearch.toLowerCase())
      );
const thStyle = {
  border: "1px solid #ddd",
  padding: "12px",
  textAlign: "left",
  fontWeight: "bold",
};

const tdStyle = {
  border: "1px solid #ddd",
  padding: "12px",
};
  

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


      <div className="card" style={{ marginTop: "30px" }}>

  <h2>Candidate Shortlisting</h2>

  <input
    type="text"
    placeholder="Search Job Title..."
    value={candidateSearch}
    onChange={(e) => setCandidateSearch(e.target.value)}
    style={{
      width: "100%",
      padding: "10px",
      marginTop: "15px",
      marginBottom: "20px",
      borderRadius: "8px",
      border: "1px solid #ccc",
    }}
  />

  {candidateSearch.trim() === "" ? (

    <p>Type a Job Title to search shortlisted candidates.</p>

) : filteredCandidates.length === 0 ? (

    <p>No shortlisted candidates found.</p>

): (

    filteredCandidates.map((candidate) => (

      <div
        key={candidate.id}
        style={{
          border: "1px solid #ddd",
          borderRadius: "8px",
          padding: "15px",
          marginBottom: "15px",
        }}
      >

        <h3>{candidate.name}</h3>

        <p>
          <strong>Applied Job:</strong>{" "}
          {candidate.applied_job_title}
        </p>

        <p>
          <strong>ATS Score:</strong>{" "}
          {candidate.ats_score}
        </p>

        <button
            onClick={() => setSelectedCandidate(candidate)}
          >
            View Details
          </button>

      </div>


    ))

  )}
  


</div>
      {selectedCandidate && (
  <CandidateProfileModal
    candidate={selectedCandidate}
    onClose={() => setSelectedCandidate(null)}
    showScheduleButton={true}

  />
)}

<div className="card" style={{ marginTop: "30px" }}>

  <div
    style={{
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      marginBottom: "20px"
    }}
  >
    <h2>Scheduled Interviews</h2>

    <button
      onClick={() => setShowInterviews(!showInterviews)}
    >
      {showInterviews ? "Hide Interviews" : "View Interviews"}
    </button>
  </div>

  {showInterviews && (

    interviews.length === 0 ?

      <p>No interviews scheduled.</p>

    :

      <div style={{ overflowX: "auto" }}>

        <table
          style={{
              width:"100%",
              borderCollapse:"separate",
              borderSpacing:"0",
              overflow:"hidden",
              borderRadius:"10px",
          }}
          >

          <thead>

            <tr style={{ background:"#f3f4f6" }}>

              <th style={thStyle}>Candidate</th>

              <th style={thStyle}>Job</th>

              <th style={thStyle}>Date</th>

              <th style={thStyle}>Time</th>

              <th style={thStyle}>Status</th>

              <th style={thStyle}>Meeting</th>

              <th style={thStyle}>Actions</th>

            </tr>

          </thead>

          <tbody>

            {interviews.map((item) => (

              <tr
                  key={item.id}
                  style={{
                  background:"#fff",
                  transition:"0.2s"
                  }}
                  >

                <td style={tdStyle}>
                  {item.candidates?.name}
                </td>

                <td style={tdStyle}>
                  {item.jobs?.title}
                </td>

                <td style={tdStyle}>
                  {item.interview_date}
                </td>

                <td style={tdStyle}>
                  {item.interview_time}
                </td>

                <td style={tdStyle}>

                  <span
                    style={{
                      padding: "5px 12px",
                      borderRadius: "20px",
                      color: "white",
                      background:
                        item.status === "Scheduled"
                          ? "#2563eb"
                          : item.status === "Completed"
                          ? "#16a34a"
                          : "#dc2626"
                    }}
                  >
                    {item.status}
                  </span>

                </td>

                <td style={tdStyle}>

                  <a
                        href={item.meet_link}
                        target="_blank"
                        rel="noreferrer"
                        style={{
                        color:"#2563eb",
                        fontWeight:"bold",
                        textDecoration:"none"
                        }}
                        >
                        🔗 Join Meet
                        </a>

                </td>

                <td style={tdStyle}>

                  <button
                        onClick={() => handleReschedule(item)}
                        style={{
                            background:"#2563eb",
                            color:"#fff",
                            border:"none",
                            borderRadius:"6px",
                            padding:"8px 14px",
                            cursor:"pointer",
                            marginRight:"8px"
                        }}
                        >
                        Reschedule
                        </button>

                  <button
                      onClick={() => handleCancelInterview(item.id)}
                      style={{
                          background:"#dc2626",
                          color:"#fff",
                          border:"none",
                          borderRadius:"6px",
                          padding:"8px 14px",
                          cursor:"pointer"
                      }}
                      >
                      Cancel
                      </button>

                </td>

              </tr>

            ))}

          </tbody>

        </table>

      </div>

  )}

</div>

{showRescheduleModal && (
  <div
    style={{
      position: "fixed",
      inset: 0,
      background: "rgba(0,0,0,0.45)",
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      zIndex: 9999,
    }}
  >
    <div
      style={{
        width: "420px",
        background: "#fff",
        borderRadius: "14px",
        padding: "30px",
        boxShadow: "0 10px 35px rgba(0,0,0,.25)",
      }}
    >
      <h2
        style={{
          marginBottom: "10px",
          color: "#111827",
        }}
      >
        📅 Reschedule Interview
      </h2>

      <p
        style={{
          color: "#6b7280",
          marginBottom: "20px",
        }}
      >
        Select the new interview date and time.
      </p>

      <input
        type="datetime-local"
        value={newDateTime}
        onChange={(e) => setNewDateTime(e.target.value)}
        style={{
          width: "100%",
          padding: "12px",
          borderRadius: "8px",
          border: "1px solid #d1d5db",
          fontSize: "15px",
          marginBottom: "25px",
        }}
      />

      <div
        style={{
          display: "flex",
          justifyContent: "flex-end",
          gap: "12px",
        }}
      >
        <button
          onClick={() => setShowRescheduleModal(false)}
          style={{
            padding: "10px 18px",
            borderRadius: "8px",
            border: "1px solid #d1d5db",
            background: "#fff",
            cursor: "pointer",
          }}
        >
          Close
        </button>

        <button
          onClick={saveReschedule}
          style={{
            padding: "10px 18px",
            borderRadius: "8px",
            border: "none",
            background: "#2563eb",
            color: "white",
            cursor: "pointer",
            fontWeight: "bold",
          }}
        >
          Save Changes
        </button>
      </div>
    </div>
  </div>
)}
    </div>
  );
};

export default Dashboard;