import { useEffect, useMemo, useState } from "react"

import IncidentCard from "../components/IncidentCard"
import IncidentFormModal from "../components/IncidentFormModal"
import SectionHeader from "../components/SectionHeader"
import SummaryCard from "../components/SummaryCard"
import {
  analyzeIncident,
  createIncident,
  deleteIncident,
  getIncidents,
  updateIncident,
} from "../services/api"
import {
  formatIncidentDate,
  formatIncidentType,
  formatStatus,
} from "../utils/incident"

async function fetchIncidents() {
  try {
    const data = await getIncidents()

    if (!Array.isArray(data)) {
      throw new Error("Invalid incident response")
    }

    return {
      data,
      error: "",
    }
  } catch {
    return {
      data: [],
      error: "Unable to load incidents. Please try again.",
    }
  }
}

export default function Dashboard() {
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [selectedIncident, setSelectedIncident] = useState(null)

  const [modalMode, setModalMode] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [mutationError, setMutationError] = useState("")

  // AI analysis state
  const [analysis, setAnalysis] = useState(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [analysisError, setAnalysisError] = useState("")

  async function loadIncidents() {
    setLoading(true)
    setError("")

    const result = await fetchIncidents()

    setIncidents(result.data)
    setError(result.error)
    setLoading(false)

    if (result.error) {
      setSelectedIncident(null)
      return
    }

    setSelectedIncident((currentSelection) => {
      if (!currentSelection) {
        return null
      }

      return (
        result.data.find(
          (incident) => incident.id === currentSelection.id,
        ) || null
      )
    })
  }

  useEffect(() => {
    let cancelled = false

    async function initializeIncidents() {
      const result = await fetchIncidents()

      if (cancelled) {
        return
      }

      setIncidents(result.data)
      setError(result.error)
      setLoading(false)

      if (result.error) {
        setSelectedIncident(null)
        return
      }

      setSelectedIncident((currentSelection) => {
        if (!currentSelection) {
          return null
        }

        return (
          result.data.find(
            (incident) => incident.id === currentSelection.id,
          ) || null
        )
      })
    }

    initializeIncidents()

    return () => {
      cancelled = true
    }
  }, [])

  const summary = useMemo(() => {
    return {
      total: incidents.length,
      active: incidents.filter(
        (incident) => incident.status === "ACTIVE",
      ).length,
      highSeverity: incidents.filter(
        (incident) =>
          incident.severity === "HIGH" ||
          incident.severity === "CRITICAL",
      ).length,
      resolved: incidents.filter(
        (incident) => incident.status === "RESOLVED",
      ).length,
    }
  }, [incidents])

  function openCreateModal() {
    setMutationError("")
    setModalMode("create")
  }

  function openEditModal() {
    if (!selectedIncident) {
      return
    }

    setMutationError("")
    setModalMode("edit")
  }

  function closeModal() {
    if (submitting) {
      return
    }

    setMutationError("")
    setModalMode(null)
  }

  async function handleCreateIncident(payload) {
    setSubmitting(true)
    setMutationError("")

    try {
      const createdIncident = await createIncident(payload)

      const result = await fetchIncidents()

      if (result.error) {
        setIncidents((currentIncidents) => [
          createdIncident,
          ...currentIncidents,
        ])
      } else {
        setIncidents(result.data)
      }

      setSelectedIncident(createdIncident)
      setModalMode(null)
    } catch {
      setMutationError(
        "Unable to create the incident. Please try again.",
      )
    } finally {
      setSubmitting(false)
    }
  }

  async function handleUpdateIncident(payload) {
    if (!selectedIncident) {
      return
    }

    setSubmitting(true)
    setMutationError("")

    try {
      const updatedIncident = await updateIncident(
        selectedIncident.id,
        payload,
      )

      const result = await fetchIncidents()

      if (result.error) {
        setIncidents((currentIncidents) =>
          currentIncidents.map((incident) =>
            incident.id === updatedIncident.id
              ? updatedIncident
              : incident,
          ),
        )
      } else {
        setIncidents(result.data)
      }

      setSelectedIncident(updatedIncident)
      setModalMode(null)
    } catch {
      setMutationError(
        "Unable to update the incident. Please try again.",
      )
    } finally {
      setSubmitting(false)
    }
  }

  async function handleDeleteIncident() {
    if (!selectedIncident) {
      return
    }

    const confirmed = window.confirm(
  'Delete "' +
    (selectedIncident.title || "this incident") +
    '"? This action cannot be undone.',
)

    if (!confirmed) {
      return
    }

    setSubmitting(true)
    setMutationError("")

    try {
      await deleteIncident(selectedIncident.id)

      setIncidents((currentIncidents) =>
        currentIncidents.filter(
          (incident) => incident.id !== selectedIncident.id,
        ),
      )

      setSelectedIncident(null)
      setAnalysis(null)
      setAnalysisError("")
    } catch {
      setMutationError(
        "Unable to delete the incident. Please try again.",
      )
    } finally {
      setSubmitting(false)
    }
  }

  async function handleAnalyzeIncident() {
    if (!selectedIncident) {
      return
    }

    setAnalyzing(true)
    setAnalysisError("")
    setAnalysis(null)

    try {
      const result = await analyzeIncident(selectedIncident.id)
      setAnalysis(result.analysis)
    } catch {
      setAnalysisError(
        "Unable to analyze the incident. Please try again.",
      )
    } finally {
      setAnalyzing(false)
    }
  }

  return (
    <main className="dashboard">
      <section className="dashboard-intro">
        <div>
          <p className="page-eyebrow">CONTROL CENTER</p>
          <h2>Disaster Operations Dashboard</h2>
          <p>
            Monitor reported incidents and coordinate response activity
            from a centralized workspace.
          </p>
        </div>

        <button
          type="button"
          className="primary-button"
          onClick={openCreateModal}
        >
          + Create Incident
        </button>
      </section>

      <section
        className="summary-section"
        aria-labelledby="summary-heading"
      >
        <SectionHeader
          title="Incident Summary"
          description="Current statistics calculated from reported incidents."
        />

        <div className="summary-grid summary-grid-four">
          <SummaryCard
            label="Total Incidents"
            value={summary.total}
            description="All reported incidents"
          />

          <SummaryCard
            label="Active Incidents"
            value={summary.active}
            description="Currently active"
          />

          <SummaryCard
            label="High / Critical"
            value={summary.highSeverity}
            description="High or critical severity"
          />

          <SummaryCard
            label="Resolved"
            value={summary.resolved}
            description="Successfully resolved"
          />
        </div>
      </section>

      <section
        className="dashboard-section"
        aria-labelledby="incidents-heading"
      >
        <SectionHeader
          title="Incidents"
          description={
  loading
    ? "Retrieving incidents from the operations API."
    : incidents.length +
      " incident" +
      (incidents.length === 1 ? "" : "s") +
      " available."
}
          action={
            <button
              type="button"
              className="secondary-button"
              onClick={loadIncidents}
              disabled={loading}
            >
             {loading ? "Loading..." : "Refresh"}
            </button>
          }
        />

        {loading && (
          <div
            className="incident-state"
            role="status"
            aria-live="polite"
          >
            <div className="loading-spinner" aria-hidden="true" />
            <h3>Loading incidents…</h3>
            <p>Retrieving the latest incident records.</p>
          </div>
        )}

        {!loading && error && (
          <div className="incident-state error-state" role="alert">
            <div className="state-icon" aria-hidden="true">
              !
            </div>

            <h3>Unable to load incidents</h3>

            <p>{error}</p>

            <button
              type="button"
              className="primary-button"
              onClick={loadIncidents}
            >
              Retry
            </button>
          </div>
        )}

        {!loading && !error && incidents.length === 0 && (
          <div className="incident-state" role="status">
            <div className="state-icon" aria-hidden="true">
              +
            </div>

            <h3>No incidents reported yet.</h3>

            <p>
              Create the first incident to begin tracking disaster
              response activity.
            </p>
          </div>
        )}

        {!loading && !error && incidents.length > 0 && (
          <div className="incident-list">
            {incidents.map((incident) => (
              <IncidentCard
                key={incident.id}
                incident={incident}
                isSelected={selectedIncident?.id === incident.id}
                onSelect={(incident) => {
                  setSelectedIncident(incident)
                  setAnalysis(null)
                  setAnalysisError("")
                }}
              />
            ))}
          </div>
        )}
      </section>

      <section
        className="dashboard-section"
        aria-labelledby="details-heading"
      >
        <SectionHeader
          title="Incident Details"
          description={
            selectedIncident
              ? "Details for the selected incident."
              : "Select an incident from the list to view its details."
          }
        />

        {selectedIncident ? (
          <article className="incident-details">
            <div className="details-heading">
              <div>
                <p className="incident-type">
                  {formatIncidentType(
                    selectedIncident.incident_type,
                  )}
                </p>

                <h3>
                  {selectedIncident.title || "Untitled incident"}
                </h3>
              </div>

              <div className="details-badges">
                <span
                  className={
                "severity-badge severity-" +
                (selectedIncident.severity || "unknown")
            }
                >
                  {selectedIncident.severity || "UNKNOWN"}
                </span>

                <span
                  className={
  "status-badge status-" +
  (selectedIncident.status || "unknown")
}
                >
                  {formatStatus(selectedIncident.status)}
                </span>
              </div>
            </div>

            <div className="details-grid">
              <div className="detail-item detail-wide">
                <span>Description</span>
                <p>
                  {selectedIncident.description ||
                    "No description provided."}
                </p>
              </div>

              <div className="detail-item">
                <span>Location</span>
                <p>
                  {selectedIncident.location_text ||
                    "Location unavailable"}
                </p>
              </div>

              <div className="detail-item">
                <span>Coordinates</span>
              <p>
  {selectedIncident.latitude !== null &&
  selectedIncident.longitude !== null
    ? selectedIncident.latitude + ", " + selectedIncident.longitude
    : "Not provided"}
</p>
              </div>

              <div className="detail-item">
                <span>Reported</span>
                <p>
                  {formatIncidentDate(
                    selectedIncident.created_at,
                  )}
                </p>
              </div>

              <div className="detail-item">
                <span>Last Updated</span>
                <p>
                  {formatIncidentDate(
                    selectedIncident.updated_at,
                  )}
                </p>
              </div>
            </div>

            {mutationError && (
              <div className="details-error" role="alert">
                {mutationError}
              </div>
            )}

            <div className="details-actions">
              <button
                type="button"
                className="primary-button"
                onClick={handleAnalyzeIncident}
                disabled={analyzing || submitting}
              >
                {analyzing
                  ? "Analyzing with AI…"
                  : "Analyze with AI"}
              </button>

              <button
                type="button"
                className="secondary-button"
                onClick={openEditModal}
                disabled={analyzing || submitting}
              >
                Edit Incident
              </button>

              <button
                type="button"
                className="danger-button"
                onClick={handleDeleteIncident}
                disabled={analyzing || submitting}
              >
                {submitting ? "Deleting…" : "Delete Incident"}
              </button>
            </div>

            {analysisError && (
              <div className="details-error" role="alert">
                {analysisError}
              </div>
            )}

            {analysis && (
              <div className="ai-analysis">
                <div className="ai-analysis-header">
                  <div>
                    <p className="incident-type">
                      AI RESPONSE ANALYSIS
                    </p>
                    <h3>Gemini Multi-Agent Analysis</h3>
                  </div>

                  <span
                    className={
  "status-badge status-" +
  (analysis.coordinator?.status || "unknown")
}
                  >
                    {analysis.coordinator?.status || "UNKNOWN"}
                  </span>
                </div>

                <div className="details-grid">
                  <div className="detail-item">
                    <span>Priority</span>
                    <p>
                      {analysis.coordinator?.priority ||
                        "UNKNOWN"}
                    </p>
                  </div>

                  <div className="detail-item">
                    <span>Agents Selected</span>
                    <p>
                      {analysis.coordinator?.required_agents?.join(
                        ", ",
                      ) || "None"}
                    </p>
                  </div>
                </div>

                <div className="ai-agent-results">
                  {analysis.agent_results?.map((agent) => (
                    <div
                      className="ai-agent-result"
                      key={agent.agent + "-" + agent.incident_id}
                    >
                      <div className="ai-agent-result-header">
                        <h4>
                          {agent.agent.toUpperCase()} AGENT
                        </h4>

                        <span
                          className={
  "status-badge status-" +
  (agent.status || "unknown")
}
                        >
                          {agent.status}
                        </span>
                      </div>

                      <p>{agent.recommendation}</p>

                      <div className="ai-agent-meta">
                        <span>
                          Confidence:{" "}
                          {Math.round(
                            (agent.confidence || 0) * 100,
                          )}
                          %
                        </span>

                        <span>
                          Resources:{" "}
                          {agent.required_resources?.join(
                            ", ",
                          ) || "None specified"}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </article>
        ) : (
          <div className="details-placeholder">
            <p>
              Select an incident from the list to view details and
              response actions.
            </p>
          </div>
        )}
      </section>

      {modalMode && (
        <IncidentFormModal
          mode={modalMode}
          incident={
            modalMode === "edit" ? selectedIncident : null
          }
          submitting={submitting}
          error={mutationError}
          onClose={closeModal}
          onSubmit={
            modalMode === "create"
              ? handleCreateIncident
              : handleUpdateIncident
          }
        />
      )}
    </main>
  )
}

