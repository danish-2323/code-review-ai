import { formatDistanceToNow } from "date-fns";
import { ExternalLink, AlertCircle, AlertTriangle, Lightbulb, Clock, CheckCircle, XCircle, Loader } from "lucide-react";

const STATUS_CONFIG = {
  pending:    { icon: Clock,        color: "text-gray-400",   bg: "bg-gray-800" },
  processing: { icon: Loader,       color: "text-indigo-400", bg: "bg-indigo-900/30" },
  completed:  { icon: CheckCircle,  color: "text-emerald-400", bg: "bg-emerald-900/30" },
  failed:     { icon: XCircle,      color: "text-red-400",    bg: "bg-red-900/30" },
};

export default function ReviewCard({ review, onClick }) {
  const cfg = STATUS_CONFIG[review.status] ?? STATUS_CONFIG.pending;
  const StatusIcon = cfg.icon;

  return (
    <div
      onClick={onClick}
      className="group cursor-pointer rounded-xl border border-gray-800 bg-gray-900 px-5 py-4 hover:border-indigo-700 hover:bg-gray-800/80 transition"
    >
      <div className="flex items-start justify-between gap-4">
        {/* Left: title + meta */}
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className={`inline-flex items-center gap-1 rounded px-2 py-0.5 text-xs font-medium ${cfg.bg} ${cfg.color}`}>
              <StatusIcon className="h-3 w-3" />
              {review.status}
            </span>
            <span className="text-xs text-gray-500">#{review.pr_number}</span>
          </div>

          <h3 className="truncate font-medium text-white group-hover:text-indigo-300 transition">
            {review.pr_title}
          </h3>
          <p className="mt-0.5 text-xs text-gray-500">
            {review.repo_owner}/{review.repo_name} · by {review.pr_author} ·{" "}
            {formatDistanceToNow(new Date(review.created_at), { addSuffix: true })}
          </p>
        </div>

        {/* Right: issue counts + link */}
        <div className="flex shrink-0 items-center gap-3">
          {review.status === "completed" && (
            <div className="flex gap-2 text-xs">
              <span className="flex items-center gap-1 text-red-400">
                <AlertCircle className="h-3.5 w-3.5" />
                {review.critical_count}
              </span>
              <span className="flex items-center gap-1 text-yellow-400">
                <AlertTriangle className="h-3.5 w-3.5" />
                {review.warning_count}
              </span>
              <span className="flex items-center gap-1 text-blue-400">
                <Lightbulb className="h-3.5 w-3.5" />
                {review.suggestion_count}
              </span>
            </div>
          )}
          <a
            href={review.pr_url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={(e) => e.stopPropagation()}
            className="rounded p-1 text-gray-500 hover:text-indigo-400 transition"
          >
            <ExternalLink className="h-4 w-4" />
          </a>
        </div>
      </div>

      {/* Processing time */}
      {review.processing_time_seconds && (
        <p className="mt-2 text-xs text-gray-600">
          Reviewed in {review.processing_time_seconds.toFixed(1)}s via {review.ai_provider_used}
        </p>
      )}
    </div>
  );
}
