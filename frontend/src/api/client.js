import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30_000,
  headers: { "Content-Type": "application/json" },
});

// ── Reviews ───────────────────────────────────────────────────────────────────

/**
 * Fetch paginated list of reviews.
 * @param {Object} params  - { page, per_page, status? }
 */
export const fetchReviews = (params = {}) =>
  api.get("/api/reviews", { params }).then((r) => r.data);

/**
 * Fetch a single review with its comments.
 * @param {number} id
 */
export const fetchReview = (id) =>
  api.get(`/api/reviews/${id}`).then((r) => r.data);

// ── Stats ─────────────────────────────────────────────────────────────────────

/** Fetch dashboard aggregate statistics. */
export const fetchStats = () =>
  api.get("/api/stats").then((r) => r.data);

// ── Health ────────────────────────────────────────────────────────────────────

export const fetchHealth = () =>
  api.get("/health").then((r) => r.data);

export default api;
