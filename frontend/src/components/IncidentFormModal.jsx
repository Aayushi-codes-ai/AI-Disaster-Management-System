import { useEffect, useState } from "react"

const INCIDENT_TYPES = [
  "FLOOD",
  "EARTHQUAKE",
  "CYCLONE",
  "WILDFIRE",
  "LANDSLIDE",
  "OTHER",
]

const SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

const STATUSES = [
  "REPORTED",
  "UNDER_REVIEW",
  "ACTIVE",
  "RESOLVED",
]

function createEmptyForm() {
  return {
    incident_type: "OTHER",
    title: "",
    description: "",
    location_text: "",
    latitude: "",
    longitude: "",
    severity: "LOW",
    status: "REPORTED",
  }
}

function incidentToForm(incident) {
  return {
    incident_type: incident.incident_type || "OTHER",
    title: incident.title || "",
    description: incident.description || "",
    location_text: incident.location_text || "",
    latitude:
      incident.latitude != null ? String(incident.latitude) : "",
    longitude:
      incident.longitude != null ? String(incident.longitude) : "",
    severity: incident.severity || "LOW",
    status: incident.status || "REPORTED",
  }
}

function validateForm(form, mode) {
  const errors = {}

  if (!form.title.trim()) {
    errors.title = "Title is required."
  } else if (form.title.trim().length > 255) {
    errors.title = "Title must be 255 characters or fewer."
  }

  if (!form.description.trim()) {
    errors.description = "Description is required."
  } else if (form.description.trim().length > 5000) {
    errors.description = "Description must be 5000 characters or fewer."
  }

  if (!form.location_text.trim()) {
    errors.location_text = "Location is required."
  } else if (form.location_text.trim().length > 500) {
    errors.location_text = "Location must be 500 characters or fewer."
  }

  if (form.latitude.trim() !== "") {
    const latitude = Number(form.latitude)

    if (!Number.isFinite(latitude) || latitude < -90 || latitude > 90) {
      errors.latitude = "Latitude must be between -90 and 90."
    }
  }

  if (form.longitude.trim() !== "") {
    const longitude = Number(form.longitude)

    if (
      !Number.isFinite(longitude) ||
      longitude < -180 ||
      longitude > 180
    ) {
      errors.longitude = "Longitude must be between -180 and 180."
    }
  }

  if (!SEVERITIES.includes(form.severity)) {
    errors.severity = "Select a valid severity."
  }

  if (mode === "create" && !INCIDENT_TYPES.includes(form.incident_type)) {
    errors.incident_type = "Select a valid incident type."
  }

  if (mode === "edit" && !STATUSES.includes(form.status)) {
    errors.status = "Select a valid status."
  }

  return errors
}

