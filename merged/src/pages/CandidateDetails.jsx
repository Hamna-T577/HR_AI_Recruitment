import { useParams } from "react-router-dom";

const CandidateDetails = () => {
  const { id } = useParams();

  return (
    <div className="card">
      <h2>Candidate Details</h2>
      <p>Candidate ID: {id}</p>
    </div>
  );
};

export default CandidateDetails;