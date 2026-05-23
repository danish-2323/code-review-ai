import { useState, useEffect, useCallback } from "react";
import { fetchReviews, fetchStats } from "./api/client";
import StatsBar from "./components/StatsBar";
import ReviewCard from "./components/ReviewCard";
import ReviewDetail from "./components/ReviewDetail";
import FilterBar from "./components/FilterBar";
import { Bot, RefreshCw } from "lucide-react";

const POLL_INTERVAL = 15_000; // ms

export default function App() {
  const [reviews, setReviews]         = useState([]);
  const [stats, setStats]             = useState(null);
  const [total, setTotal]             = useState(0);
  const [page, setPage]               = useState(1);
  const [pages, setPages]             = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [selectedId, setSelectedId]   = useState(null);
  const [loading, setLoading]         = useState(true);
  const [error, setError]             = useState(null);

  const load = useCallback(async () => {
    try {
      setError(null);
      const [reviewsData, statsData] = await Promise.all([
        fetchReviews({ page, per_page: 20, ...(statusFilter ? { status: statusFilter } : {}) }),
        fetchStats(),
      ]);
      setReviews(reviewsData.reviews);
      setTotal(reviewsData.total);
      setPages(reviewsData.pages);
      setStats(statsData);
    } catch (e) {
      setError("Failed to load data. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }, [page, statusFilter]);

  useEffect(() => {
    setLoading(true);
    load();
    const timer = setInterval(load, POLL_INTERVAL);
    return () => clearInterval(timer);
  }, [load]);

  if (selectedId) {
    return (
      <ReviewDetail
        reviewId={selectedId}
        onBack={() => setSelectedId(null)}
      />
    );
  }

  return (
    <div className="min-h-screen bg-gray-950">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900 px-6 py-4">
        <div className="mx-auto max-w-7xl flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Bot className="h-7 w-7 text-indigo-400" />
            <div>
              <h1 className="text-lg font-semibold text-white">AI Code Reviewer</h1>
              <p className="text-xs text-gray-400">Automated PR analysis · Bug · Security · Performance</p>
            </div>
          </div>
          <button
            onClick={load}
            className="flex items-center gap-2 rounded-lg bg-gray-800 px-3 py-2 text-sm text-gray-300 hover:bg-gray-700 transition"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8 space-y-8">
        {/* Stats bar */}
        {stats && <StatsBar stats={stats} />}

        {/* Filter bar */}
        <FilterBar
          statusFilter={statusFilter}
          onStatusChange={(s) => { setStatusFilter(s); setPage(1); }}
          total={total}
        />

        {/* Error */}
        {error && (
          <div className="rounded-lg border border-red-800 bg-red-900/20 px-4 py-3 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Loading skeleton */}
        {loading && (
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="h-24 rounded-xl bg-gray-800 animate-pulse" />
            ))}
          </div>
        )}

        {/* Review list */}
        {!loading && !error && reviews.length === 0 && (
          <div className="rounded-xl border border-gray-800 bg-gray-900 px-6 py-16 text-center">
            <Bot className="mx-auto mb-3 h-10 w-10 text-gray-600" />
            <p className="text-gray-400">No reviews yet. Open a Pull Request to trigger the first review.</p>
          </div>
        )}

        {!loading && reviews.map((r) => (
          <ReviewCard key={r.id} review={r} onClick={() => setSelectedId(r.id)} />
        ))}

        {/* Pagination */}
        {pages > 1 && (
          <div className="flex justify-center gap-2">
            {[...Array(pages)].map((_, i) => (
              <button
                key={i}
                onClick={() => setPage(i + 1)}
                className={`h-9 w-9 rounded-lg text-sm font-medium transition ${
                  page === i + 1
                    ? "bg-indigo-600 text-white"
                    : "bg-gray-800 text-gray-400 hover:bg-gray-700"
                }`}
              >
                {i + 1}
              </button>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
