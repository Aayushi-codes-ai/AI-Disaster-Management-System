function Header() {
  return (
    <header className="app-header">
      <div className="brand">
        <div className="brand-mark" aria-hidden="true">
          DM
        </div>

        <div>
          <p className="brand-eyebrow">PHASE 1</p>
          <h1>AI Disaster Management System</h1>
        </div>
      </div>

      <nav className="header-actions" aria-label="Primary navigation">
        <button type="button" className="nav-button active">
          Dashboard
        </button>

        <button type="button" className="nav-button">
          Incidents
        </button>
      </nav>
    </header>
  )
}

export default Header