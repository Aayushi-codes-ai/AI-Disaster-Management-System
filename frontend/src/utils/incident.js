function formatIncidentDate(value) {
  if (!value) {
    return "Date unavailable"
  }

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return "Date unavailable"
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date)
}

function formatIncidentType(value) {
  if (!value) {
    return "OTHER"
  }

  return value.replaceAll("_", " ")
}

function formatStatus(value) {
  if (!value) {
    return "UNKNOWN"
  }

  return value.replaceAll("_", " ")
}

export { formatIncidentDate, formatIncidentType, formatStatus }