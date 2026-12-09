import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  archiveApplication,
  buildExportUrl,
  createApplication,
  createSupportTicket,
  fetchAgents,
  fetchApplicationDetail,
  fetchApplications,
  resumeApplication,
} from './api';

const DATE_RANGE_OPTIONS = ['QTD', 'All Dates', 'MTD', 'YTD', 'Last 30 Days'];

const PRODUCT_CREATE_OPTIONS = [
  'NewBridge Final Expense',
  'NewBridge Term',
  'NewBridge Whole Life',
  'NewBridge IUL',
];

const DEFAULT_AGENT_ID = 'AGT-1001';

function getInitialAgentId() {
  const params = new URLSearchParams(window.location.search);
  return params.get('agent_id')?.trim() || DEFAULT_AGENT_ID;
}

function formatDateDisplay(isoDate) {
  if (!isoDate) return '—';
  const parts = isoDate.split('-');
  if (parts.length !== 3) return isoDate;
  return `${parts[1]}/${parts[2]}/${parts[0]}`;
}

function statusClassName(status) {
  switch (status) {
    case 'Quote Started':
      return 'status-pill status-quote';
    case 'In Progress':
      return 'status-pill status-progress';
    case 'Submitted':
      return 'status-pill status-submitted';
    case 'Issued':
      return 'status-pill status-issued';
    case 'Archived':
      return 'status-pill status-archived';
    default:
      return 'status-pill status-quote';
  }
}

/* --- Clean inline SVG icons matching the reference UI --- */
const SearchIcon = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="11" cy="11" r="8" />
    <path d="m21 21-4.3-4.3" />
  </svg>
);

const FunnelIcon = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3" />
  </svg>
);

const ColumnsIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
    <rect x="3" y="4" width="18" height="16" rx="2" />
    <line x1="9" y1="4" x2="9" y2="20" />
    <line x1="15" y1="4" x2="15" y2="20" />
  </svg>
);

const DownloadIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
    <polyline points="7 10 12 15 17 10" />
    <line x1="12" y1="15" x2="12" y2="3" />
  </svg>
);

const DotsVerticalIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
    <circle cx="12" cy="5" r="1.75" />
    <circle cx="12" cy="12" r="1.75" />
    <circle cx="12" cy="19" r="1.75" />
  </svg>
);

const EyeIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

const HeadsetIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d="M3 18v-6a9 9 0 0 1 18 0v6" />
    <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3Z" />
    <path d="M3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3Z" />
  </svg>
);

const ArchiveIcon = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <rect x="2" y="4" width="20" height="5" rx="1" />
    <path d="M4 9v9a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9" />
    <path d="M10 13h4" />
  </svg>
);

const ChevronDownIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.3" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="6 9 12 15 18 9" />
  </svg>
);

