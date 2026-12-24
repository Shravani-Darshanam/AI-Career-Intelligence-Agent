
import { useState } from "react";

function CareerAnalysis({
  activePage,
  token,
  resumeDocumentId,
  API_BASE_URL,
  onNavigate
}) {
  const [jobDescription, setJobDescription] = useState("");
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const isSkillGap = activePage === "Skill Gap Analysis";

  const handleAnalyze = async (event) => {
    event.preventDefault();

    setError("");
    setAnalysis("");

    if (!jobDescription.trim()) {
      setError("Please enter a job description.");
      return;
    }

    if (isSkillGap && !resumeDocumentId) {
      setError("Please upload and index your resume first.");
      return;
    }

    setLoading(true);

    try {
      const endpoint = isSkillGap
        ? "/analyze-skill-gap"
        : "/analyze-job";

      const payload = isSkillGap
        ? {
            document_id: resumeDocumentId,
            job_description: jobDescription.trim()
          }
        : {
            job_description: jobDescription.trim()
          };

      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to complete the analysis."
        );
      }

      const result = isSkillGap
        ? data.skill_gap_analysis
        : data.analysis;

      setAnalysis(
        typeof result === "string"
          ? result
          : JSON.stringify(result, null, 2)
      );
    } catch (err) {
      setError(
        err.message || "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setJobDescription("");
    setAnalysis("");
    setError("");
  };

  return (
    <div className="career-analysis-page">
      <div className="career-analysis-intro">
        <div className="analysis-icon">
          {isSkillGap ? "SG" : "JB"}
        </div>

        <h2>
          {isSkillGap
            ? "Understand your skill gaps"
            : "Understand the job opportunity"}
        </h2>

        <p>
          {isSkillGap
            ? "Compare your indexed resume with a job description and discover the skills you should develop."
            : "Paste a job description to identify its technical requirements, responsibilities and important keywords."}
        </p>
      </div>

      {isSkillGap && !resumeDocumentId ? (
        <div className="analysis-notice">
          <h3>Resume upload required</h3>

          <p>
            Upload and index your PDF resume in Resume Analyzer
            before starting a skill gap analysis.
          </p>

          <button
            type="button"
            className="primary-button"
            onClick={() => onNavigate("Resume Analyzer")}
          >
            Go to Resume Analyzer →
          </button>
        </div>
      ) : (
        <form
          className="career-analysis-form"
          onSubmit={handleAnalyze}
        >
          {isSkillGap && (
            <div className="resume-connected">
              <span className="status-dot"></span>
              Indexed resume connected
            </div>
          )}

          <label htmlFor="job-description">
            Job Description
          </label>

          <textarea
            id="job-description"
            value={jobDescription}
            onChange={(event) =>
              setJobDescription(event.target.value)
            }
            placeholder="Paste the complete job description here..."
            rows={12}
            maxLength={15000}
            required
            disabled={loading}
          />

          <div className="analysis-form-footer">
            <span>
              {jobDescription.length}/15000 characters
            </span>

            <button
              type="button"
              className="back-button"
              onClick={handleReset}
              disabled={loading}
            >
              Clear
            </button>
          </div>

          {error && (
            <p className="auth-message auth-error" role="alert">
              {error}
            </p>
          )}

          <button
            type="submit"
            className="primary-button analysis-submit"
            disabled={loading || !jobDescription.trim()}
          >
            {loading
              ? "Analyzing... Please wait"
              : isSkillGap
                ? "Analyze My Skill Gap →"
                : "Analyze Job Description →"}
          </button>
        </form>
      )}

      {analysis && (
        <div className="assistant-card career-analysis-result">
          <div className="assistant-header">
            <div className="assistant-title">
              <div className="assistant-avatar">
                <span>AI</span>
              </div>

              <div>
                <h3>
                  {isSkillGap
                    ? "Your Skill Gap Analysis"
                    : "Job Description Analysis"}
                </h3>

                <p>Generated by CareerIQ AI</p>
              </div>
            </div>
          </div>

          <div className="career-analysis-content">
            {analysis}
          </div>
        </div>
      )}
    </div>
  );
}

export default CareerAnalysis;