function IncidentFormModal({
  mode,
  incident,
  submitting,
  error,
  onClose,
  onSubmit,
}) {
  const [form, setForm] = useState(
    mode === "edit" && incident
      ? incidentToForm(incident)
      : createEmptyForm(),
  )
  const [errors, setErrors] = useState({})

  

  useEffect(() => {
    function handleEscape(event) {
      if (event.key === "Escape" && !submitting) {
        onClose()
      }
    }

    document.addEventListener("keydown", handleEscape)

    return () => {
      document.removeEventListener("keydown", handleEscape)
    }
  }, [onClose, submitting])

  function updateField(field, value) {
    setForm((currentForm) => ({
      ...currentForm,
      [field]: value,
    }))

    setErrors((currentErrors) => ({
      ...currentErrors,
      [field]: "",
    }))
  }

  function handleSubmit(event) {
    event.preventDefault()

    const validationErrors = validateForm(form, mode)

    setErrors(validationErrors)

    if (Object.keys(validationErrors).length > 0) {
      return
    }

    const payload = {
      description: form.description.trim(),
      severity: form.severity,
    }

    if (mode === "create") {
      payload.incident_type = form.incident_type
      payload.title = form.title.trim()
      payload.location_text = form.location_text.trim()

      if (form.latitude.trim() !== "") {
        payload.latitude = Number(form.latitude)
      }

      if (form.longitude.trim() !== "") {
        payload.longitude = Number(form.longitude)
      }
    } else {
      payload.status = form.status
    }

    onSubmit(payload)
  }

  const isEdit = mode === "edit"

  return (
    <div
      className="modal-backdrop"
      role="presentation"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !submitting) {
          onClose()
        }
      }}
    >
      <section
        className="incident-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="incident-modal-title"
      >
        <div className="modal-header">
          <div>
            <p className="page-eyebrow">
              {isEdit ? "UPDATE INCIDENT" : "NEW INCIDENT"}
            </p>

            <h2 id="incident-modal-title">
              {isEdit ? "Edit Incident" : "Create Incident"}
            </h2>

            <p>
              {isEdit
                ? "Update the permitted incident response fields."
                : "Report a new incident to the operations system."}
            </p>
          </div>

          <button
            type="button"
            className="modal-close-button"
            onClick={onClose}
            disabled={submitting}
            aria-label="Close incident form"
          >
            ×
          </button>
        </div>

        <form className="incident-form" onSubmit={handleSubmit} noValidate>
          {!isEdit && (
            <div className="form-field">
              <label htmlFor="incident-type">
                Incident Type
              </label>

              <select
                id="incident-type"
                value={form.incident_type}
                onChange={(event) =>
                  updateField("incident_type", event.target.value)
                }
                disabled={submitting}
              >
                {INCIDENT_TYPES.map((type) => (
                  <option key={type} value={type}>
                    {type.replaceAll("_", " ")}
                  </option>
                ))}
              </select>

              {errors.incident_type && (
                <p className="field-error">{errors.incident_type}</p>
              )}
            </div>
          )}

          {!isEdit && (
            <div className="form-field">
              <label htmlFor="incident-title">
                Title
              </label>

              <input
                id="incident-title"
                type="text"
                value={form.title}
                maxLength={255}
                onChange={(event) =>
                  updateField("title", event.target.value)
                }
                disabled={submitting}
                placeholder="Brief incident title"
                aria-invalid={Boolean(errors.title)}
              />

              {errors.title && (
                <p className="field-error">{errors.title}</p>
              )}
            </div>
          )}

          <div className="form-field">
            <label htmlFor="incident-description">
              Description
            </label>

            <textarea
              id="incident-description"
              value={form.description}
              maxLength={5000}
              rows={5}
              onChange={(event) =>
                updateField("description", event.target.value)
              }
              disabled={submitting}
              placeholder="Describe the incident and current situation"
              aria-invalid={Boolean(errors.description)}
            />

            {errors.description && (
              <p className="field-error">{errors.description}</p>
            )}
          </div>

          {!isEdit && (
            <div className="form-field">
              <label htmlFor="incident-location">
                Location
              </label>

              <input
                id="incident-location"
                type="text"
                value={form.location_text}
                maxLength={500}
                onChange={(event) =>
                  updateField("location_text", event.target.value)
                }
                disabled={submitting}
                placeholder="Location or affected area"
                aria-invalid={Boolean(errors.location_text)}
              />

              {errors.location_text && (
                <p className="field-error">
                  {errors.location_text}
                </p>
              )}
            </div>
          )}

          {!isEdit && (
            <div className="form-row">
              <div className="form-field">
                <label htmlFor="incident-latitude">
                  Latitude <span>(optional)</span>
                </label>

                <input
                  id="incident-latitude"
                  type="number"
                  min="-90"
                  max="90"
                  step="any"
                  value={form.latitude}
                  onChange={(event) =>
                    updateField("latitude", event.target.value)
                  }
                  disabled={submitting}
                  placeholder="e.g. 19.0760"
                  aria-invalid={Boolean(errors.latitude)}
                />

                {errors.latitude && (
                  <p className="field-error">{errors.latitude}</p>
                )}
              </div>

              <div className="form-field">
                <label htmlFor="incident-longitude">
                  Longitude <span>(optional)</span>
                </label>

                <input
                  id="incident-longitude"
                  type="number"
                  min="-180"
                  max="180"
                  step="any"
                  value={form.longitude}
                  onChange={(event) =>
                    updateField("longitude", event.target.value)
                  }
                  disabled={submitting}
                  placeholder="e.g. 72.8777"
                  aria-invalid={Boolean(errors.longitude)}
                />

                {errors.longitude && (
                  <p className="field-error">{errors.longitude}</p>
                )}
              </div>
            </div>
          )}

          <div className="form-row">
            <div className="form-field">
              <label htmlFor="incident-severity">
                Severity
              </label>

              <select
                id="incident-severity"
                value={form.severity}
                onChange={(event) =>
                  updateField("severity", event.target.value)
                }
                disabled={submitting}
              >
                {SEVERITIES.map((severity) => (
                  <option key={severity} value={severity}>
                    {severity}
                  </option>
                ))}
              </select>

              {errors.severity && (
                <p className="field-error">{errors.severity}</p>
              )}
            </div>

            {isEdit && (
              <div className="form-field">
                <label htmlFor="incident-status">
                  Status
                </label>

                <select
                  id="incident-status"
                  value={form.status}
                  onChange={(event) =>
                    updateField("status", event.target.value)
                  }
                  disabled={submitting}
                >
                  {STATUSES.map((status) => (
                    <option key={status} value={status}>
                      {status.replaceAll("_", " ")}
                    </option>
                  ))}
                </select>

                {errors.status && (
                  <p className="field-error">{errors.status}</p>
                )}
              </div>
            )}
          </div>

          {error && (
            <div className="form-error" role="alert">
              {error}
            </div>
          )}

          <div className="modal-actions">
            <button
              type="button"
              className="secondary-button"
              onClick={onClose}
              disabled={submitting}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="primary-button"
              disabled={submitting}
            >
              {submitting
                ? isEdit
                  ? "Saving…"
                  : "Creating…"
                : isEdit
                  ? "Save Changes"
                  : "Create Incident"}
            </button>
          </div>
        </form>
      </section>
    </div>
  )
}

export default IncidentFormModal