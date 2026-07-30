import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export function getInitials(name = "") {
  return name.split(" ").map((n) => n[0]).join("").toUpperCase().slice(0, 2);
}

export function getDifficultyColor(difficulty = "") {
  switch (difficulty.toLowerCase()) {
    case "beginner":     return "text-emerald-700 bg-emerald-50 border-emerald-200";
    case "intermediate": return "text-amber-700 bg-amber-50 border-amber-200";
    case "advanced":     return "text-rose-700 bg-rose-50 border-rose-200";
    default:             return "text-slate-700 bg-slate-50 border-slate-200";
  }
}

export function getResourceTypeIcon(type = "") {
  switch (type.toLowerCase()) {
    case "documentation": return "📄";
    case "course":        return "🎓";
    case "youtube":       return "▶️";
    case "practice":      return "💻";
    case "article":       return "📝";
    default:              return "🔗";
  }
}

export function getMatchColor(pct) {
  if (pct >= 80) return "#10b981";
  if (pct >= 60) return "#f59e0b";
  if (pct >= 40) return "#f97316";
  return "#ef4444";
}

export function getMatchLabel(pct) {
  if (pct >= 80) return "Excellent Match";
  if (pct >= 60) return "Good Match";
  if (pct >= 40) return "Fair Match";
  return "Low Match";
}

export function parseSkillsInput(input = "") {
  return input.split(/[,\n]+/).map((s) => s.trim()).filter(Boolean);
}

export function formatSalary(salary) {
  if (!salary || salary === "N/A") return "Salary not disclosed";
  return salary;
}

export function truncate(str, length) {
  return str.length > length ? str.slice(0, length) + "…" : str;
}

export function getErrorMessage(error) {
  if (error?.response?.data?.detail) return error.response.data.detail;
  if (error?.response?.data?.message) return error.response.data.message;
  if (error?.message) return error.message;
  return "An unexpected error occurred";
}
