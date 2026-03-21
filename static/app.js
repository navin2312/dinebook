const API = '';
let token = localStorage.getItem('token');
let currentUser = null;
let wishlistIds = new Set();

// ── API Helper ───────────────────────────────────────

async function api(path, opts = {}) {
    const headers = opts.headers || {};
    if (token) headers['Authorization'] = `Bearer ${token}`;
    if (opts.body && !(opts.body instanceof URLSearchParams) && !(opts.body instanceof FormData)) {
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

// ── Loading Helper ───────────────────────────────────

function setLoading(btn, loading) {
    if (loading) {
        btn.dataset.origText = btn.innerHTML;
        btn.innerHTML = '<span class="spinner"></span> Loading...';
        btn.disabled = true;
    } else {
        btn.innerHTML = btn.dataset.origText || btn.innerHTML;
        btn.disabled = false;
    }
}

// ── Dark Mode ────────────────────────────────────────

function toggleTheme() {
    const html = document.documentElement;
    const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
}

(function initTheme() {
    const saved = localStorage.getItem('theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme', saved);
})();

// ── Auth State ───────────────────────────────────────

function updateAuthUI() {
    const authSection = document.getElementById('auth-section');
    const appContent = document.getElementById('app-content');
    const navAuth = document.getElementById('nav-auth');
    const navLinks = document.getElementById('nav-links');
    const mobileNav = document.getElementById('mobile-nav');

    if (token && currentUser) {
        authSection.classList.add('hidden');
        appContent.classList.remove('hidden');
        if (navLinks) navLinks.style.display = '';
        if (mobileNav) mobileNav.style.display = '';

        // Show admin links if admin
        document.querySelectorAll('.nav-admin-link, .mobile-admin-link').forEach(el => {
            el.style.display = currentUser.is_admin ? '' : 'none';
        });

        navAuth.innerHTML = `
            <span class="nav-user-name">Hi, <strong>${currentUser.full_name.split(' ')[0]}</strong></span>
            <button class="btn btn-nav" onclick="logout()">Sign Out</button>
        `;
        router();
    } else {
        authSection.classList.remove('hidden');
        appContent.classList.add('hidden');
        if (navLinks) navLinks.style.display = 'none';
        if (mobileNav) mobileNav.style.display = 'none';
        navAuth.innerHTML = '';
    }
}

async function checkAuth() {
    if (!token) return updateAuthUI();
    try {
        currentUser = await api('/auth/me');
        loadWishlist();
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
    wishlistIds.clear();
    updateAuthUI();
    showToast('Signed out successfully');
}

async function loadWishlist() {
    try {
        const data = await api('/wishlist');
        wishlistIds = new Set((data.restaurants || []).map(r => r.id));
    } catch { /* ignore */ }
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

    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { errEl.textContent = 'Please enter a valid email address.'; return; }
    if (password.length < 8) { errEl.textContent = 'Password must be at least 8 characters.'; return; }

    setLoading(btn, true);
    try {
        const body = new URLSearchParams({ username: email, password });
        const data = await api('/auth/login', { method: 'POST', body });
        token = data.access_token;
        localStorage.setItem('token', token);
        await checkAuth();
        showToast('Welcome back!');
    } catch (err) {
        errEl.textContent = err.message;
    } finally {
        setLoading(btn, false);
    }
});

// ── Register ─────────────────────────────────────────

document.getElementById('register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    const errEl = document.getElementById('reg-error');
    errEl.textContent = '';

    const name = document.getElementById('reg-name').value.trim();
    const email = document.getElementById('reg-email').value.trim();
    const password = document.getElementById('reg-password').value;
    if (name.length < 2) { errEl.textContent = 'Full name must be at least 2 characters.'; return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { errEl.textContent = 'Please enter a valid email address.'; return; }
    if (password.length < 8) { errEl.textContent = 'Password must be at least 8 characters.'; return; }

    setLoading(btn, true);
    try {
        await api('/auth/register', {
            method: 'POST',
            body: { full_name: name, email, password },
        });
        // Apply referral code if provided
        const refCode = document.getElementById('reg-referral').value.trim();
        if (refCode) {
            try { await api(`/referral/apply?code=${refCode}`, { method: 'POST' }); } catch {}
        }
        showToast('Account created! Please sign in.');
        document.querySelector('[data-tab="login"]').click();
    } catch (err) {
        errEl.textContent = err.message;
    } finally {
        setLoading(btn, false);
    }
});

// ══════════════════════════════════════════════════════
// ── SPA Router ───────────────────────────────────────
// ══════════════════════════════════════════════════════

function navigate(route) {
    window.location.hash = route;
}

function router() {
    if (!token || !currentUser) return;
    const hash = window.location.hash.replace('#', '');
    const appContent = document.getElementById('app-content');

    // Update active nav links (desktop + mobile)
    const routeBase = hash.startsWith('restaurant/') ? '' : hash.split('/')[0] || '';
    document.querySelectorAll('.nav-link, .mobile-nav-item').forEach(link => {
        link.classList.toggle('active', link.dataset.route === routeBase);
    });

    appContent.innerHTML = '';

    if (hash.startsWith('restaurant/')) {
        const id = parseInt(hash.split('/')[1]);
        renderRestaurantDetail(appContent, id);
    } else if (hash === 'my') {
        renderMyReservations(appContent);
    } else if (hash === 'profile') {
        renderProfile(appContent);
    } else if (hash.startsWith('admin')) {
        renderAdmin(appContent);
    } else {
        renderBrowse(appContent);
    }
}

window.addEventListener('hashchange', router);

// ══════════════════════════════════════════════════════
// ── Browse Page ──────────────────────────────────────
// ══════════════════════════════════════════════════════

let browseState = JSON.parse(sessionStorage.getItem('browseState') || 'null') || { q: '', cuisine: '', priceRange: '', minRating: '', sortBy: 'rating', city: '' };
function saveBrowseState() { sessionStorage.setItem('browseState', JSON.stringify(browseState)); }

const CUISINES = ['North Indian', 'South Indian', 'Chinese', 'Italian', 'Japanese', 'Continental', 'American', 'Mediterranean'];

async function renderBrowse(container) {
    // Load collections and cities in parallel
    let collections = [], cities = [];
    try {
        const [colData, cityData] = await Promise.all([
            api('/collections').catch(() => ({ collections: [] })),
            api('/cities').catch(() => ({ cities: [] })),
        ]);
        collections = colData.collections || [];
        cities = cityData.cities || [];
    } catch {}

    if (!browseState.city && currentUser?.default_city) {
        browseState.city = currentUser.default_city;
    }

    container.innerHTML = `
        <div class="browse-header page-enter">
            <div class="browse-header-inner">
                <div class="browse-header-text">
                    <h1>Discover Restaurants</h1>
                    <p>Find the best places to dine in your city</p>
                </div>
                <div class="city-selector">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>
                        <select id="city-select" onchange="browseState.city=this.value; loadRestaurants()">
                            <option value="">All Cities</option>
                            ${cities.map(c => `<option value="${c.name}" ${browseState.city === c.name ? 'selected' : ''}>${c.name}</option>`).join('')}
                        </select>
                    </div>
            </div>
        </div>

        ${collections.length > 0 ? `
        <div class="collections-section page-enter">
            <h2>Featured Collections</h2>
            <div class="collections-scroll">
                ${collections.map(c => `
                    <div class="collection-card" onclick="browseState.q=''; browseState.cuisine=''; loadRestaurants()">
                        <img src="${c.image_url}" alt="${c.name}" loading="lazy">
                        <div class="collection-card-overlay"></div>
                        <div class="collection-card-text">
                            <h4>${c.name}</h4>
                            <p>${c.description || ''}</p>
                        </div>
                    </div>
                `).join('')}
            </div>
        </div>
        ` : ''}

        <div class="search-bar page-enter">
            <div class="search-bar-inner">
                <div class="input-group">
                    <label>Search</label>
                    <input type="text" id="browse-q" placeholder="Restaurant name..." value="${browseState.q}">
                </div>
                <div class="input-group">
                    <label>Min Rating</label>
                    <select id="browse-rating">
                        <option value="">Any</option>
                        <option value="3" ${browseState.minRating === '3' ? 'selected' : ''}>3+ Stars</option>
                        <option value="3.5" ${browseState.minRating === '3.5' ? 'selected' : ''}>3.5+ Stars</option>
                        <option value="4" ${browseState.minRating === '4' ? 'selected' : ''}>4+ Stars</option>
                        <option value="4.5" ${browseState.minRating === '4.5' ? 'selected' : ''}>4.5+ Stars</option>
                    </select>
                </div>
                <div class="input-group">
                    <label>Price</label>
                    <select id="browse-price">
                        <option value="">Any</option>
                        <option value="1" ${browseState.priceRange === '1' ? 'selected' : ''}>$ Budget</option>
                        <option value="2" ${browseState.priceRange === '2' ? 'selected' : ''}>$$ Moderate</option>
                        <option value="3" ${browseState.priceRange === '3' ? 'selected' : ''}>$$$ Premium</option>
                        <option value="4" ${browseState.priceRange === '4' ? 'selected' : ''}>$$$$ Luxury</option>
                    </select>
                </div>
                <button class="btn btn-gold" onclick="applyFilters()">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
                    Search
                </button>
            </div>
        </div>

        <div class="filter-section">
            <div class="filter-chips" id="cuisine-chips">
                <button class="chip ${browseState.cuisine === '' ? 'active' : ''}" onclick="setCuisine('')">All</button>
                ${CUISINES.map(c => `<button class="chip ${browseState.cuisine === c ? 'active' : ''}" onclick="setCuisine('${c}')">${c}</button>`).join('')}
            </div>
        </div>

        <div class="sort-bar">
            <span class="result-count" id="result-count"></span>
            <select id="browse-sort" onchange="browseState.sortBy=this.value; loadRestaurants()">
                <option value="rating" ${browseState.sortBy === 'rating' ? 'selected' : ''}>Sort by Rating</option>
                <option value="price_asc" ${browseState.sortBy === 'price_asc' ? 'selected' : ''}>Price: Low to High</option>
                <option value="price_desc" ${browseState.sortBy === 'price_desc' ? 'selected' : ''}>Price: High to Low</option>
                <option value="discount" ${browseState.sortBy === 'discount' ? 'selected' : ''}>Best Discounts</option>
            </select>
        </div>

        <div class="restaurants-grid" id="restaurants-grid"></div>
    `;

    const qInput = document.getElementById('browse-q');
    let debounce;
    qInput.addEventListener('input', () => {
        clearTimeout(debounce);
        debounce = setTimeout(() => { browseState.q = qInput.value; loadRestaurants(); }, 350);
    });

    loadRestaurants();
}

function applyFilters() {
    browseState.q = document.getElementById('browse-q').value;
    browseState.minRating = document.getElementById('browse-rating').value;
    browseState.priceRange = document.getElementById('browse-price').value;
    loadRestaurants();
}

function setCuisine(cuisine) {
    browseState.cuisine = cuisine;
    document.querySelectorAll('#cuisine-chips .chip').forEach(c => {
        const chipCuisine = c.textContent === 'All' ? '' : c.textContent;
        c.classList.toggle('active', chipCuisine === cuisine);
    });
    loadRestaurants();
}

function isOpenNow(opening, closing) {
    const now = new Date();
    const h = now.getHours(), m = now.getMinutes();
    const current = h * 60 + m;
    const [oh, om] = opening.split(':').map(Number);
    const [ch, cm] = closing.split(':').map(Number);
    return current >= oh * 60 + om && current <= ch * 60 + cm;
}

async function loadRestaurants() {
    const grid = document.getElementById('restaurants-grid');
    if (!grid) return;

    grid.innerHTML = Array(6).fill(`
        <div class="skeleton-card">
            <div class="skeleton skeleton-image"></div>
            <div class="skeleton-body">
                <div class="skeleton skeleton-line" style="width:70%"></div>
                <div class="skeleton skeleton-line" style="width:40%"></div>
                <div class="skeleton skeleton-line" style="width:90%"></div>
            </div>
        </div>
    `).join('');

    saveBrowseState();
    const params = new URLSearchParams();
    if (browseState.q) params.set('q', browseState.q);
    if (browseState.cuisine) params.set('cuisine', browseState.cuisine);
    if (browseState.priceRange) params.set('priceRange', browseState.priceRange);
    if (browseState.minRating) params.set('minRating', browseState.minRating);
    if (browseState.city) params.set('city', browseState.city);
    params.set('sortBy', browseState.sortBy);

    try {
        const data = await api(`/restaurants?${params}`);
        const countEl = document.getElementById('result-count');
        if (countEl) countEl.innerHTML = `<strong>${data.total}</strong> restaurants found`;

        if (data.restaurants.length === 0) {
            grid.innerHTML = `<div class="empty-state" style="grid-column: 1/-1"><p>No restaurants found. Try adjusting your filters.</p></div>`;
            return;
        }

        grid.innerHTML = data.restaurants.map(r => {
            const priceSymbols = '$'.repeat(r.price_range);
            const priceDimmed = '$'.repeat(4 - r.price_range);
            const open = isOpenNow(r.opening_time, r.closing_time);
            const inWishlist = wishlistIds.has(r.id);
            return `
                <div class="restaurant-card page-enter" onclick="navigate('restaurant/${r.id}')">
                    <div class="card-image">
                        <img src="${r.image_url}" alt="${r.name}" loading="lazy">
                        ${r.discount_percent > 0 ? `<div class="discount-badge">${r.discount_percent}% OFF</div>` : ''}
                        <button class="wishlist-btn ${inWishlist ? 'active' : ''}" onclick="event.stopPropagation(); toggleWishlist(${r.id}, this)">
                            <svg viewBox="0 0 24 24" fill="${inWishlist ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
                        </button>
                    </div>
                    <div class="card-body">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start">
                            <h3>${r.name}</h3>
                            <span class="open-now-badge ${open ? 'open' : 'closed'}">${open ? 'Open' : 'Closed'}</span>
                        </div>
                        <div class="card-cuisine"><span class="cuisine-tag">${r.cuisine}</span></div>
                        <div class="card-rating">
                            <span class="rating-badge">
                                <svg viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                                ${r.rating}
                            </span>
                            <span class="rating-count">(${r.rating_count} reviews)</span>
                        </div>
                        <div class="card-meta">
                            <span class="card-price">${priceSymbols}<span class="dimmed">${priceDimmed}</span></span>
                            <span class="card-address">${r.address}</span>
                        </div>
                    </div>
                </div>
            `;
        }).join('');
    } catch (err) {
        grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1"><p>${err.message}</p></div>`;
    }
}

async function toggleWishlist(restaurantId, btn) {
    try {
        if (wishlistIds.has(restaurantId)) {
            await api(`/wishlist/${restaurantId}`, { method: 'DELETE' });
            wishlistIds.delete(restaurantId);
            btn.classList.remove('active');
            btn.querySelector('svg').setAttribute('fill', 'none');
            showToast('Removed from wishlist');
        } else {
            await api(`/wishlist/${restaurantId}`, { method: 'POST' });
            wishlistIds.add(restaurantId);
            btn.classList.add('active');
            btn.querySelector('svg').setAttribute('fill', 'currentColor');
            showToast('Added to wishlist');
        }
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// ══════════════════════════════════════════════════════
// ── Restaurant Detail Page ───────────────────────────
// ══════════════════════════════════════════════════════

let detailBookingState = {};

async function renderRestaurantDetail(container, id) {
    container.innerHTML = '<div style="padding:6rem 2rem;text-align:center;color:var(--text-muted)">Loading restaurant...</div>';

    try {
        const [data, menuData, shareData] = await Promise.all([
            api(`/restaurants/${id}`),
            api(`/restaurants/${id}/menu`).catch(() => ({ menu: {} })),
            api(`/restaurants/${id}/share`).catch(() => null),
        ]);

        const r = data.restaurant;
        const reviews = data.reviews;
        const reviewTotal = data.review_total;
        const photos = r.photos || [];
        const menuObj = menuData.menu || {};
        const menu = Object.entries(menuObj).map(([category, items]) => ({ category, items }));

        const priceSymbols = '$'.repeat(r.price_range);
        const today = new Date().toISOString().split('T')[0];
        const open = isOpenNow(r.opening_time, r.closing_time);
        const inWishlist = wishlistIds.has(r.id);

        detailBookingState = { restaurantId: id, restaurantName: r.name };

        container.innerHTML = `
            <div class="detail-hero page-enter">
                <img src="${r.image_url}" alt="${r.name}">
                <div class="detail-hero-overlay"></div>
                <button class="back-btn" onclick="navigate('')">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m15 18-6-6 6-6"/></svg>
                </button>
                <button class="wishlist-btn ${inWishlist ? 'active' : ''}" style="top:1.2rem;right:1.2rem" onclick="toggleWishlist(${r.id}, this)">
                    <svg viewBox="0 0 24 24" fill="${inWishlist ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
                </button>
                <div class="detail-hero-content">
                    <div class="detail-hero-inner">
                        <div class="detail-cuisine-tags">
                            <span class="detail-cuisine-tag">${r.cuisine}</span>
                            ${r.discount_percent > 0 ? `<span class="detail-cuisine-tag" style="background:rgba(230,126,34,0.3);border-color:rgba(230,126,34,0.5);color:#ffd9b3">${r.discount_percent}% OFF</span>` : ''}
                            <span class="detail-cuisine-tag open-now-badge ${open ? 'open' : 'closed'}" style="background:${open ? 'rgba(46,204,113,0.2)' : 'rgba(231,76,60,0.2)'};border-color:${open ? 'rgba(46,204,113,0.4)' : 'rgba(231,76,60,0.4)'}">${open ? 'Open Now' : 'Closed'}</span>
                        </div>
                        <h1>${r.name}</h1>
                        <div class="detail-rating-row">
                            <span class="rating-badge">
                                <svg viewBox="0 0 24 24" style="width:14px;height:14px;fill:white;stroke:none"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                                ${r.rating}
                            </span>
                            <span class="rating-count">${r.rating_count} reviews</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="detail-body">
                <div class="detail-main">
                    <div class="info-bar">
                        <div class="info-item">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>
                            <span><strong>${r.opening_time}</strong> - <strong>${r.closing_time}</strong></span>
                        </div>
                        <div class="info-item">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>
                            <span>${r.address}, ${r.city}</span>
                        </div>
                        <div class="info-item">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>
                            <span><strong>${priceSymbols}</strong> Price Range</span>
                        </div>
                    </div>

                    ${r.description ? `<p style="color:var(--text-muted);font-size:0.92rem;line-height:1.6;margin-bottom:1.5rem">${r.description}</p>` : ''}

                    <!-- Share Row -->
                    <div class="share-row">
                        <button class="share-btn" onclick="shareRestaurant(${r.id}, '${r.name.replace(/'/g, "\\'")}')">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.59 13.51 6.83 3.98M15.41 6.51l-6.82 3.98"/></svg>
                            Share
                        </button>
                        ${shareData ? `
                            <a class="share-btn" href="${shareData.whatsapp}" target="_blank">WhatsApp</a>
                            <a class="share-btn" href="${shareData.twitter}" target="_blank">Twitter</a>
                        ` : ''}
                    </div>

                    <!-- Photo Gallery -->
                    ${photos.length > 0 ? `
                        <div class="photo-gallery">
                            ${photos.map(p => `<img src="${p.image_url}" alt="${p.caption || ''}" title="${p.caption || ''}" loading="lazy">`).join('')}
                        </div>
                    ` : ''}

                    <!-- Menu Section -->
                    ${menu.length > 0 ? `
                        <div class="menu-section">
                            <h3>Menu</h3>
                            ${menu.map(cat => `
                                <div class="menu-category">
                                    <h4>${cat.category}</h4>
                                    ${cat.items.map(item => `
                                        <div class="menu-item">
                                            <div class="menu-item-info">
                                                <h5>
                                                    <span class="${item.is_vegetarian ? 'veg-badge' : 'non-veg-badge'}"></span>
                                                    ${item.name}
                                                </h5>
                                                ${item.description ? `<p>${item.description}</p>` : ''}
                                            </div>
                                            <span class="menu-item-price">&#8377;${item.price}</span>
                                        </div>
                                    `).join('')}
                                </div>
                            `).join('')}
                        </div>
                    ` : ''}

                    <!-- Reviews Section -->
                    <div class="reviews-section">
                        <h3>
                            Reviews (${reviewTotal})
                            <button class="btn btn-outline-gold btn-small" onclick="showReviewModal(${id})">Write a Review</button>
                        </h3>
                        <div class="review-sort">
                            <select onchange="loadSortedReviews(${id}, this.value)">
                                <option value="newest">Newest First</option>
                                <option value="highest">Highest Rated</option>
                                <option value="lowest">Lowest Rated</option>
                            </select>
                        </div>
                        <div id="reviews-list">
                            ${reviews.length === 0 ? '<p style="color:var(--text-muted);font-size:0.9rem">No reviews yet. Be the first to review!</p>' :
                            reviews.map(rv => renderReviewCard(rv)).join('')}
                        </div>
                        ${reviewTotal > 5 ? `<button class="btn btn-ghost btn-full" style="margin-top:0.5rem" onclick="loadAllReviews(${id})">Show All Reviews</button>` : ''}
                    </div>
                </div>

                <!-- Slot Picker -->
                <div class="slot-card">
                    <h3>Book a Table</h3>
                    <div class="slot-controls">
                        <div class="input-group">
                            <label>Date</label>
                            <input type="date" id="slot-date" value="${today}" min="${today}">
                        </div>
                        <div class="input-group">
                            <label>Party Size</label>
                            <input type="number" id="slot-party" value="2" min="1" max="20">
                        </div>
                    </div>
                    <button class="btn btn-gold btn-full" onclick="loadSlots(${id})">Check Availability</button>
                    <div id="slots-container"></div>
                </div>
            </div>
        `;

        loadSlots(id);
    } catch (err) {
        container.innerHTML = `<div class="empty-state" style="padding-top:8rem"><p>${err.message}</p><button class="btn btn-gold" style="margin-top:1rem" onclick="navigate('')">Back to Browse</button></div>`;
    }
}

function shareRestaurant(_id, name) {
    if (navigator.share) {
        navigator.share({ title: name, text: `Check out ${name} on DineBook!`, url: window.location.href });
    } else {
        navigator.clipboard.writeText(window.location.href).then(() => showToast('Link copied!'));
    }
}

function renderReviewCard(rv) {
    const stars = '&#9733;'.repeat(rv.rating) + '&#9734;'.repeat(5 - rv.rating);
    const date = new Date(rv.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
    return `
        <div class="review-card">
            <div class="review-header">
                <span class="review-user">${rv.user_name}</span>
                <span class="review-date">${date}</span>
            </div>
            <div class="review-stars">${stars}</div>
            ${rv.comment ? `<p class="review-comment">${rv.comment}</p>` : ''}
        </div>
    `;
}

async function loadSortedReviews(restaurantId, sortBy) {
    try {
        const data = await api(`/restaurants/${restaurantId}/reviews?limit=50&sortBy=${sortBy}`);
        const list = document.getElementById('reviews-list');
        if (list) list.innerHTML = data.reviews.map(rv => renderReviewCard(rv)).join('');
    } catch (err) { showToast(err.message, 'error'); }
}

async function loadAllReviews(restaurantId) {
    try {
        const data = await api(`/restaurants/${restaurantId}/reviews?limit=50`);
        const list = document.getElementById('reviews-list');
        if (list) list.innerHTML = data.reviews.map(rv => renderReviewCard(rv)).join('');
    } catch (err) { showToast(err.message, 'error'); }
}

async function loadSlots(restaurantId) {
    const slotsContainer = document.getElementById('slots-container');
    if (!slotsContainer) return;
    const date = document.getElementById('slot-date').value;
    const partySize = document.getElementById('slot-party').value;
    slotsContainer.innerHTML = '<div class="slots-empty">Loading slots...</div>';

    try {
        const data = await api(`/restaurants/${restaurantId}/available-slots?date=${date}&partySize=${partySize}`);
        if (data.slots.length === 0) {
            slotsContainer.innerHTML = '<div class="slots-empty">No slots available for this date.</div>';
            return;
        }
        slotsContainer.innerHTML = `
            <div class="slots-grid">
                ${data.slots.map(s => `
                    <div class="slot-pill ${s.available_tables === 0 ? 'unavailable' : ''}"
                         onclick="${s.available_tables > 0 ? `selectSlot(event, ${restaurantId}, '${date}', '${s.time}', ${partySize})` : ''}">
                        <div class="slot-time">${s.time}</div>
                        <div class="slot-avail">${s.available_tables > 0 ? s.available_tables + ' left' : 'Full'}</div>
                    </div>
                `).join('')}
            </div>
        `;
    } catch (err) {
        slotsContainer.innerHTML = `<div class="slots-empty" style="color:var(--red)">${err.message}</div>`;
    }
}

function selectSlot(e, restaurantId, date, time, partySize) {
    document.querySelectorAll('.slot-pill').forEach(p => p.classList.remove('selected'));
    e.currentTarget.classList.add('selected');
    detailBookingState = { ...detailBookingState, restaurantId, date, timeSlot: time, partySize };

    const info = document.getElementById('book-info');
    info.innerHTML = `<strong>${detailBookingState.restaurantName}</strong><br>${date} at <strong>${time}</strong> for <strong>${partySize} guest${partySize > 1 ? 's' : ''}</strong>`;
    document.getElementById('book-name').value = currentUser.full_name;
    document.getElementById('book-email').value = currentUser.email;
    document.getElementById('book-promo').value = '';
    const promoMsg = document.getElementById('promo-msg');
    promoMsg.textContent = '';
    promoMsg.className = 'promo-msg';
    detailBookingState.promoValidated = null;
    document.getElementById('booking-modal').classList.remove('hidden');
}

function hideBooking() {
    document.getElementById('booking-modal').classList.add('hidden');
}

// ── Promo Code Validation ────────────────────────────

async function validatePromo() {
    const code = document.getElementById('book-promo').value.trim();
    const msg = document.getElementById('promo-msg');
    if (!code) { msg.textContent = ''; msg.className = 'promo-msg'; return; }
    try {
        const data = await api('/promo/validate', { method: 'POST', body: { code } });
        msg.textContent = `${data.description} (${data.discount_type === 'percent' ? data.discount_value + '% off' : '₹' + data.discount_value + ' off'})`;
        msg.className = 'promo-msg success';
        detailBookingState.promoValidated = data;
    } catch (err) {
        msg.textContent = err.message;
        msg.className = 'promo-msg error';
        detailBookingState.promoValidated = null;
    }
}

// ── Booking Form ─────────────────────────────────────

document.getElementById('booking-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button[type="submit"]');
    setLoading(btn, true);

    try {
        await api(`/restaurants/${detailBookingState.restaurantId}/book`, {
            method: 'POST',
            body: {
                date: detailBookingState.date,
                time_slot: detailBookingState.timeSlot,
                party_size: parseInt(detailBookingState.partySize),
                guest_name: document.getElementById('book-name').value,
                guest_email: document.getElementById('book-email').value,
            },
        });
        showToast('Reservation confirmed! Check My Reservations.');
        hideBooking();
        fireConfetti();
        loadSlots(detailBookingState.restaurantId);
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        setLoading(btn, false);
    }
});

// ── Review Modal ─────────────────────────────────────

function showReviewModal(restaurantId) {
    document.getElementById('review-restaurant-id').value = restaurantId;
    document.getElementById('review-rating').value = 0;
    document.getElementById('review-comment').value = '';
    document.querySelectorAll('.star-btn').forEach(s => s.classList.remove('active'));
    document.getElementById('review-modal').classList.remove('hidden');
}

function hideReviewModal() {
    document.getElementById('review-modal').classList.add('hidden');
}

document.querySelectorAll('.star-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const val = parseInt(btn.dataset.value);
        document.getElementById('review-rating').value = val;
        document.querySelectorAll('.star-btn').forEach((s, i) => {
            s.classList.toggle('active', i < val);
        });
    });
});

