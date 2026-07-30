import { X } from "lucide-react";
import { cn, getDifficultyColor } from "@/utils";

export function SkillTag({ skill, onRemove, className }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full bg-primary-light border border-primary/20",
        "px-2.5 py-0.5 text-xs font-semibold text-primary transition-all duration-150",
        onRemove && "pr-1",
        className
      )}
    >
      {skill}
      {onRemove && (
        <button
          onClick={() => onRemove(skill)}
          className="ml-0.5 flex h-4 w-4 items-center justify-center rounded-full hover:bg-primary/20 transition-colors"
        >
          <X className="h-3 w-3" />
        </button>
      )}
    </span>
  );
}

export function DifficultyBadge({ difficulty }) {
  const color = getDifficultyColor(difficulty);
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold",
        color
      )}
    >
      {difficulty}
    </span>
  );
}

export function SkillTagInput({ skills, onAdd, onRemove, placeholder = "Add skill, press Enter", className }) {
  const handleKeyDown = (e) => {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      const val = e.target.value.trim().replace(/,$/, "");
      if (val && !skills.includes(val)) {
        onAdd(val);
        e.target.value = "";
      }
    }
  };

  return (
    <div
      className={cn(
        "flex flex-wrap gap-1.5 min-h-[42px] w-full rounded-xl border border-border bg-surface",
        "px-3 py-2 focus-within:ring-2 focus-within:ring-primary focus-within:border-primary",
        "transition-all duration-200",
        className
      )}
    >
      {skills.map((s) => (
        <SkillTag key={s} skill={s} onRemove={onRemove} />
      ))}
      <input
        onKeyDown={handleKeyDown}
        placeholder={skills.length === 0 ? placeholder : ""}
        className="flex-1 min-w-[120px] text-sm outline-none bg-transparent text-dark placeholder:text-muted-light"
      />
    </div>
  );
}
