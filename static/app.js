const API = '';
let token = localStorage.getItem('token');
let currentUser = null;
let searchState = {};

// ── API Helper ───────────────────────────────────────

async function api(path, opts = {}) {
    const headers = opts.headers || {};
    if (token) headers['Authorization'] = `Bearer ${token}`;
    if (opts.body && !(opts.body instanceof URLSearchParams)) {
        headers['Content-Type'] = 'application/json';
        opts.body = JSON.stringify(opts.body);
    }
    const res = await fetch(API + path, { ...opts, headers });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Something went wrong');
    return data;
}

// ── Toast ────────────────────────────────────────────

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const iconSvg = type === 'success'
        ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 12 2 2 4-4"/><circle cx="12" cy="12" r="10"/></svg>'
        : '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg>';

    toast.querySelector('.toast-icon').innerHTML = iconSvg;
    toast.querySelector('.toast-msg').textContent = message;
    toast.className = `toast ${type}`;
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => toast.classList.add('hidden'), 3500);
}

// ── Auth State ───────────────────────────────────────

function updateAuthUI() {
    const authSection = document.getElementById('auth-section');
    const dashboard = document.getElementById('dashboard');
    const navAuth = document.getElementById('nav-auth');

    if (token && currentUser) {
        authSection.classList.add('hidden');
        dashboard.classList.remove('hidden');
        navAuth.innerHTML = `
            <span>Hello, <strong>${currentUser.full_name}</strong></span>
            <button class="btn btn-nav" onclick="logout()">Sign Out</button>
        `;
        document.getElementById('welcome-name').textContent = currentUser.full_name.split(' ')[0];
        loadReservations();
    } else {
        authSection.classList.remove('hidden');
        dashboard.classList.add('hidden');
        navAuth.innerHTML = '';
    }
}

async function checkAuth() {
    if (!token) return updateAuthUI();
    try {
        currentUser = await api('/auth/me');
        updateAuthUI();
    } catch {
        token = null;
        localStorage.removeItem('token');
        updateAuthUI();
    }
}

function logout() {
    token = null;
    currentUser = null;
    localStorage.removeItem('token');
    updateAuthUI();
    showToast('Signed out successfully');
}

// ── Auth Tabs ────────────────────────────────────────

document.querySelectorAll('.auth-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.auth-form').forEach(f => f.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(`${tab.dataset.tab}-form`).classList.add('active');
    });
});

// ── Login ────────────────────────────────────────────

document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    const errEl = document.getElementById('login-error');
    errEl.textContent = '';
    btn.disabled = true;

    try {
        const body = new URLSearchParams({
            username: document.getElementById('login-email').value,
            password: document.getElementById('login-password').value,
        });
        const data = await api('/auth/login', { method: 'POST', body });
        token = data.access_token;
        localStorage.setItem('token', token);
        await checkAuth();
        showToast('Welcome back!');
    } catch (err) {
        errEl.textContent = err.message;
    } finally {
        btn.disabled = false;
    }
});

// ── Register ─────────────────────────────────────────

document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    const errEl = document.getElementById('reg-error');
    errEl.textContent = '';
    btn.disabled = true;

    try {
        await api('/auth/register', {
            method: 'POST',
            body: {
                full_name: document.getElementById('reg-name').value,
                email: document.getElementById('reg-email').value,
                password: document.getElementById('reg-password').value,
            },
        });
        showToast('Account created! Please sign in.');
        document.querySelector('[data-tab="login"]').click();
    } catch (err) {
        errEl.textContent = err.message;
    } finally {
        btn.disabled = false;
    }
});

// ── Search Tables ────────────────────────────────────