document.getElementById('review-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const rating = parseInt(document.getElementById('review-rating').value);
    if (rating < 1) { showToast('Please select a rating', 'error'); return; }
    const btn = e.target.querySelector('button[type="submit"]');
    setLoading(btn, true);
    try {
        const restaurantId = parseInt(document.getElementById('review-restaurant-id').value);
        const result = await api('/reviews', {
            method: 'POST',
            body: {
                restaurant_id: restaurantId,
                rating: rating,
                comment: document.getElementById('review-comment').value || null,
            },
        });
        showToast('Review submitted!');
        hideReviewModal();
        const list = document.getElementById('reviews-list');
        if (list && result.review) {
            const card = document.createElement('div');
            card.innerHTML = renderReviewCard(result.review);
            list.prepend(card.firstElementChild);
        }
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        setLoading(btn, false);
    }
});

// ══════════════════════════════════════════════════════
// ── My Reservations Page ─────────────────────────────
// ══════════════════════════════════════════════════════

async function renderMyReservations(container) {
    container.innerHTML = `
        <div class="my-header page-enter">
            <div class="my-header-inner">
                <h1>My Reservations</h1>
                <p>Manage your upcoming and past bookings</p>
            </div>
        </div>
        <div class="reservations-container" id="res-container">
            <div class="empty-state"><p>Loading reservations...</p></div>
        </div>
    `;

    try {
        const data = await api('/reservations/my');
        const resContainer = document.getElementById('res-container');

        if (data.reservations.length === 0) {
            resContainer.innerHTML = `
                <div class="empty-state">
                    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>
                    <p>No reservations yet. Browse restaurants to make your first booking!</p>
                    <button class="btn btn-gold" style="margin-top:1rem" onclick="navigate('')">Browse Restaurants</button>
                </div>`;
            return;
        }

        const now = new Date();
        const upcoming = [], past = [];
        data.reservations.forEach(r => {
            const resDate = new Date(r.start_time);
            if (r.status === 'confirmed' && resDate > now) upcoming.push(r);
            else past.push(r);
        });

        let html = '';
        if (upcoming.length > 0) {
            html += `<h3 class="res-group-title">Upcoming <span class="count-badge">${upcoming.length}</span></h3>`;
            html += upcoming.map(r => renderResCard(r, true)).join('');
        }
        if (past.length > 0) {
            html += `<h3 class="res-group-title">Past & Cancelled <span class="count-badge">${past.length}</span></h3>`;
            html += past.map(r => renderResCard(r, false)).join('');
        }
        resContainer.innerHTML = html;
    } catch (err) {
        document.getElementById('res-container').innerHTML = `<div class="empty-state"><p style="color:var(--red)">${err.message}</p></div>`;
    }
}

