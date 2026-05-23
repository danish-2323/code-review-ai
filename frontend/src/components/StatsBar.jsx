import { AlertCircle, AlertTriangle, Lightbulb, GitPullRequest, Clock, Zap } from "lucide-react";

const Stat = ({ icon: Icon, label, value, color }) => (
  <div className="flex items-center gap-3 rounded-xl border border-gray-800 bg-gray-900 px-5 py-4">
    <div className={`rounded-lg p-2 ${color}`}>
      <Icon className="h-5 w-5" />
    </div>
    <div>
      <p className="text-2xl font-bold text-white">{value ?? "—"}</p>
      <p className="text-xs text-gray-400">{label}</p>
    </div>
  </div>
);

export default function StatsBar({ stats }) {
  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
      <Stat icon={GitPullRequest} label="Total Reviews"     value={stats.total_reviews}      color="bg-indigo-900/50 text-indigo-400" />
      <Stat icon={AlertCircle}   label="Critical Issues"   value={stats.critical_issues}    color="bg-red-900/50 text-red-400" />
      <Stat icon={AlertTriangle} label="Warnings"          value={stats.warning_issues}     color="bg-yellow-900/50 text-yellow-400" />
      <Stat icon={Lightbulb}     label="Suggestions"       value={stats.suggestion_issues}  color="bg-blue-900/50 text-blue-400" />
      <Stat icon={Clock}         label="Last 7 days"       value={stats.reviews_last_7_days} color="bg-purple-900/50 text-purple-400" />
      <Stat icon={Zap}           label="Avg Issues / PR"   value={stats.avg_issues_per_pr}  color="bg-emerald-900/50 text-emerald-400" />
    </div>
  );
}