document.getElementById('search-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const date = document.getElementById('search-date').value;
    const start = document.getElementById('search-start').value;
    const end = document.getElementById('search-end').value;
    const party = document.getElementById('search-party').value;

    searchState = { date, start, end };

    const params = new URLSearchParams({
        restaurantId: 1,
        startTime: `${date}T${start}:00`,
        endTime: `${date}T${end}:00`,
    });
    if (party) params.set('partySize', party);

    const resultsDiv = document.getElementById('tables-results');
    try {
        const data = await api(`/tables/available?${params}`);
        if (data.tables.length === 0) {
            resultsDiv.innerHTML = `
                <div class="empty-state">
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><path d="M16 16s-1.5-2-4-2-4 2-4 2M9 9h.01M15 9h.01"/></svg>
                    <p>No tables available for this time slot.</p>
                </div>`;
            return;
        }
        resultsDiv.innerHTML = '<div class="tables-grid">' +
            data.tables.map(t => `
                <div class="table-card" onclick="selectTable(${t.id}, '${t.label}', ${t.capacity})">
                    <div class="table-icon">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>
                        </svg>
                    </div>
                    <div class="table-label">${t.label}</div>
                    <div class="table-capacity">Seats ${t.capacity}</div>
                </div>
            `).join('') + '</div>';
    } catch (err) {
        resultsDiv.innerHTML = `<p class="form-error">${err.message}</p>`;
    }
});

// ── Select Table & Booking ───────────────────────────

function selectTable(id, label, capacity) {
    document.getElementById('book-table-id').value = id;
    document.getElementById('book-table-info').innerHTML =
        `<strong>${label}</strong> (seats ${capacity})<br>${searchState.date} &middot; ${searchState.start} - ${searchState.end}`;
    document.getElementById('book-name').value = currentUser.full_name;
    document.getElementById('book-email').value = currentUser.email;
    document.getElementById('booking-modal').classList.remove('hidden');
}

function hideBooking() {
    document.getElementById('booking-modal').classList.add('hidden');
}

document.querySelector('.modal-backdrop')?.addEventListener('click', hideBooking);

document.getElementById('booking-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    btn.disabled = true;

    try {
        await api('/reservations', {
            method: 'POST',
            body: {
                table_id: parseInt(document.getElementById('book-table-id').value),
                guest_name: document.getElementById('book-name').value,
                guest_email: document.getElementById('book-email').value,
                date: searchState.date,
                start_time: `${searchState.date}T${searchState.start}:00`,
                end_time: `${searchState.date}T${searchState.end}:00`,
            },
        });
        showToast('Reservation confirmed!');
        hideBooking();
        document.getElementById('tables-results').innerHTML = '';
        loadReservations();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btn.disabled = false;
    }
});

// ── My Reservations ──────────────────────────────────

async function loadReservations() {
    const listDiv = document.getElementById('reservations-list');
    try {
        const data = await api('/reservations/my');

        // Update stats
        const active = data.reservations.filter(r => r.status === 'confirmed').length;
        document.getElementById('stat-active').textContent = active;
        document.getElementById('stat-total').textContent = data.reservations.length;

        if (data.reservations.length === 0) {
            listDiv.innerHTML = `
                <div class="empty-state">
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>
                    <p>No reservations yet. Search for a table to get started!</p>
                </div>`;
            return;
        }

        listDiv.innerHTML = data.reservations.map(r => {
            const iconSvg = r.status === 'confirmed'
                ? '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 12 2 2 4-4"/><circle cx="12" cy="12" r="10"/></svg>'
                : '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg>';

            return `
                <div class="reservation-item">
                    <div class="res-icon ${r.status}">${iconSvg}</div>
                    <div class="res-details">
                        <div class="res-guest">${r.guest_name}</div>
                        <div class="res-meta">
                            <span>${r.date}</span>
                            <span class="divider"></span>
                            <span>${r.start_time.slice(11, 16)} - ${r.end_time.slice(11, 16)}</span>
                            <span class="divider"></span>
                            <span class="status-badge ${r.status}">${r.status}</span>
                        </div>
                    </div>
                    ${r.status === 'confirmed' ? `
                        <button class="btn btn-danger-outline btn-small" onclick="cancelRes(${r.id})">Cancel</button>
                    ` : ''}
                </div>`;
        }).join('');
    } catch (err) {
        listDiv.innerHTML = `<p class="form-error">${err.message}</p>`;
    }
}

async function cancelRes(id) {
    if (!confirm('Cancel this reservation?')) return;
    try {
        await api(`/reservations/${id}`, { method: 'DELETE' });
        showToast('Reservation cancelled');
        loadReservations();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// ── Init ─────────────────────────────────────────────

const today = new Date().toISOString().split('T')[0];
document.getElementById('search-date').value = today;
document.getElementById('search-date').min = today;

checkAuth();
