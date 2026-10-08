import Header from "./components/Header"
import Dashboard from "./pages/Dashboard"

function App() {
  return (
    <div className="app">
      <Header />

      <div className="app-content">
        <Dashboard />
      </div>

      <footer className="app-footer">
        <span>AI Disaster Management System</span>
        <span>Phase 1</span>
      </footer>
    </div>
  )
}

export default App
