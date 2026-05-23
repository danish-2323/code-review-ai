const STATUSES = [
  { value: "",           label: "All" },
  { value: "pending",    label: "Pending" },
  { value: "processing", label: "Processing" },
  { value: "completed",  label: "Completed" },
  { value: "failed",     label: "Failed" },
];

export default function FilterBar({ statusFilter, onStatusChange, total }) {
  return (
    <div className="flex items-center justify-between gap-4 flex-wrap">
      <div className="flex gap-2">
        {STATUSES.map((s) => (
          <button
            key={s.value}
            onClick={() => onStatusChange(s.value)}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              statusFilter === s.value
                ? "bg-indigo-600 text-white"
                : "bg-gray-800 text-gray-400 hover:bg-gray-700"
            }`}
          >
            {s.label}
          </button>
        ))}
      </div>
      <span className="text-sm text-gray-500">{total} review{total !== 1 ? "s" : ""}</span>
    </div>
  );
}
