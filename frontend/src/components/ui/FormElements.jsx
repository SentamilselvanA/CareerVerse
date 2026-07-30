import { forwardRef } from "react";
import { cn } from "@/utils";

const Input = forwardRef(({ className, icon, ...props }, ref) => (
  <div className="relative">
    {icon && (
      <div className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-light pointer-events-none">
        {icon}
      </div>
    )}
    <input
      ref={ref}
      className={cn(
        "flex h-10 w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-dark",
        "placeholder:text-muted-light",
        "focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary",
        "disabled:opacity-50 disabled:bg-border-light",
        "transition-all duration-200",
        icon && "pl-10",
        className
      )}
      {...props}
    />
  </div>
));
Input.displayName = "Input";

const Label = forwardRef(({ className, ...props }, ref) => (
  <label ref={ref} className={cn("text-sm font-semibold text-dark leading-none", className)} {...props} />
));
Label.displayName = "Label";

const Textarea = forwardRef(({ className, ...props }, ref) => (
  <textarea
    ref={ref}
    className={cn(
      "flex min-h-[80px] w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-dark",
      "placeholder:text-muted-light",
      "focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary",
      "disabled:opacity-50 resize-none",
      "transition-all duration-200",
      className
    )}
    {...props}
  />
));
Textarea.displayName = "Textarea";

const Select = forwardRef(({ className, children, ...props }, ref) => (
  <select
    ref={ref}
    className={cn(
      "flex h-10 w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-dark",
      "focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary",
      "disabled:opacity-50",
      "transition-all duration-200",
      className
    )}
    {...props}
  >
    {children}
  </select>
));
Select.displayName = "Select";

function Badge({ children, className, variant = "default" }) {
  const variants = {
    default: "bg-primary-light text-primary border-primary/20",
    success: "bg-emerald-50 text-emerald-700 border-emerald-200",
    warning: "bg-amber-50 text-amber-700 border-amber-200",
    danger: "bg-rose-50 text-rose-700 border-rose-200",
    muted: "bg-slate-50 text-slate-600 border-slate-200",
    accent: "bg-cyan-50 text-cyan-700 border-cyan-200",
    secondary: "bg-pink-50 text-secondary border-pink-200",
    gradient: "gradient-primary text-white border-transparent",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium",
        variants[variant] ?? variants.default,
        className
      )}
    >
      {children}
    </span>
  );
}

export { Input, Label, Textarea, Select, Badge };
