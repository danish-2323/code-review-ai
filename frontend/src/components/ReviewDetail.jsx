import { useState, useEffect } from "react";
import { fetchReview } from "../api/client";
import { formatDistanceToNow } from "date-fns";
import {
  ArrowLeft, ExternalLink, AlertCircle, AlertTriangle,
  Lightbulb, Bug, Shield, Zap, FileCode,
} from "lucide-react";

const SEVERITY = {
  critical:   { icon: AlertCircle,   color: "text-red-400",    border: "border-red-800",    bg: "bg-red-900/20"    },
  warning:    { icon: AlertTriangle, color: "text-yellow-400", border: "border-yellow-800", bg: "bg-yellow-900/20" },
  suggestion: { icon: Lightbulb,     color: "text-blue-400",   border: "border-blue-800",   bg: "bg-blue-900/20"   },
};

const AGENT = {
  bug:         { icon: Bug,      label: "Bug",         color: "text-red-400"     },
  security:    { icon: Shield,   label: "Security",    color: "text-orange-400"  },
  performance: { icon: Zap,      label: "Performance", color: "text-yellow-400"  },
};

function CommentCard({ comment }) {
  const sev   = SEVERITY[comment.severity]   ?? SEVERITY.suggestion;
  const agent = AGENT[comment.agent_type]    ?? AGENT.bug;
  const SevIcon   = sev.icon;
  const AgentIcon = agent.icon;

  return (
    <div className={`rounded-xl border ${sev.border} ${sev.bg} p-4`}>
      <div className="flex items-start gap-3">
        <SevIcon className={`mt-0.5 h-5 w-5 shrink-0 ${sev.color}`} />
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <span className="font-semibold text-white">{comment.title}</span>
            <span className={`flex items-center gap-1 rounded px-1.5 py-0.5 text-xs bg-gray-800 ${agent.color}`}>
              <AgentIcon className="h-3 w-3" />
              {agent.label}
            </span>
          </div>
          <div className="flex items-center gap-2 text-xs text-gray-500 mb-2">
            <FileCode className="h-3.5 w-3.5" />
            <code className="text-gray-400">{comment.file_path}</code>
            {comment.line_number && <span>line {comment.line_number}</span>}
          </div>
          <p className="text-sm text-gray-300">{comment.description}</p>
          {comment.code_suggestion && (
            <div className="mt-3">
              <p className="mb-1 text-xs font-medium text-gray-400">💡 Suggestion:</p>
              <pre className="overflow-x-auto rounded-lg bg-gray-950 px-4 py-3 text-xs text-gray-300 border border-gray-800">
                {comment.code_suggestion}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ReviewDetail({ reviewId, onBack }) {
  const [review, setReview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter]   = useState("all");

  useEffect(() => {
    fetchReview(reviewId)
      .then(setReview)
      .finally(() => setLoading(false));
  }, [reviewId]);

  const filtered = review?.comments?.filter(
    (c) => filter === "all" || c.severity === filter || c.agent_type === filter
  ) ?? [];

  return (
    <div className="min-h-screen bg-gray-950">
      <header className="border-b border-gray-800 bg-gray-900 px-6 py-4">
        <div className="mx-auto max-w-4xl flex items-center gap-4">
          <button
            onClick={onBack}
            className="flex items-center gap-2 rounded-lg bg-gray-800 px-3 py-2 text-sm text-gray-300 hover:bg-gray-700 transition"
          >
            <ArrowLeft className="h-4 w-4" /> Back
          </button>
          {review && (
            <div className="min-w-0">
              <h1 className="truncate font-semibold text-white">{review.pr_title}</h1>
              <p className="text-xs text-gray-500">
                {review.repo_owner}/{review.repo_name} · PR #{review.pr_number} ·{" "}
                {formatDistanceToNow(new Date(review.created_at), { addSuffix: true })}
              </p>
            </div>
          )}
          {review?.pr_url && (
            <a
              href={review.pr_url}
              target="_blank"
              rel="noopener noreferrer"
              className="ml-auto shrink-0 flex items-center gap-1.5 rounded-lg border border-gray-700 px-3 py-2 text-sm text-gray-300 hover:border-indigo-600 hover:text-indigo-400 transition"
            >
              <ExternalLink className="h-4 w-4" /> Open PR
            </a>
          )}
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-6 py-8">
        {loading && (
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="h-28 rounded-xl bg-gray-800 animate-pulse" />
            ))}
          </div>
        )}

        {!loading && review && (
          <>
            {/* Summary stats */}
            <div className="mb-6 grid grid-cols-3 gap-4">
              {[
                { label: "Critical", count: review.critical_count,   color: "text-red-400",    bg: "bg-red-900/20",    border: "border-red-800"    },
                { label: "Warnings", count: review.warning_count,    color: "text-yellow-400", bg: "bg-yellow-900/20", border: "border-yellow-800" },
                { label: "Suggestions", count: review.suggestion_count, color: "text-blue-400", bg: "bg-blue-900/20",  border: "border-blue-800"   },
              ].map(({ label, count, color, bg, border }) => (
                <div key={label} className={`rounded-xl border ${border} ${bg} px-4 py-3 text-center`}>
                  <p className={`text-2xl font-bold ${color}`}>{count}</p>
                  <p className="text-xs text-gray-400">{label}</p>
                </div>
              ))}
            </div>

            {/* Filter chips */}
            <div className="mb-4 flex flex-wrap gap-2">
              {["all", "critical", "warning", "suggestion", "bug", "security", "performance"].map((f) => (
                <button
                  key={f}
                  onClick={() => setFilter(f)}
                  className={`rounded-lg px-3 py-1 text-xs font-medium transition capitalize ${
                    filter === f
                      ? "bg-indigo-600 text-white"
                      : "bg-gray-800 text-gray-400 hover:bg-gray-700"
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>

            {/* Comments */}
            {filtered.length === 0 ? (
              <div className="rounded-xl border border-gray-800 bg-gray-900 px-6 py-12 text-center text-gray-500">
                No issues match this filter.
              </div>
            ) : (
              <div className="space-y-3">
                {filtered.map((c) => (
                  <CommentCard key={c.id} comment={c} />
                ))}
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
