import SectionHeader from "../components/SectionHeader"
import SummaryCard from "../components/SummaryCard"

function Dashboard() {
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
          description="Live incident statistics will appear here once API integration is enabled."
        />

        <div className="summary-grid">
          <SummaryCard
            label="Incidents"
            description="Total reported incidents"
          />

          <SummaryCard
            label="Active Incidents"
            description="Incidents currently active"
          />

          <SummaryCard
            label="Reported"
            description="Awaiting review"
          />

          <SummaryCard
            label="Under Review"
            description="Currently being assessed"
          />

          <SummaryCard
            label="Resolved"
            description="Successfully resolved"
          />
        </div>
      </section>

      <section className="dashboard-section" aria-labelledby="incidents-heading">
        <SectionHeader
          title="Incidents"
          description="Incident records will be displayed here in the next frontend step."
          action={
            <button type="button" className="secondary-button">
              View All
            </button>
          }
        />

        <div className="empty-state">
          <div className="empty-icon" aria-hidden="true">
            +
          </div>

          <h3>No incident data loaded</h3>

          <p>
            Connect to the Incident API in the next step to display real
            incident records.
          </p>
        </div>
      </section>

      <section className="dashboard-section" aria-labelledby="details-heading">
        <SectionHeader
          title="Incident Details"
          description="Select an incident to view its details and response information."
        />

        <div className="details-placeholder">
          <p>Select an incident from the list to view details.</p>
        </div>
      </section>
    </main>
  )
}

export default Dashboard