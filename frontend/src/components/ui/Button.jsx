import { forwardRef } from "react";
import { cva } from "class-variance-authority";
import { cn } from "@/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 cursor-pointer select-none active:scale-[0.97]",
  {
    variants: {
      variant: {
        default:
          "bg-primary text-white hover:bg-primary-hover shadow-soft hover:shadow-card-hover",
        secondary:
          "bg-secondary text-white hover:bg-secondary-hover shadow-soft",
        accent:
          "bg-accent text-white hover:bg-accent-hover shadow-soft",
        outline:
          "border border-border bg-surface text-dark hover:bg-primary-light hover:border-primary hover:text-primary",
        ghost:
          "text-muted hover:bg-border-light hover:text-dark",
        destructive:
          "bg-danger text-white hover:bg-red-700 shadow-soft",
        gradient:
          "gradient-primary text-white shadow-soft hover:shadow-glow hover:scale-[1.02]",
        "gradient-secondary":
          "gradient-secondary text-white shadow-soft hover:shadow-glow-secondary hover:scale-[1.02]",
      },
      size: {
        xs: "h-7 px-2.5 text-xs rounded-lg",
        sm: "h-9 px-3.5 text-sm",
        md: "h-10 px-5 text-sm",
        lg: "h-12 px-7 text-base",
        xl: "h-14 px-9 text-lg",
        icon: "h-9 w-9",
        "icon-sm": "h-8 w-8",
      },
    },
    defaultVariants: { variant: "default", size: "md" },
  }
);

const Button = forwardRef(({ className, variant, size, loading, children, disabled, ...props }, ref) => (
  <button
    ref={ref}
    className={cn(buttonVariants({ variant, size }), className)}
    disabled={disabled || loading}
    {...props}
  >
    {loading && (
      <svg className="h-4 w-4 animate-spin" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
      </svg>
    )}
    {children}
  </button>
));
Button.displayName = "Button";

export { Button, buttonVariants };
