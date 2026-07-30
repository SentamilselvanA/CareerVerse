import { AlertCircle, SearchX, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/Button";

export function EmptyState({
  title = "Nothing here yet",
  description,
  action,
  actionLabel = "Get Started",
  icon: Icon = SearchX,
}) {
  return (
    <div className="flex flex-col items-center justify-center py-20 px-4 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-border-light mb-5">
        <Icon className="h-7 w-7 text-muted-light" />
      </div>
      <h3 className="text-lg font-bold text-dark mb-1.5">{title}</h3>
      {description && (
        <p className="text-sm text-muted max-w-sm mb-6 leading-relaxed">{description}</p>
      )}
      {action && (
        <Button onClick={action} variant="gradient" size="lg">
          <Sparkles className="h-4 w-4" />
          {actionLabel}
        </Button>
      )}
    </div>
  );
}

export function ErrorState({ title = "Something went wrong", description, onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 px-4 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-rose-50 mb-5">
        <AlertCircle className="h-7 w-7 text-danger" />
      </div>
      <h3 className="text-lg font-bold text-dark mb-1.5">{title}</h3>
      {description && (
        <p className="text-sm text-muted max-w-sm mb-6 leading-relaxed">{description}</p>
      )}
      {onRetry && (
        <Button onClick={onRetry} variant="outline" size="lg">
          Try Again
        </Button>
      )}
    </div>
  );
}