export default function App() {
  const [agents, setAgents] = useState([]);
  const [agentId, setAgentId] = useState(getInitialAgentId);
  const [currentAgent, setCurrentAgent] = useState(null);

  // Filter & sort state
  const [product, setProduct] = useState('All Products');
  const [dateRange, setDateRange] = useState('QTD');
  const [status, setStatus] = useState('All');
  const [searchInput, setSearchInput] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [sortBy, setSortBy] = useState('date');
  const [sortDir, setSortDir] = useState('desc');

  // Column visibility (matches Image 1 by default; toggling shows Image 2 columns)
  const [showTermColumn, setShowTermColumn] = useState(false);
  const [showRuwColumn, setShowRuwColumn] = useState(false);
  const [columnMenuOpen, setColumnMenuOpen] = useState(false);

  // Data state
  const [applications, setApplications] = useState([]);
  const [availableProducts, setAvailableProducts] = useState([]);
  const [availableStatuses, setAvailableStatuses] = useState([
    'Quote Started',
    'In Progress',
    'Submitted',
    'Issued',
    'Archived',
  ]);
  const [totalCount, setTotalCount] = useState(0);
  const [filteredCount, setFilteredCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Row action popover & modals
  const [openMenuId, setOpenMenuId] = useState(null);
  const [detailApp, setDetailApp] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [newAppOpen, setNewAppOpen] = useState(false);
  const [ticketApp, setTicketApp] = useState(null);
  const [toast, setToast] = useState('');

  // Form states
  const [newForm, setNewForm] = useState({
    owner_insured: '',
    phone: '',
    product: 'NewBridge Term',
    term: '20 Year',
    coverage: '',
    premium: '',
    validity_days: 30,
  });
  const [ticketForm, setTicketForm] = useState({ subject: '', description: '' });
  const [submitting, setSubmitting] = useState(false);

  const menuContainerRef = useRef(null);
  const columnPopoverRef = useRef(null);

  const showToast = useCallback((message) => {
    setToast(message);
  }, []);

  useEffect(() => {
    if (!toast) return undefined;
    const t = setTimeout(() => setToast(''), 3200);
    return () => clearTimeout(t);
  }, [toast]);

  // Debounce search input
  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(searchInput), 180);
    return () => clearTimeout(t);
  }, [searchInput]);

  // Sync agent_id to URL query string
  useEffect(() => {
    const url = new URL(window.location.href);
    url.searchParams.set('agent_id', agentId);
    window.history.replaceState({}, '', url.toString());
  }, [agentId]);

  // Load agent directory
  useEffect(() => {
    fetchAgents()
      .then((res) => setAgents(res.agents || []))
      .catch(() => {});
  }, []);

  // Load applications whenever agent or filters change
  const loadApplications = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchApplications({
        agentId,
        product,
        dateRange,
        status,
        search: debouncedSearch,
        sortBy,
        sortDir,
      });
      setCurrentAgent(data.agent);
      setApplications(data.applications || []);
      setAvailableProducts(data.available_products || []);
      setAvailableStatuses(data.available_statuses || []);
      setTotalCount(data.total_count ?? 0);
      setFilteredCount(data.filtered_count ?? 0);
    } catch (err) {
      setError(err.message || 'Failed to load applications');
      setApplications([]);
      setTotalCount(0);
      setFilteredCount(0);
    } finally {
      setLoading(false);
    }
  }, [agentId, product, dateRange, status, debouncedSearch, sortBy, sortDir]);

  useEffect(() => {
    loadApplications();
  }, [loadApplications]);

  // Close popovers on outside click / Escape
  useEffect(() => {
    function handleDocumentClick(e) {
      if (openMenuId && menuContainerRef.current && !menuContainerRef.current.contains(e.target)) {
        setOpenMenuId(null);
      }
      if (columnMenuOpen && columnPopoverRef.current && !columnPopoverRef.current.contains(e.target)) {
        setColumnMenuOpen(false);
      }
    }
    function handleKeyDown(e) {
      if (e.key === 'Escape') {
        setOpenMenuId(null);
        setColumnMenuOpen(false);
        setDetailApp(null);
        setNewAppOpen(false);
        setTicketApp(null);
      }
    }
    document.addEventListener('mousedown', handleDocumentClick);
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handleDocumentClick);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [openMenuId, columnMenuOpen]);

  const handleAgentChange = (nextAgentId) => {
    setAgentId(nextAgentId);
    setProduct('All Products');
    setStatus('All');
    setSearchInput('');
    setDebouncedSearch('');
    setOpenMenuId(null);
  };

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortDir((prev) => (prev === 'desc' ? 'asc' : 'desc'));
    } else {
      setSortBy(column);
      setSortDir(column === 'date' ? 'desc' : 'asc');
    }
  };

  const handleOpenDetails = async (appItem) => {
    setOpenMenuId(null);
    setDetailApp(appItem);
    setDetailLoading(true);
    try {
      const fresh = await fetchApplicationDetail(appItem.application_id, agentId);
      setDetailApp(fresh);
    } catch (err) {
      showToast(err.message);
    } finally {
      setDetailLoading(false);
    }
  };

  const handleResume = async (appItem) => {
    setOpenMenuId(null);
    try {
      const updated = await resumeApplication(appItem.application_id, agentId);
      showToast(`Resumed ${updated.application_id} (${updated.status})`);
      loadApplications();
      if (detailApp && detailApp.application_id === updated.application_id) {
        setDetailApp((prev) => (prev ? { ...prev, ...updated } : prev));
      }
    } catch (err) {
      showToast(err.message);
    }
  };

  const handleArchiveToggle = async (appItem) => {
    setOpenMenuId(null);
    const nextArchived = !appItem.is_archived;
    try {
      await archiveApplication(appItem.application_id, agentId, nextArchived);
      showToast(
        nextArchived
          ? `Archived ${appItem.application_id}`
          : `Restored ${appItem.application_id}`
      );
      loadApplications();
      fetchAgents().then((res) => setAgents(res.agents || [])).catch(() => {});
      if (detailApp && detailApp.application_id === appItem.application_id) {
        setDetailApp(null);
      }
    } catch (err) {
      showToast(err.message);
    }
  };

  const handleCreateApplication = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const created = await createApplication({
        agent_id: agentId,
        ...newForm,
        validity_days: Number(newForm.validity_days) || 30,
      });
      setNewAppOpen(false);
      setNewForm({
        owner_insured: '',
        phone: '',
        product: 'NewBridge Term',
        term: '20 Year',
        coverage: '',
        premium: '',
        validity_days: 30,
      });
      showToast(`Created application ${created.application_id}`);
      loadApplications();
      fetchAgents().then((res) => setAgents(res.agents || [])).catch(() => {});
    } catch (err) {
      showToast(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleCreateTicket = async (e) => {
    e.preventDefault();
    if (!ticketApp) return;
    setSubmitting(true);
    try {
      const created = await createSupportTicket(ticketApp.application_id, {
        agent_id: agentId,
        subject: ticketForm.subject,
        description: ticketForm.description,
      });
      setTicketApp(null);
      setTicketForm({ subject: '', description: '' });
      showToast(`Opened ticket ${created.ticket_id} for ${created.application_id}`);
    } catch (err) {
      showToast(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleExportCsv = () => {
    const url = buildExportUrl({
      agentId,
      product,
      dateRange,
      status,
      search: debouncedSearch,
      sortBy,
      sortDir,
    });
    window.location.href = url;
  };

  const subtitleText = useMemo(() => {
    const prodLabel = product === 'All Products' ? 'all products' : product;
    const dateLabel = dateRange === 'All Dates' ? 'all dates' : dateRange;
    const agentTag = currentAgent ? `${currentAgent.agent_id} (${currentAgent.name})` : agentId;
    return `Showing applications across ${prodLabel} · ${dateLabel} · ${filteredCount} total · Agent ${agentTag}`;
  }, [product, dateRange, filteredCount, currentAgent, agentId]);

  const sortIndicator = (column) => {
    if (sortBy !== column) {
      return <span className="sort-arrow sort-arrow-idle">↕</span>;
    }
    return <span className="sort-arrow sort-arrow-active">{sortDir === 'desc' ? '↓' : '↑'}</span>;
  };

  return (
    <div className="page-shell">
      <div className="page-container">
        {/* Top Blue Header */}
        <header className="top-header">
          <div className="header-title-block">
            <h1>Application Management</h1>
            <p className="header-subtitle">{subtitleText}</p>
          </div>

          <div className="header-controls">
            {/* Agent ID switcher (URL-synced ?agent_id=...) */}
            <label className="header-pill" title="Switch active agent ID">
              <span className="pill-label">AGENT</span>
              <select
                aria-label="Agent ID"
                value={agentId}
                onChange={(e) => handleAgentChange(e.target.value)}
              >
                {agents.length > 0 ? (
                  agents.map((ag) => (
                    <option key={ag.agent_id} value={ag.agent_id}>
                      {ag.agent_id} · {ag.name}
                    </option>
                  ))
                ) : (
                  <option value={agentId}>{agentId}</option>
                )}
              </select>
              <span className="pill-chevron">
                <ChevronDownIcon />
              </span>
            </label>

            {/* Product Filter */}
            <label className="header-pill">
              <span className="pill-label">PRODUCT</span>
              <select
                aria-label="Product filter"
                value={product}
                onChange={(e) => setProduct(e.target.value)}
              >
                <option value="All Products">All Products</option>
                {availableProducts.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
              <span className="pill-chevron">
                <ChevronDownIcon />
              </span>
            </label>

            {/* Date Filter */}
            <label className="header-pill header-pill-compact">
              <span className="pill-label">DATE</span>
              <select
                aria-label="Date range filter"
                value={dateRange}
                onChange={(e) => setDateRange(e.target.value)}
              >
                {DATE_RANGE_OPTIONS.map((opt) => (
                  <option key={opt} value={opt}>
                    {opt}
                  </option>
                ))}
              </select>
              <span className="pill-chevron">
                <ChevronDownIcon />
              </span>
            </label>

            {/* Header Columns Shortcut Button */}
            <button
              type="button"
              className={`header-icon-btn ${showTermColumn || showRuwColumn ? 'is-active' : ''}`}
              title="Toggle extended columns (Term, Current RUW Status)"
              onClick={() => {
                const next = !(showTermColumn && showRuwColumn);
                setShowTermColumn(next);
                setShowRuwColumn(next);
              }}
            >
              <ColumnsIcon />
            </button>

            {/* + New Application Primary Button */}
            <button
              type="button"
              className="primary-cta-btn"
              onClick={() => setNewAppOpen(true)}
            >
              + New Application
            </button>
          </div>
        </header>

        {/* Main White Card */}
        <main className="table-card">
          {/* Card Toolbar */}
          <div className="card-toolbar">
            <div className="toolbar-left">
              <div className="search-box">
                <span className="search-icon">
                  <SearchIcon />
                </span>
                <input
                  type="text"
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                  placeholder="Search by name, Application ID, policy number, phone..."
                  aria-label="Search applications"
                />
                {searchInput && (
                  <button
                    type="button"
                    className="search-clear"
                    onClick={() => setSearchInput('')}
                    aria-label="Clear search"
                  >
                    ×
                  </button>
                )}
              </div>

              <label className="status-filter-pill">
                <span className="status-filter-icon">
                  <FunnelIcon />
                </span>
                <span className="pill-label">STATUS</span>
                <select
                  aria-label="Status filter"
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                >
                  <option value="All">All</option>
                  {availableStatuses.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
                <span className="pill-chevron">
                  <ChevronDownIcon />
                </span>
              </label>
            </div>

            <div className="toolbar-right" ref={columnPopoverRef}>
              <button
                type="button"
                className="toolbar-icon-btn"
                title="Export filtered applications as CSV"
                onClick={handleExportCsv}
              >
                <DownloadIcon />
              </button>

              <button
                type="button"
                className={`toolbar-icon-btn ${columnMenuOpen ? 'is-active' : ''}`}
                title="Customize columns"
                onClick={() => setColumnMenuOpen((prev) => !prev)}
              >
                <ColumnsIcon />
              </button>

              {columnMenuOpen && (
                <div className="columns-popover">
                  <div className="columns-popover-title">OPTIONAL COLUMNS</div>
                  <label className="columns-option">
                    <input
                      type="checkbox"
                      checked={showTermColumn}
                      onChange={(e) => setShowTermColumn(e.target.checked)}
                    />
                    <span>Term</span>
                  </label>
                  <label className="columns-option">
                    <input
                      type="checkbox"
                      checked={showRuwColumn}
                      onChange={(e) => setShowRuwColumn(e.target.checked)}
                    />
                    <span>Current RUW Status</span>
                  </label>
                </div>
              )}
            </div>
          </div>

          {/* Table */}
          <div className="table-scroll">
            <table className="apps-table">
              <thead>
                <tr>
                  <th>
                    <button
                      type="button"
                      className="th-sort-btn"
                      onClick={() => handleSort('application_id')}
                    >
                      APPLICATION ID {sortIndicator('application_id')}
                    </button>
                  </th>
                  <th>
                    <button
                      type="button"
                      className="th-sort-btn"
                      onClick={() => handleSort('date')}
                    >
                      DATE {sortIndicator('date')}
                    </button>
                  </th>
                  <th>EXPIRES IN</th>
                  <th>OWNER / INSURED</th>
                  <th>PRODUCT</th>
                  <th>STATUS</th>
                  {showTermColumn && <th>TERM</th>}
                  <th>COVERAGE</th>
                  <th>PREMIUM</th>
                  <th>POLICY #</th>
                  {showRuwColumn && <th>CURRENT RUW STATUS</th>}
                  <th className="th-actions">ACTIONS</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr>
                    <td colSpan={showTermColumn || showRuwColumn ? 12 : 10} className="table-state-cell">
                      Loading applications for {agentId}...
                    </td>
                  </tr>
                ) : error ? (
                  <tr>
                    <td colSpan={showTermColumn || showRuwColumn ? 12 : 10} className="table-state-cell table-error">
                      {error}
                    </td>
                  </tr>
                ) : applications.length === 0 ? (
                  <tr>
                    <td colSpan={showTermColumn || showRuwColumn ? 12 : 10} className="table-state-cell">
                      No applications match the selected filters for {agentId}.
                    </td>
                  </tr>
                ) : (
                  applications.map((item, idx) => {
                    const isMenuOpen = openMenuId === item.application_id;
                    const dropUp = applications.length > 3 && idx >= applications.length - 2;
                    return (
                      <tr key={item.application_id}>
                        <td>
                          <button
                            type="button"
                            className="app-id-link"
                            onClick={() => handleOpenDetails(item)}
                          >
                            {item.application_id}
                          </button>
                        </td>
                        <td className="cell-date">{formatDateDisplay(item.date)}</td>
                        <td
                          className="cell-expires"
                          title={
                            item.expires_at
                              ? `${item.is_expired ? 'Expired on' : 'Expires on'} ${formatDateDisplay(item.expires_at)}`
                              : 'No expiration date'
                          }
                        >
                          {item.expires_in_label}
                        </td>
                        <td className={item.owner_insured ? 'cell-owner' : 'cell-muted'}>
                          {item.owner_insured || '—'}
                        </td>
                        <td className="cell-product">{item.product}</td>
                        <td>
                          <span className={statusClassName(item.status)}>
                            <span className="status-dot" />
                            {item.status}
                          </span>
                        </td>
                        {showTermColumn && (
                          <td className={item.term ? '' : 'cell-muted'}>{item.term || '—'}</td>
                        )}
                        <td className={item.coverage ? '' : 'cell-muted'}>{item.coverage || '—'}</td>
                        <td className={item.premium ? '' : 'cell-muted'}>{item.premium || '—'}</td>
                        <td className={item.policy_number ? 'cell-mono' : 'cell-muted'}>
                          {item.policy_number || '—'}
                        </td>
                        {showRuwColumn && (
                          <td className={item.current_ruw_status ? '' : 'cell-muted'}>
                            {item.current_ruw_status || '—'}
                          </td>
                        )}
                        <td className="cell-actions">
                          <div
                            className="actions-wrap"
                            ref={isMenuOpen ? menuContainerRef : null}
                          >
                            {item.can_resume && (
                              <button
                                type="button"
                                className="resume-pill-btn"
                                onClick={() => handleResume(item)}
                              >
                                <span className="resume-dot" />
                                Resume
                              </button>
                            )}
                            <button
                              type="button"
                              className={`kebab-btn ${isMenuOpen ? 'is-open' : ''}`}
                              aria-label={`Actions for ${item.application_id}`}
                              onClick={() =>
                                setOpenMenuId(isMenuOpen ? null : item.application_id)
                              }
                            >
                              <DotsVerticalIcon />
                            </button>

                            {isMenuOpen && (
                              <div className={`action-dropdown ${dropUp ? 'drop-up' : ''}`} role="menu">
                                <div className="action-dropdown-header">
                                  {item.application_id.toUpperCase()}
                                </div>
                                <button
                                  type="button"
                                  className="action-dropdown-item"
                                  role="menuitem"
                                  onClick={() => handleOpenDetails(item)}
                                >
                                  <EyeIcon />
                                  <span>View Application Details</span>
                                </button>
                                <button
                                  type="button"
                                  className="action-dropdown-item"
                                  role="menuitem"
                                  onClick={() => {
                                    setOpenMenuId(null);
                                    setTicketApp(item);
                                  }}
                                >
                                  <HeadsetIcon />
                                  <span>Open a Customer Support Ticket</span>
                                </button>
                                <button
                                  type="button"
                                  className="action-dropdown-item"
                                  role="menuitem"
                                  onClick={() => handleArchiveToggle(item)}
                                >
                                  <ArchiveIcon />
                                  <span>{item.is_archived ? 'Unarchive' : 'Archive'}</span>
                                </button>
                              </div>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>

          {/* Clean Footer (No Pagination) */}
          <div className="card-footer">
            <span>
              {status === 'Archived'
                ? `Showing ${filteredCount} archived application${filteredCount === 1 ? '' : 's'}`
                : `Showing ${filteredCount} of ${totalCount} application${totalCount === 1 ? '' : 's'}`}
            </span>
          </div>
        </main>
      </div>

      {/* View Application Details Modal */}
      {detailApp && (
        <div className="modal-backdrop" onClick={() => setDetailApp(null)}>
          <div className="modal-panel" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div>
                <div className="modal-eyebrow">APPLICATION DETAILS</div>
                <h2>{detailApp.application_id}</h2>
              </div>
              <button
                type="button"
                className="modal-close"
                onClick={() => setDetailApp(null)}
                aria-label="Close"
              >
                ×
              </button>
            </div>
            <div className="modal-body">
              <div className="detail-grid">
                <div>
                  <span className="detail-label">Agent ID</span>
                  <span className="detail-value">{detailApp.agent_id}</span>
                </div>
                <div>
                  <span className="detail-label">Date</span>
                  <span className="detail-value">{formatDateDisplay(detailApp.date)}</span>
                </div>
                <div>
                  <span className="detail-label">Expires In</span>
                  <span className="detail-value">
                    {detailApp.expires_in_label}
                    {detailApp.expires_at ? ` (${formatDateDisplay(detailApp.expires_at)})` : ''}
                  </span>
                </div>
                <div>
                  <span className="detail-label">Status</span>
                  <span className="detail-value">
                    <span className={statusClassName(detailApp.status)}>
                      <span className="status-dot" />
                      {detailApp.status}
                    </span>
                  </span>
                </div>
                <div>
                  <span className="detail-label">Owner / Insured</span>
                  <span className="detail-value">{detailApp.owner_insured || '—'}</span>
                </div>
                <div>
                  <span className="detail-label">Phone</span>
                  <span className="detail-value">{detailApp.phone || '—'}</span>
                </div>
                <div>
                  <span className="detail-label">Product</span>
                  <span className="detail-value">{detailApp.product}</span>
                </div>
                <div>
                  <span className="detail-label">Term</span>
                  <span className="detail-value">{detailApp.term || '—'}</span>
                </div>
                <div>
                  <span className="detail-label">Coverage</span>
                  <span className="detail-value">{detailApp.coverage || '—'}</span>
                </div>
                <div>
                  <span className="detail-label">Premium</span>
                  <span className="detail-value">{detailApp.premium || '—'}</span>
                </div>
                <div>
                  <span className="detail-label">Policy #</span>
                  <span className="detail-value">{detailApp.policy_number || '—'}</span>
                </div>
                <div>
                  <span className="detail-label">Current RUW Status</span>
                  <span className="detail-value">{detailApp.current_ruw_status || '—'}</span>
                </div>
              </div>

              {!detailLoading && detailApp.support_tickets && detailApp.support_tickets.length > 0 && (
                <div className="tickets-section">
                  <div className="detail-label">SUPPORT TICKETS ({detailApp.support_tickets.length})</div>
                  {detailApp.support_tickets.map((t) => (
                    <div key={t.ticket_id} className="ticket-card">
                      <div className="ticket-card-top">
                        <strong>{t.ticket_id}</strong> — {t.subject}
                      </div>
                      <p>{t.description}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
            <div className="modal-footer">
              {detailApp.can_resume && (
                <button
                  type="button"
                  className="resume-pill-btn"
                  onClick={() => handleResume(detailApp)}
                >
                  <span className="resume-dot" />
                  Resume
                </button>
              )}
              <button
                type="button"
                className="btn-secondary"
                onClick={() => {
                  const target = detailApp;
                  setDetailApp(null);
                  setTicketApp(target);
                }}
              >
                Open Support Ticket
              </button>
              <button type="button" className="btn-primary" onClick={() => setDetailApp(null)}>
                Done
              </button>
            </div>
          </div>
        </div>
      )}

      {/* + New Application Modal */}
      {newAppOpen && (
        <div className="modal-backdrop" onClick={() => setNewAppOpen(false)}>
          <div className="modal-panel" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div>
                <div className="modal-eyebrow">AGENT {agentId}</div>
                <h2>New Application</h2>
              </div>
              <button
                type="button"
                className="modal-close"
                onClick={() => setNewAppOpen(false)}
                aria-label="Close"
              >
                ×
              </button>
            </div>
            <form onSubmit={handleCreateApplication}>
              <div className="modal-body form-grid">
                <label className="form-field">
                  <span>Product *</span>
                  <select
                    required
                    value={newForm.product}
                    onChange={(e) => setNewForm({ ...newForm, product: e.target.value })}
                  >
                    {PRODUCT_CREATE_OPTIONS.map((p) => (
                      <option key={p} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="form-field">
                  <span>Owner / Insured</span>
                  <input
                    type="text"
                    placeholder="e.g. Jordan Rivera"
                    value={newForm.owner_insured}
                    onChange={(e) => setNewForm({ ...newForm, owner_insured: e.target.value })}
                  />
                </label>
                <label className="form-field">
                  <span>Phone</span>
                  <input
                    type="text"
                    placeholder="e.g. 555-014-9900"
                    value={newForm.phone}
                    onChange={(e) => setNewForm({ ...newForm, phone: e.target.value })}
                  />
                </label>
                <label className="form-field">
                  <span>Term</span>
                  <input
                    type="text"
                    placeholder="e.g. 20 Year"
                    value={newForm.term}
                    onChange={(e) => setNewForm({ ...newForm, term: e.target.value })}
                  />
                </label>
                <label className="form-field">
                  <span>Coverage</span>
                  <input
                    type="text"
                    placeholder="e.g. $250,000"
                    value={newForm.coverage}
                    onChange={(e) => setNewForm({ ...newForm, coverage: e.target.value })}
                  />
                </label>
                <label className="form-field">
                  <span>Premium</span>
                  <input
                    type="text"
                    placeholder="e.g. $45/mo"
                    value={newForm.premium}
                    onChange={(e) => setNewForm({ ...newForm, premium: e.target.value })}
                  />
                </label>
                <label className="form-field">
                  <span>Quote Validity (Days)</span>
                  <input
                    type="number"
                    min="1"
                    max="365"
                    value={newForm.validity_days}
                    onChange={(e) => setNewForm({ ...newForm, validity_days: e.target.value })}
                  />
                </label>
              </div>
              <div className="modal-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setNewAppOpen(false)}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={submitting}>
                  {submitting ? 'Creating...' : 'Create Quote'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Open Customer Support Ticket Modal */}
      {ticketApp && (
        <div className="modal-backdrop" onClick={() => setTicketApp(null)}>
          <div className="modal-panel" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div>
                <div className="modal-eyebrow">CUSTOMER SUPPORT TICKET</div>
                <h2>{ticketApp.application_id}</h2>
              </div>
              <button
                type="button"
                className="modal-close"
                onClick={() => setTicketApp(null)}
                aria-label="Close"
              >
                ×
              </button>
            </div>
            <form onSubmit={handleCreateTicket}>
              <div className="modal-body form-stack">
                <label className="form-field">
                  <span>Subject *</span>
                  <input
                    type="text"
                    required
                    minLength={2}
                    placeholder="Brief summary of the issue"
                    value={ticketForm.subject}
                    onChange={(e) => setTicketForm({ ...ticketForm, subject: e.target.value })}
                  />
                </label>
                <label className="form-field">
                  <span>Description *</span>
                  <textarea
                    rows={4}
                    required
                    minLength={2}
                    placeholder="Provide context for the support team..."
                    value={ticketForm.description}
                    onChange={(e) => setTicketForm({ ...ticketForm, description: e.target.value })}
                  />
                </label>
              </div>
              <div className="modal-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setTicketApp(null)}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={submitting}>
                  {submitting ? 'Submitting...' : 'Submit Ticket'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Subtle Toast */}
      {toast && <div className="toast-banner">{toast}</div>}
    </div>
  );
}