function renderResCard(r, isUpcoming) {
    const date = new Date(r.start_time);
    const dateStr = date.toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' });
    const timeStr = `${r.start_time.slice(11, 16)} - ${r.end_time.slice(11, 16)}`;
    const imgUrl = r.restaurant_image_url || 'https://picsum.photos/seed/default/400/300';
    return `
        <div class="res-card page-enter">
            <div class="res-card-image">
                <img src="${imgUrl}" alt="${r.restaurant_name}" loading="lazy">
            </div>
            <div class="res-card-body">
                <h4>${r.restaurant_name || 'Restaurant'}</h4>
                <div class="res-card-meta">
                    <span>${dateStr}</span><span class="dot"></span>
                    <span>${timeStr}</span><span class="dot"></span>
                    <span>${r.table_label}</span>
                </div>
                <div class="res-card-meta">
                    <span>${r.guest_name}</span><span class="dot"></span>
                    <span class="status-badge ${r.status}">${r.status}</span>
                </div>
                <div class="res-card-actions">
                    ${isUpcoming ? `<button class="btn btn-danger-outline btn-small" onclick="cancelRes(${r.id})">Cancel</button>` : ''}
                    ${!isUpcoming && r.status !== 'cancelled' && r.restaurant_id ? `<button class="btn btn-outline-gold btn-small" onclick="navigate('restaurant/${r.restaurant_id}')">View Restaurant</button>` : ''}
                </div>
            </div>
        </div>
    `;
}

