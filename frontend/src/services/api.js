const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  })

  if (!response.ok) {
    throw new Error(`API request failed with status ${response.status}`)
  }

  if (response.status === 204) {
    return null
  }

  return response.json()
}

async function getIncidents() {
  return apiRequest("/api/incidents")
}

async function createIncident(incidentData) {
  return apiRequest("/api/incidents", {
    method: "POST",
    body: JSON.stringify(incidentData),
  })
}

async function updateIncident(incidentId, incidentData) {
  return apiRequest(`/api/incidents/${incidentId}`, {
    method: "PATCH",
    body: JSON.stringify(incidentData),
  })
}

async function deleteIncident(incidentId) {
  return apiRequest(`/api/incidents/${incidentId}`, {
    method: "DELETE",
  })
}
async function analyzeIncident(incidentId) {
  return apiRequest(`/api/incidents/${incidentId}/analyze`, {
    method: "POST",
  })
}

export {
  API_BASE_URL,
  apiRequest,
  getIncidents,
  createIncident,
  updateIncident,
  deleteIncident,
  analyzeIncident,
}