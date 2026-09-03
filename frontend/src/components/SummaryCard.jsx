function SummaryCard({ label, value = "—", description }) {
  return (
    <article className="summary-card">
      <p className="summary-label">{label}</p>
      <p className="summary-value">{value}</p>
      <p className="summary-description">{description}</p>
    </article>
  )
}

export default SummaryCard