async function cancelRes(id) {
    if (!confirm('Cancel this reservation?')) return;
    try {
        await api(`/reservations/${id}`, { method: 'DELETE' });
        showToast('Reservation cancelled');
        renderMyReservations(document.getElementById('app-content'));
    } catch (err) { showToast(err.message, 'error'); }
}

// ══════════════════════════════════════════════════════
// ── Profile Page ─────────────────────────────────────
// ══════════════════════════════════════════════════════

async function renderProfile(container) {
    container.innerHTML = '<div style="padding:6rem 2rem;text-align:center;color:var(--text-muted)">Loading profile...</div>';

    try {
        const profile = await api('/profile');
        const initials = profile.full_name ? profile.full_name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) : '?';

        container.innerHTML = `
            <div class="browse-header page-enter">
                <div class="browse-header-inner">
                    <div class="browse-header-text">
                        <h1>My Profile</h1>
                        <p>Your account details and activity</p>
                    </div>
                </div>
            </div>
            <div class="profile-page page-enter">
                <div class="profile-header">
                    <div class="profile-avatar">
                        ${profile.avatar_url ? `<img src="${profile.avatar_url}" alt="">` : initials}
                    </div>
                    <div class="profile-info">
                        <h2>${profile.full_name}</h2>
                        <p>${profile.email}</p>
                        ${profile.bio ? `<p style="margin-top:0.3rem;font-style:italic">${profile.bio}</p>` : ''}
                    </div>
                </div>

                <div class="profile-stats">
                    <div class="profile-stat">
                        <div class="stat-value">${profile.loyalty.points_balance}</div>
                        <div class="stat-label">Loyalty Points</div>
                    </div>
                    <div class="profile-stat">
                        <div class="stat-value">${profile.loyalty.lifetime_points}</div>
                        <div class="stat-label">Lifetime Points</div>
                    </div>
                    <div class="profile-stat">
                        <div class="stat-value"><span class="loyalty-tier ${profile.loyalty.tier}">${profile.loyalty.tier}</span></div>
                        <div class="stat-label">Current Tier</div>
                    </div>
                </div>

                ${profile.badges && profile.badges.length > 0 ? `
                    <div class="profile-section">
                        <h3>My Badges</h3>
                        <div class="profile-badges">
                            ${profile.badges.map(b => `
                                <div class="badge-item">
                                    <span class="badge-icon">${getBadgeIcon(b.icon)}</span>
                                    <span>${b.name}</span>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : ''}

                ${profile.referral_code ? `
                    <div class="profile-section">
                        <h3>Referral Code</h3>
                        <p style="font-size:0.88rem;color:var(--text-muted);margin-bottom:0.8rem">Share your code and earn bonus loyalty points!</p>
                        <div class="referral-code">
                            <span id="ref-code">${profile.referral_code}</span>
                            <button class="btn btn-outline-gold btn-small" onclick="navigator.clipboard.writeText('${profile.referral_code}').then(()=>showToast('Copied!'))">Copy</button>
                        </div>
                    </div>
                ` : ''}

                <div class="profile-section">
                    <h3>Edit Profile</h3>
                    <form id="profile-edit-form">
                        <div class="input-group">
                            <label>Full Name</label>
                            <input type="text" id="edit-name" value="${profile.full_name || ''}">
                        </div>
                        <div class="input-group">
                            <label>Phone</label>
                            <input type="text" id="edit-phone" value="${profile.phone || ''}" placeholder="Phone number">
                        </div>
                        <div class="input-group">
                            <label>Bio</label>
                            <textarea id="edit-bio" rows="2" placeholder="Tell us about yourself">${profile.bio || ''}</textarea>
                        </div>
                        <button type="submit" class="btn btn-gold">Save Changes</button>
                    </form>
                </div>

                <div class="profile-section">
                    <h3>Change Password</h3>
                    <form id="password-form">
                        <div class="input-group">
                            <label>Current Password</label>
                            <input type="password" id="pw-old" required>
                        </div>
                        <div class="input-group">
                            <label>New Password</label>
                            <input type="password" id="pw-new" required minlength="6">
                        </div>
                        <button type="submit" class="btn btn-gold">Change Password</button>
                    </form>
                </div>

                <div class="profile-section">
                    <h3>My Reviews</h3>
                    <div id="my-reviews-list"><p style="color:var(--text-muted);font-size:0.88rem">Loading...</p></div>
                </div>
            </div>
        `;

        // Profile edit form
        document.getElementById('profile-edit-form').addEventListener('submit', async (ev) => {
            ev.preventDefault();
            try {
                const res = await api('/profile', {
                    method: 'PATCH',
                    body: {
                        full_name: document.getElementById('edit-name').value,
                        phone: document.getElementById('edit-phone').value || null,
                        bio: document.getElementById('edit-bio').value || null,
                    },
                });
                currentUser.full_name = res.user.full_name;
                showToast('Profile updated');
                updateAuthUI();
            } catch (err) { showToast(err.message, 'error'); }
        });

        // Password form
        document.getElementById('password-form').addEventListener('submit', async (ev) => {
            ev.preventDefault();
            try {
                await api('/profile/password', {
                    method: 'PUT',
                    body: {
                        old_password: document.getElementById('pw-old').value,
                        new_password: document.getElementById('pw-new').value,
                    },
                });
                showToast('Password changed');
                document.getElementById('pw-old').value = '';
                document.getElementById('pw-new').value = '';
            } catch (err) { showToast(err.message, 'error'); }
        });

        // Load user reviews
        try {
            const rvData = await api('/profile/reviews');
            const rvList = document.getElementById('my-reviews-list');
            if (rvData.reviews.length === 0) {
                rvList.innerHTML = '<p style="color:var(--text-muted);font-size:0.88rem">No reviews yet.</p>';
            } else {
                rvList.innerHTML = rvData.reviews.map(rv => {
                    const stars = '&#9733;'.repeat(rv.rating) + '&#9734;'.repeat(5 - rv.rating);
                    const date = new Date(rv.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
                    return `<div class="review-card">
                        <div class="review-header"><span class="review-stars">${stars}</span><span class="review-date">${date}</span></div>
                        ${rv.comment ? `<p class="review-comment">${rv.comment}</p>` : ''}
                    </div>`;
                }).join('');
            }
        } catch {}

    } catch (err) {
        container.innerHTML = `<div class="empty-state" style="padding-top:8rem"><p>${err.message}</p></div>`;
    }
}

function getBadgeIcon(icon) {
    const icons = {
        utensils: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2"><path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3m0 0v7"/></svg>',
        calendar: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
        award: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg>',
        pen: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2"><path d="M17 3a2.85 2.85 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>',
        star: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
        gem: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2"><path d="M6 3h12l4 6-10 13L2 9Z"/><path d="M11 3 8 9l4 13 4-13-3-6"/><path d="M2 9h20"/></svg>',
    };
    return icons[icon] || icons.star;
}

// ══════════════════════════════════════════════════════
// ── Admin Dashboard ──────────────────────────────────
// ══════════════════════════════════════════════════════

let adminTab = 'dashboard';

async function renderAdmin(container) {
    if (!currentUser?.is_admin) {
        container.innerHTML = '<div class="empty-state" style="padding-top:8rem"><p>Admin access required.</p><button class="btn btn-gold" style="margin-top:1rem" onclick="navigate(\'\')">Back to Browse</button></div>';
        return;
    }

    container.innerHTML = `
        <div class="browse-header page-enter">
            <div class="browse-header-inner">
                <div class="browse-header-text">
                    <h1>Admin Dashboard</h1>
                    <p>Manage your platform</p>
                </div>
            </div>
        </div>
        <div class="admin-page page-enter">
            <div class="admin-tabs">
                <button class="admin-tab ${adminTab === 'dashboard' ? 'active' : ''}" onclick="adminTab='dashboard'; renderAdminContent()">Overview</button>
                <button class="admin-tab ${adminTab === 'restaurants' ? 'active' : ''}" onclick="adminTab='restaurants'; renderAdminContent()">Restaurants</button>
                <button class="admin-tab ${adminTab === 'users' ? 'active' : ''}" onclick="adminTab='users'; renderAdminContent()">Users</button>
                <button class="admin-tab ${adminTab === 'promos' ? 'active' : ''}" onclick="adminTab='promos'; renderAdminContent()">Promos</button>
            </div>
            <div id="admin-content"><p style="text-align:center;color:var(--text-muted);padding:2rem">Loading...</p></div>
        </div>
    `;
    renderAdminContent();
}

async function renderAdminContent() {
    const el = document.getElementById('admin-content');
    if (!el) return;

    // Update tab active state
    document.querySelectorAll('.admin-tab').forEach((tab, i) => {
        const tabs = ['dashboard', 'restaurants', 'users', 'promos'];
        tab.classList.toggle('active', tabs[i] === adminTab);
    });

    el.innerHTML = '<p style="text-align:center;color:var(--text-muted);padding:2rem">Loading...</p>';

    try {
        if (adminTab === 'dashboard') {
            const data = await api('/admin/dashboard');
            el.innerHTML = `
                <div class="admin-stats">
                    <div class="admin-stat-card"><div class="stat-label">Total Users</div><div class="stat-value">${data.total_users}</div></div>
                    <div class="admin-stat-card"><div class="stat-label">Restaurants</div><div class="stat-value">${data.total_restaurants}</div></div>
                    <div class="admin-stat-card"><div class="stat-label">Reservations</div><div class="stat-value">${data.total_reservations}</div></div>
                    <div class="admin-stat-card"><div class="stat-label">Reviews</div><div class="stat-value">${data.total_reviews}</div></div>
                    <div class="admin-stat-card"><div class="stat-label">Confirmed</div><div class="stat-value" style="color:var(--green)">${data.confirmed_reservations}</div></div>
                    <div class="admin-stat-card"><div class="stat-label">Cancelled</div><div class="stat-value" style="color:var(--red)">${data.cancelled_reservations}</div></div>
                </div>
                <div class="admin-section">
                    <h3>Leaderboard - Top Reviewers</h3>
                    <div id="leaderboard-reviews">Loading...</div>
                </div>
            `;
            // Load leaderboard
            try {
                const lb = await api('/leaderboard');
                document.getElementById('leaderboard-reviews').innerHTML = renderLeaderboard(lb.top_reviewers);
            } catch { document.getElementById('leaderboard-reviews').innerHTML = '<p style="color:var(--text-muted)">No data</p>'; }

        } else if (adminTab === 'restaurants') {
            const data = await api('/admin/restaurants/');
            el.innerHTML = `
                <div class="admin-section">
                    <h3>All Restaurants</h3>
                    <table class="admin-table">
                        <thead><tr><th>ID</th><th>Name</th><th>Cuisine</th><th>City</th><th>Rating</th><th>Active</th><th>Discount</th></tr></thead>
                        <tbody>
                            ${data.restaurants.map(r => `
                                <tr>
                                    <td>${r.id}</td><td>${r.name}</td><td>${r.cuisine}</td><td>${r.city}</td>
                                    <td>${r.rating}</td><td>${r.is_active ? '✓' : '✗'}</td><td>${r.discount_percent}%</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        } else if (adminTab === 'users') {
            const data = await api('/admin/users/');
            el.innerHTML = `
                <div class="admin-section">
                    <h3>All Users</h3>
                    <table class="admin-table">
                        <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Admin</th><th>Joined</th><th>Actions</th></tr></thead>
                        <tbody>
                            ${data.users.map(u => `
                                <tr>
                                    <td>${u.id}</td><td>${u.full_name}</td><td>${u.email}</td>
                                    <td>${u.is_admin ? '✓ Admin' : '-'}</td>
                                    <td>${new Date(u.created_at).toLocaleDateString()}</td>
                                    <td><button class="btn btn-outline-gold btn-small" onclick="toggleAdmin(${u.id})">${u.is_admin ? 'Revoke' : 'Grant'} Admin</button></td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        } else if (adminTab === 'promos') {
            const data = await api('/admin/promos');
            el.innerHTML = `
                <div class="admin-section">
                    <h3>Promo Codes</h3>
                    <table class="admin-table">
                        <thead><tr><th>Code</th><th>Type</th><th>Value</th><th>Uses</th><th>Max</th></tr></thead>
                        <tbody>
                            ${data.promos.map(p => `
                                <tr>
                                    <td><strong>${p.code}</strong></td><td>${p.discount_type}</td>
                                    <td>${p.discount_type === 'percent' ? p.discount_value + '%' : '₹' + p.discount_value}</td>
                                    <td>${p.current_uses}</td><td>${p.max_uses || '∞'}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        }
    } catch (err) {
        el.innerHTML = `<div class="empty-state"><p style="color:var(--red)">${err.message}</p></div>`;
    }
}

function renderLeaderboard(list) {
    if (!list || list.length === 0) return '<p style="color:var(--text-muted)">No data yet.</p>';
    return `<ul class="leaderboard-list">${list.map((item, i) => {
        const rankClass = i === 0 ? 'gold' : i === 1 ? 'silver' : i === 2 ? 'bronze' : 'default';
        return `<li class="leaderboard-item">
            <span class="leaderboard-rank ${rankClass}">${i + 1}</span>
            <span class="leaderboard-name">${item.name}</span>
            <span class="leaderboard-score">${item.review_count} reviews</span>
        </li>`;
    }).join('')}</ul>`;
}

async function toggleAdmin(userId) {
    try {
        const data = await api(`/admin/users/${userId}/toggle-admin`, { method: 'PATCH' });
        showToast(data.message);
        renderAdminContent();
    } catch (err) { showToast(err.message, 'error'); }
}

// ══════════════════════════════════════════════════════
// ── Confetti ─────────────────────────────────────────
// ══════════════════════════════════════════════════════

function fireConfetti() {
    const canvas = document.getElementById('confetti-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    const particles = [];
    const colors = ['#d4a053', '#e8c88a', '#2ecc71', '#e74c3c', '#3498db', '#9b59b6', '#f39c12'];

    for (let i = 0; i < 120; i++) {
        particles.push({
            x: canvas.width / 2 + (Math.random() - 0.5) * 200,
            y: canvas.height / 2,
            vx: (Math.random() - 0.5) * 15,
            vy: Math.random() * -18 - 5,
            w: Math.random() * 8 + 4,
            h: Math.random() * 6 + 3,
            color: colors[Math.floor(Math.random() * colors.length)],
            rotation: Math.random() * 360,
            rotSpeed: (Math.random() - 0.5) * 15,
            gravity: 0.3,
            opacity: 1,
        });
    }

    let frame = 0;
    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        let alive = false;
        particles.forEach(p => {
            p.x += p.vx;
            p.vy += p.gravity;
            p.y += p.vy;
            p.rotation += p.rotSpeed;
            if (frame > 40) p.opacity -= 0.015;
            if (p.opacity <= 0) return;
            alive = true;
            ctx.save();
            ctx.translate(p.x, p.y);
            ctx.rotate(p.rotation * Math.PI / 180);
            ctx.globalAlpha = Math.max(0, p.opacity);
            ctx.fillStyle = p.color;
            ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
            ctx.restore();
        });
        frame++;
        if (alive && frame < 200) requestAnimationFrame(animate);
        else ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
    animate();
}

// ── Init ─────────────────────────────────────────────

checkAuth();
