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
    toast.textContent = message;
    toast.className = `toast ${type}`;
    setTimeout(() => toast.classList.add('hidden'), 3000);
}

// ── Auth ─────────────────────────────────────────────

function updateAuthUI() {
    const authSection = document.getElementById('auth-section');
    const dashboard = document.getElementById('dashboard');
    const navAuth = document.getElementById('nav-auth');

    if (token && currentUser) {
        authSection.classList.add('hidden');
        dashboard.classList.remove('hidden');
        navAuth.innerHTML = `Welcome, <strong>${currentUser.full_name}</strong> <button class="btn btn-secondary btn-small" onclick="logout()">Logout</button>`;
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
}

// ── Tabs ─────────────────────────────────────────────

document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(`${tab.dataset.tab}-form`).classList.add('active');
    });
});

// ── Login ────────────────────────────────────────────

document.getElementById('login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const errEl = document.getElementById('login-error');
    errEl.textContent = '';
    try {
        const body = new URLSearchParams({
            username: document.getElementById('login-email').value,
            password: document.getElementById('login-password').value,
        });
        const data = await api('/auth/login', { method: 'POST', body });
        token = data.access_token;
        localStorage.setItem('token', token);
        await checkAuth();
        showToast('Logged in successfully');
    } catch (err) {
        errEl.textContent = err.message;
    }
});

// ── Register ─────────────────────────────────────────

document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const errEl = document.getElementById('reg-error');
    errEl.textContent = '';
    try {
        await api('/auth/register', {
            method: 'POST',
            body: {
                full_name: document.getElementById('reg-name').value,
                email: document.getElementById('reg-email').value,
                password: document.getElementById('reg-password').value,
            },
        });
        showToast('Account created! Please login.');
        document.querySelector('[data-tab="login"]').click();
    } catch (err) {
        errEl.textContent = err.message;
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
            resultsDiv.innerHTML = '<p class="empty-state">No tables available for this time slot.</p>';
            return;
        }
        resultsDiv.innerHTML = '<div class="tables-grid">' +
            data.tables.map(t => `
                <div class="table-card" onclick="selectTable(${t.id}, '${t.label}', ${t.capacity})">
                    <div class="table-label">${t.label}</div>
                    <div class="table-capacity">Seats ${t.capacity}</div>
                </div>
            `).join('') + '</div>';
    } catch (err) {
        resultsDiv.innerHTML = `<p class="error">${err.message}</p>`;
    }
});

// ── Select Table & Book ──────────────────────────────

function selectTable(id, label, capacity) {
    document.getElementById('book-table-id').value = id;
    document.getElementById('book-table-info').textContent = `${label} (seats ${capacity}) on ${searchState.date}, ${searchState.start} - ${searchState.end}`;
    document.getElementById('book-name').value = currentUser.full_name;
    document.getElementById('book-email').value = currentUser.email;
    document.getElementById('booking-section').classList.remove('hidden');
    document.getElementById('booking-section').scrollIntoView({ behavior: 'smooth' });
}

function hideBooking() {
    document.getElementById('booking-section').classList.add('hidden');
}

document.getElementById('booking-form').addEventListener('submit', async (e) => {
    e.preventDefault();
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
    }
});

// ── My Reservations ──────────────────────────────────

async function loadReservations() {
    const listDiv = document.getElementById('reservations-list');
    try {
        const data = await api('/reservations/my');
        if (data.reservations.length === 0) {
            listDiv.innerHTML = '<p class="empty-state">No reservations yet.</p>';
            return;
        }
        listDiv.innerHTML = data.reservations.map(r => `
            <div class="reservation-item">
                <div class="reservation-details">
                    <div class="res-guest">${r.guest_name}</div>
                    <div class="res-info">
                        ${r.date} | ${r.start_time.slice(11, 16)} - ${r.end_time.slice(11, 16)} |
                        <span class="status-${r.status}">${r.status}</span>
                    </div>
                </div>
                <div class="reservation-actions">
                    ${r.status === 'confirmed' ? `<button class="btn btn-danger btn-small" onclick="cancelRes(${r.id})">Cancel</button>` : ''}
                </div>
            </div>
        `).join('');
    } catch (err) {
        listDiv.innerHTML = `<p class="error">${err.message}</p>`;
    }
}

async function cancelRes(id) {
    if (!confirm('Are you sure you want to cancel this reservation?')) return;
    try {
        await api(`/reservations/${id}`, { method: 'DELETE' });
        showToast('Reservation cancelled');
        loadReservations();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// ── Init ─────────────────────────────────────────────

// Set default date to today
const today = new Date().toISOString().split('T')[0];
document.getElementById('search-date').value = today;
document.getElementById('search-date').min = today;

checkAuth();
