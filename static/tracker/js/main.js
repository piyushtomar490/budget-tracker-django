/* Budget Tracker — Main JS */

document.addEventListener('DOMContentLoaded', function () {

  // ── Sidebar Toggle ──────────────────────────────────────
  const sidebar   = document.getElementById('sidebar');
  const mainWrap  = document.getElementById('mainWrapper');
  const toggleBtn = document.getElementById('sidebarToggle');

  // Create overlay element for mobile
  const overlay = document.createElement('div');
  overlay.className = 'sidebar-overlay';
  overlay.id = 'sidebarOverlay';
  document.body.appendChild(overlay);

  function isMobile() { return window.innerWidth <= 768; }

  if (toggleBtn) {
    toggleBtn.addEventListener('click', function () {
      if (isMobile()) {
        sidebar.classList.toggle('mobile-open');
        overlay.classList.toggle('active');
      } else {
        sidebar.classList.toggle('collapsed');
        mainWrap.classList.toggle('collapsed');
      }
    });
  }

  overlay.addEventListener('click', function () {
    sidebar.classList.remove('mobile-open');
    overlay.classList.remove('active');
  });

  // ── Auto-dismiss alerts after 4 seconds ─────────────────
  const alerts = document.querySelectorAll('.alert.fade.show');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // ── Active nav link highlight ───────────────────────────
  const currentPath = window.location.pathname;
  document.querySelectorAll('.sidebar-nav .nav-link').forEach(function (link) {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // ── Transaction type selector: hide the actual <select> ─
  const typeSelect = document.getElementById('id_type');
  if (typeSelect) {
    typeSelect.style.display = 'none';
  }

  // ── Filter form: auto-submit on select change ───────────
  const filterSelects = document.querySelectorAll('#filterForm select');
  filterSelects.forEach(function (sel) {
    sel.addEventListener('change', function () {
      document.getElementById('filterForm').submit();
    });
  });

  // ── Confirm delete ──────────────────────────────────────
  const deleteBtn = document.getElementById('confirmDeleteBtn');
  if (deleteBtn) {
    deleteBtn.addEventListener('click', function () {
      deleteBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Deleting...';
      deleteBtn.disabled = true;
    });
  }

  // ── Loading state on form submits ───────────────────────
  ['loginBtn','registerBtn','submitTransactionBtn','applyFilterBtn','generateReportBtn'].forEach(function (id) {
    const btn = document.getElementById(id);
    if (btn) {
      btn.closest('form').addEventListener('submit', function () {
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Please wait...';
        btn.disabled = true;
      });
    }
  });

  // ── Tooltip init ─────────────────────────────────────────
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });
});
