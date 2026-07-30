import { forwardRef } from "react";
import { cn } from "@/utils";

const cardVariants = {
  default: "bg-surface border border-border shadow-card",
  elevated: "bg-surface border border-border shadow-card hover:shadow-card-hover",
  glass: "glass-card",
  outline: "bg-surface border-2 border-primary/10 shadow-none hover:border-primary/30 hover:shadow-card",
  gradient: "gradient-primary text-white",
};

const Card = forwardRef(({ className, variant = "elevated", ...props }, ref) => (
  <div
    ref={ref}
    className={cn(
      "rounded-xl transition-all duration-300",
      cardVariants[variant] || cardVariants.default,
      className
    )}
    {...props}
  />
));
Card.displayName = "Card";

const CardHeader = forwardRef(({ className, ...props }, ref) => (
  <div ref={ref} className={cn("flex flex-col gap-1.5 p-6 pb-3", className)} {...props} />
));
CardHeader.displayName = "CardHeader";

const CardTitle = forwardRef(({ className, ...props }, ref) => (
  <h3 ref={ref} className={cn("font-bold text-dark leading-tight tracking-tight", className)} {...props} />
));
CardTitle.displayName = "CardTitle";

const CardDescription = forwardRef(({ className, ...props }, ref) => (
  <p ref={ref} className={cn("text-sm text-muted", className)} {...props} />
));
CardDescription.displayName = "CardDescription";

const CardContent = forwardRef(({ className, ...props }, ref) => (
  <div ref={ref} className={cn("p-6 pt-0", className)} {...props} />
));
CardContent.displayName = "CardContent";

const CardFooter = forwardRef(({ className, ...props }, ref) => (
  <div ref={ref} className={cn("flex items-center p-6 pt-0 gap-3", className)} {...props} />
));
CardFooter.displayName = "CardFooter";

export { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter };
