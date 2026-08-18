/* =====================================================================
   search.js - Geolocation, restaurant filtering and sort
   ===================================================================== */

let userLat = null;
let userLng = null;

// ─── Get User Location ─────────────────────────────────────────────────────
function getUserLocation(callback) {
  const btn = document.getElementById('btn-detect-location');
  if (btn) {
    btn.innerHTML = '<span class="spinner-foodie" style="border-top-color:var(--primary);border-color:hsla(22,100%,50%,.2) hsla(22,100%,50%,.2) hsla(22,100%,50%,.2) var(--primary);"></span> Detecting...';
    btn.disabled = true;
  }

  if (!navigator.geolocation) {
    showToast('Geolocation not supported by your browser.', 'error');
    if (btn) { btn.innerHTML = '📍 Use My Location'; btn.disabled = false; }
    return;
  }

  navigator.geolocation.getCurrentPosition(
    pos => {
      userLat = pos.coords.latitude;
      userLng = pos.coords.longitude;
      if (btn) {
        btn.innerHTML = '✓ Location Set';
        btn.style.background = 'var(--secondary-light)';
        btn.style.color = 'var(--secondary)';
      }
      showToast('Location detected!', 'success');
      if (callback) callback(userLat, userLng);
    },
    err => {
      showToast('Could not get location. Please search by city name.', 'warning');
      if (btn) { btn.innerHTML = '📍 Use My Location'; btn.disabled = false; btn.style = ''; }
    },
    { timeout: 8000, maximumAge: 300000 }
  );
}

// ─── Build search URL with all params ─────────────────────────────────────
function buildSearchUrl(extraParams = {}) {
  const params = new URLSearchParams(window.location.search);
  Object.entries(extraParams).forEach(([k, v]) => {
    if (v !== null && v !== undefined && v !== '') params.set(k, v);
    else params.delete(k);
  });
  if (userLat) params.set('lat', userLat);
  if (userLng) params.set('lng', userLng);
  return '/restaurants?' + params.toString();
}

// ─── Init search page ──────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const params = new URLSearchParams(window.location.search);
  userLat = params.get('lat') ? parseFloat(params.get('lat')) : null;
  userLng = params.get('lng') ? parseFloat(params.get('lng')) : null;

  // Location detect button
  const locBtn = document.getElementById('btn-detect-location');
  if (locBtn) {
    if (userLat) {
      locBtn.innerHTML = '✓ Location Set';
      locBtn.style.background = 'var(--secondary-light)';
      locBtn.style.color = 'var(--secondary)';
    }
    locBtn.addEventListener('click', () => {
      getUserLocation((lat, lng) => {
        window.location.href = buildSearchUrl({ lat, lng, sort: 'distance' });
      });
    });
  }

  // Search form
  const searchForm = document.getElementById('search-form');
  if (searchForm) {
    searchForm.addEventListener('submit', e => {
      e.preventDefault();
      const q = document.getElementById('search-input')?.value || '';
      window.location.href = buildSearchUrl({ q });
    });
  }

  // Sort dropdown
  const sortSel = document.getElementById('sort-select');
  if (sortSel) {
    sortSel.addEventListener('change', () => {
      window.location.href = buildSearchUrl({ sort: sortSel.value });
    });
  }

  // Hero search form (home page)
  const heroForm = document.getElementById('hero-search-form');
  if (heroForm) {
    heroForm.addEventListener('submit', e => {
      e.preventDefault();
      const q = document.getElementById('hero-search-input')?.value || '';
      let url = '/restaurants';
      const p = new URLSearchParams();
      if (q) p.set('q', q);
      if (userLat) p.set('lat', userLat);
      if (userLng) p.set('lng', userLng);
      if (userLat) p.set('sort', 'distance');
      window.location.href = url + (p.toString() ? '?' + p.toString() : '');
    });

    const heroLocBtn = document.getElementById('hero-locate-btn');
    if (heroLocBtn) {
      heroLocBtn.addEventListener('click', () => {
        getUserLocation((lat, lng) => {
          showToast(`Location set! Searching nearby restaurants...`, 'success');
          setTimeout(() => {
            window.location.href = `/restaurants?lat=${lat}&lng=${lng}&sort=distance`;
          }, 800);
        });
      });
    }
  }

  // Menu category sticky nav highlight on scroll
  const menuSections = document.querySelectorAll('.menu-section');
  const menuNavLinks = document.querySelectorAll('.menu-sticky-nav .nav-link');
  if (menuSections.length && menuNavLinks.length) {
    const scrollSpy = () => {
      let current = '';
      menuSections.forEach(sec => {
        if (window.scrollY >= sec.offsetTop - 130) current = sec.id;
      });
      menuNavLinks.forEach(link => {
        link.classList.toggle('active', link.getAttribute('href') === '#' + current);
      });
    };
    window.addEventListener('scroll', scrollSpy, { passive: true });
  }
});
