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
    <div className="modal-overlay">
      <div className="modal">
        <h2>Schedule Interview</h2>

        <p>
          Candidate : <b>{candidate.name}</b>
        </p>

        <label>Date</label>

        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />

        <br />
        <br />

        <label>Time</label>

        <input
          type="time"
          value={time}
          onChange={(e) => setTime(e.target.value)}
        />

        <br />
        <br />

        <button onClick={handleSubmit}>
          Schedule
        </button>

        <button onClick={onClose}>
          Cancel
        </button>
      </div>
    </div>
  );
}