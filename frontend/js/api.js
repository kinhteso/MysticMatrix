/**
 * api.js - API client cho Tư Vấn Tương Lai
 *
 * DEV mode  : chạy frontend ở port 5500 (npm run dev / python dev.py)
 *             → API trỏ đến http://localhost:8000/api
 * PROD mode : chạy qua Nginx (port 80) hoặc Vercel
 *             → API trỏ đến /api (same-origin)
 */
const _DEV_PORTS = [5500, 5501, 3000, 8080]; // live-server / http.server ports
const _isVercel  = location.hostname.endsWith('.vercel.app') || location.hostname === 'localhost' && false;
const API_BASE = _DEV_PORTS.includes(location.port * 1)
  ? 'http://localhost:8000/api'
  : '/api';

function getToken() {
  return localStorage.getItem('tvtl_token');
}

function setToken(token) {
  localStorage.setItem('tvtl_token', token);
}

function removeToken() {
  localStorage.removeItem('tvtl_token');
  localStorage.removeItem('tvtl_user');
}

function getUser() {
  try { return JSON.parse(localStorage.getItem('tvtl_user')); } catch { return null; }
}

function setUser(user) {
  localStorage.setItem('tvtl_user', JSON.stringify(user));
}

async function apiFetch(method, path, body = null, auth = true) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) {
    const token = getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;
    else { window.location.href = '/pages/login.html'; return; }
  }
  const res = await fetch(API_BASE + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401) {
    removeToken();
    window.location.href = '/pages/login.html';
    return;
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Lỗi ${res.status}`);
  }
  return data;
}

const api = {
  // Auth
  register: (data) => apiFetch('POST', '/auth/register', data, false),
  login:    (data) => apiFetch('POST', '/auth/login', data, false),
  me:       ()     => apiFetch('GET',  '/auth/me'),
  updateProfile: (data) => apiFetch('PUT', '/auth/profile', data),

  // Tarot
  tarotCards: ()      => apiFetch('GET',  '/tarot/cards', null, false),
  tarotDraw:  (data)  => apiFetch('POST', '/tarot/draw', data),
  tarotAI:    (id, q) => apiFetch('POST', `/tarot/ai-reading/${id}?extra_question=${encodeURIComponent(q||'')}`, null),

  // Astrology
  zodiacSigns:   ()      => apiFetch('GET',  '/astrology/signs', null, false),
  zodiacDetail:  (id)    => apiFetch('GET',  `/astrology/signs/${id}`, null, false),
  astrologyPredict: (d)  => apiFetch('POST', '/astrology/predict', d),

  // Numerology
  numerologyMeanings: () => apiFetch('GET',  '/numerology/meanings', null, false),
  numerologyCalc: (data) => apiFetch('POST', '/numerology/calculate', data),

  // Readings
  readingHistory: (page=1, type=null) => {
    let url = `/readings/history?page=${page}&page_size=10`;
    if (type) url += `&reading_type=${type}`;
    return apiFetch('GET', url);
  },
  readingDetail: (id) => apiFetch('GET', `/readings/history/${id}`),

  // Tokens
  tokenBalance:       () => apiFetch('GET', '/tokens/balance'),
  tokenTransactions:  (page=1) => apiFetch('GET', `/tokens/transactions?page=${page}`),

  // Admin
  adminStats:   ()         => apiFetch('GET',  '/admin/stats'),
  adminUsers:   (skip=0)   => apiFetch('GET',  `/admin/users?skip=${skip}&limit=50`),
  adminUpdateUser: (id, d) => apiFetch('PUT',  `/admin/users/${id}`, d),
  adminGrantTokens:(id, d) => apiFetch('POST', `/admin/users/${id}/tokens`, d),
  adminGetConfig:  ()      => apiFetch('GET',  '/admin/config'),
  adminSetConfig:  (k, v)  => apiFetch('PUT',  `/admin/config/${k}`, { value: v }),
};

// Helpers
function showAlert(containerId, msg, type = 'error') {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = `<div class="alert alert-${type}"><span>${type==='error'?'⚠️':type==='success'?'✅':'ℹ️'}</span>${msg}</div>`;
  setTimeout(() => { el.innerHTML = ''; }, 5000);
}

function requireAuth() {
  if (!getToken()) { window.location.href = '/pages/login.html'; return false; }
  return true;
}

function requireAdmin() {
  const user = getUser();
  if (!user || user.role !== 'admin') {
    window.location.href = '/pages/dashboard.html';
    return false;
  }
  return true;
}

function updateNavToken(balance) {
  const el = document.getElementById('navTokenBadge');
  if (el) el.textContent = `🪙 ${balance?.toLocaleString() ?? '...'}`;
}

async function loadUserToNav() {
  const tokenEl = document.getElementById('navTokenBadge');
  if (!tokenEl) return;
  try {
    const data = await api.tokenBalance();
    updateNavToken(data.token_balance);
  } catch {}
}

function createStars(count = 60) {
  const container = document.querySelector('.stars');
  if (!container) return;
  for (let i = 0; i < count; i++) {
    const star = document.createElement('div');
    star.className = 'star';
    star.style.cssText = `
      left:${Math.random()*100}%;
      top:${Math.random()*100}%;
      --dur:${2+Math.random()*4}s;
      animation-delay:${Math.random()*4}s;
      opacity:${0.2+Math.random()*0.6};
      width:${1+Math.random()*2}px;
      height:${1+Math.random()*2}px;
    `;
    container.appendChild(star);
  }
}
