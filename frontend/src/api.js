const API_BASE = '/api/v1';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body && body.detail) {
        message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail);
      }
    } catch {
      // ignore non-JSON error body
    }
    throw new Error(message);
  }
  return res.json();
}

export function fetchAgents() {
  return request('/agents');
}

export function fetchApplications({
  agentId,
  product,
  dateRange,
  status,
  search,
  sortBy,
  sortDir,
}) {
  const params = new URLSearchParams({
    agent_id: agentId,
    product: product || 'All Products',
    date_range: dateRange || 'QTD',
    status: status || 'All',
    search: search || '',
    sort_by: sortBy || 'date',
    sort_dir: sortDir || 'desc',
  });
  return request(`/applications?${params.toString()}`);
}

export function fetchApplicationDetail(applicationId, agentId) {
  const params = new URLSearchParams({ agent_id: agentId });
  return request(`/applications/${encodeURIComponent(applicationId)}?${params.toString()}`);
}

export function createApplication(payload) {
  return request('/applications', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function resumeApplication(applicationId, agentId) {
  const params = new URLSearchParams({ agent_id: agentId });
  return request(`/applications/${encodeURIComponent(applicationId)}/resume?${params.toString()}`, {
    method: 'POST',
  });
}

export function archiveApplication(applicationId, agentId, archived = true) {
  const params = new URLSearchParams({ agent_id: agentId });
  return request(`/applications/${encodeURIComponent(applicationId)}/archive?${params.toString()}`, {
    method: 'PATCH',
    body: JSON.stringify({ archived }),
  });
}

export function createSupportTicket(applicationId, payload) {
  return request(`/applications/${encodeURIComponent(applicationId)}/support-tickets`, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function buildExportUrl({
  agentId,
  product,
  dateRange,
  status,
  search,
  sortBy,
  sortDir,
}) {
  const params = new URLSearchParams({
    agent_id: agentId,
    product: product || 'All Products',
    date_range: dateRange || 'QTD',
    status: status || 'All',
    search: search || '',
    sort_by: sortBy || 'date',
    sort_dir: sortDir || 'desc',
  });
  return `${API_BASE}/applications/export?${params.toString()}`;
}
