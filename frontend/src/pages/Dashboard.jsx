import { useEffect, useMemo, useState } from "react"

import IncidentCard from "../components/IncidentCard"
import SectionHeader from "../components/SectionHeader"
import SummaryCard from "../components/SummaryCard"
import { getIncidents } from "../services/api"
import {
  formatIncidentDate,
  formatIncidentType,
  formatStatus,
} from "../utils/incident"

function Dashboard() {
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [selectedIncident, setSelectedIncident] = useState(null)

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
      result.data.find((incident) => incident.id === currentSelection.id) ||
      null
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
      active: incidents.filter((incident) => incident.status === "ACTIVE")
        .length,
      highSeverity: incidents.filter(
        (incident) =>
          incident.severity === "HIGH" || incident.severity === "CRITICAL",
      ).length,
      resolved: incidents.filter((incident) => incident.status === "RESOLVED")
        .length,
    }
  }, [incidents])

  return (
    <main className="dashboard">
      <section className="dashboard-intro">
        <div>
          <p className="page-eyebrow">CONTROL CENTER</p>
          <h2>Disaster Operations Dashboard</h2>
          <p>
            Monitor reported incidents and coordinate response activity from a
            centralized workspace.
          </p>
        </div>

        <button type="button" className="primary-button">
          + Create Incident
        </button>
      </section>

      <section className="summary-section" aria-labelledby="summary-heading">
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

      <section className="dashboard-section" aria-labelledby="incidents-heading">
        <SectionHeader
          title="Incidents"
          description={
            loading
              ? "Retrieving incidents from the operations API."
              : `${incidents.length} incident${
                  incidents.length === 1 ? "" : "s"
                } available.`
          }
          action={
            <button
              type="button"
              className="secondary-button"
              onClick={loadIncidents}
              disabled={loading}
            >
              {loading ? "Loading…" : "Refresh"}
            </button>
          }
        />

        {loading && (
          <div className="incident-state" role="status" aria-live="polite">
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
              Incident records from the FastAPI service will appear here when
              they are available.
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
                onSelect={setSelectedIncident}
              />
            ))}
          </div>
        )}
      </section>

      <section className="dashboard-section" aria-labelledby="details-heading">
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
                  {formatIncidentType(selectedIncident.incident_type)}
                </p>

                <h3>
                  {selectedIncident.title || "Untitled incident"}
                </h3>
              </div>

              <div className="details-badges">
                <span
                  className={`severity-badge severity-${selectedIncident.severity || "unknown"}`}
                >
                  {selectedIncident.severity || "UNKNOWN"}
                </span>

                <span
                  className={`status-badge status-${selectedIncident.status || "unknown"}`}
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
                  {selectedIncident.latitude != null &&
                  selectedIncident.longitude != null
                    ? `${selectedIncident.latitude}, ${selectedIncident.longitude}`
                    : "Coordinates unavailable"}
                </p>
              </div>

              <div className="detail-item">
                <span>Reported</span>
                <p>{formatIncidentDate(selectedIncident.created_at)}</p>
              </div>

              <div className="detail-item">
                <span>Last Updated</span>
                <p>{formatIncidentDate(selectedIncident.updated_at)}</p>
              </div>
            </div>
          </article>
        ) : (
          <div className="details-placeholder">
            <p>
              Select an incident from the list to view its details.
            </p>
          </div>
        )}
      </section>
    </main>
  )
}

export default Dashboard