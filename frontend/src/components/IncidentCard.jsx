import {
  formatIncidentDate,
  formatIncidentType,
  formatStatus,
} from "../utils/incident"

function IncidentCard({ incident, isSelected, onSelect }) {
  return (
    <button
      type="button"
      className={`incident-card ${isSelected ? "selected" : ""}`}
      onClick={() => onSelect(incident)}
      aria-pressed={isSelected}
    >
      <div className="incident-card-top">
        <div>
          <p className="incident-type">
            {formatIncidentType(incident.incident_type)}
          </p>

          <h3>{incident.title || "Untitled incident"}</h3>
        </div>

        <span
          className={`status-badge status-${incident.status || "unknown"}`}
        >
          {formatStatus(incident.status)}
        </span>
      </div>

      <div className="incident-card-meta">
        <span
          className={`severity-badge severity-${incident.severity || "unknown"}`}
        >
          {incident.severity || "UNKNOWN"}
        </span>

        <span className="incident-location">
          {incident.location_text || "Location unavailable"}
        </span>
      </div>

      <p className="incident-created">
        Reported {formatIncidentDate(incident.created_at)}
      </p>
    </button>
  )
}

export default IncidentCard