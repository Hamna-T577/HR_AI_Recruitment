// import { useState } from "react";
// import { scheduleInterview } from "../../api";

// export default function ScheduleInterviewModal({
//   candidate,
//   onClose,
// }) {
//   const [date, setDate] = useState("");
//   const [time, setTime] = useState("");

//   const handleSubmit = async () => {
//     if (!date || !time) {
//       alert("Please select both date and time.");
//       return;
//     }

//     const interviewDateTime = `${date}T${time}:00`;

//     const body = {
//       candidate_id: candidate.id,
//       job_id: candidate.job_id,
//       candidate_name: candidate.name,
//       interview_datetime: interviewDateTime,
//     };

//     try {
//       const response = await scheduleInterview(body);

//       alert("Interview Scheduled Successfully!");

//       console.log(response.data);

//       onClose();
//     } catch (err) {
//       console.error(err);

//       alert("Scheduling Failed");
//     }
//   };

//   return (
//     <div className="modal-overlay">
//       <div className="modal">
//         <h2>Schedule Interview</h2>

//         <p>
//           Candidate : <b>{candidate.name}</b>
//         </p>

//         <label>Date</label>

//         <input
//           type="date"
//           value={date}
//           onChange={(e) => setDate(e.target.value)}
//         />

//         <br />
//         <br />

//         <label>Time</label>

//         <input
//           type="time"
//           value={time}
//           onChange={(e) => setTime(e.target.value)}
//         />

//         <br />
//         <br />

//         <button onClick={handleSubmit}>
//           Schedule
//         </button>

//         <button onClick={onClose}>
//           Cancel
//         </button>
//       </div>
//     </div>
//   );
// }













import { useState } from "react";
import { scheduleInterview } from "../../api";

export default function ScheduleInterviewModal({
  candidate,
  onClose,
}) {
  const [date, setDate] = useState("");
  const [time, setTime] = useState("");

  const handleSubmit = async () => {
    if (!date || !time) {
      alert("Please select both date and time.");
      return;
    }

    const interviewDateTime = `${date}T${time}:00`;

    const body = {
      candidate_id: candidate.id,
      job_id: candidate.job_id,
      candidate_name: candidate.name,
      interview_datetime: interviewDateTime,
    };

    try {
      const response = await scheduleInterview(body);

      alert("Interview Scheduled Successfully!");

      console.log(response.data);

      onClose();
    } catch (err) {
      console.error(err);

      alert("Scheduling Failed");
    }
  };


  return (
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
        width: "460px",
        background: "#fff",
        borderRadius: "16px",
        padding: "30px",
        boxShadow: "0 12px 40px rgba(0,0,0,.25)",
      }}
    >
      <h2
        style={{
          marginBottom: "8px",
          color: "#111827",
        }}
      >
        📅 Schedule Interview
      </h2>

      <p
        style={{
          color: "#6b7280",
          marginBottom: "25px",
        }}
      >
        Schedule an interview for the selected candidate.
      </p>

      <div
        style={{
          background: "#f8fafc",
          padding: "15px",
          borderRadius: "10px",
          marginBottom: "20px",
          border: "1px solid #e5e7eb",
        }}
      >
        <strong>Candidate</strong>

        <div
          style={{
            fontSize: "18px",
            marginTop: "5px",
            color: "#2563eb",
            fontWeight: "600",
          }}
        >
          {candidate.name}
        </div>
      </div>

      <label
        style={{
          display: "block",
          marginBottom: "8px",
          fontWeight: "600",
        }}
      >
        Interview Date
      </label>

      <input
        type="date"
        value={date}
        onChange={(e) => setDate(e.target.value)}
        style={{
          width: "100%",
          padding: "12px",
          borderRadius: "8px",
          border: "1px solid #d1d5db",
          marginBottom: "20px",
          fontSize: "15px",
        }}
      />

      <label
        style={{
          display: "block",
          marginBottom: "8px",
          fontWeight: "600",
        }}
      >
        Interview Time
      </label>

      <input
        type="time"
        value={time}
        onChange={(e) => setTime(e.target.value)}
        style={{
          width: "100%",
          padding: "12px",
          borderRadius: "8px",
          border: "1px solid #d1d5db",
          marginBottom: "30px",
          fontSize: "15px",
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
          onClick={onClose}
          style={{
            padding: "10px 18px",
            background: "#fff",
            border: "1px solid #d1d5db",
            borderRadius: "8px",
            cursor: "pointer",
          }}
        >
          Cancel
        </button>

        <button
          onClick={handleSubmit}
          style={{
            padding: "10px 18px",
            background: "#2563eb",
            color: "#fff",
            border: "none",
            borderRadius: "8px",
            cursor: "pointer",
            fontWeight: "600",
          }}
        >
          Schedule Interview
        </button>
      </div>
    </div>
  </div>
);
}