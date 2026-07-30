import { cn } from "@/utils";

export function Progress({ value = 0, className, color, size = "md" }) {
  const heights = { sm: "h-1.5", md: "h-2.5", lg: "h-3.5" };
  return (
    <div className={cn("w-full rounded-full bg-border-light overflow-hidden", heights[size], className)}>
      <div
        className={cn(
          "h-full rounded-full transition-all duration-700 ease-out",
          !color && "gradient-primary"
        )}
        style={{
          width: `${Math.min(100, Math.max(0, value))}%`,
          ...(color ? { backgroundColor: color, backgroundImage: "none" } : {}),
        }}
      />
    </div>
  );
}

export function CircularProgress({ value = 0, size = 80, strokeWidth = 6, color, children }) {
  const r = (size - strokeWidth) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (Math.min(100, Math.max(0, value)) / 100) * circ;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#f1f5f9" strokeWidth={strokeWidth} />
        <circle
          cx={size / 2} cy={size / 2} r={r} fill="none"
          stroke={color || "url(#circularGradient)"}
          strokeWidth={strokeWidth}
          strokeDasharray={circ} strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: "stroke-dashoffset 0.8s cubic-bezier(0.4, 0, 0.2, 1)" }}
        />
        <defs>
          <linearGradient id="circularGradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#7c3aed" />
            <stop offset="100%" stopColor="#a78bfa" />
          </linearGradient>
        </defs>
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">{children}</div>
    </div>
  );
}
