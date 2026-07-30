import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { motion, AnimatePresence } from "framer-motion";
import {
  BookOpen, ChevronDown, CheckCircle, Clock, Lightbulb,
  ExternalLink, Sparkles, GraduationCap, Target, Trophy,
  ListChecks, Play,
} from "lucide-react";
import { useMutation } from "@tanstack/react-query";
import { useAuth } from "@/store/authContext";
import { learningService } from "@/services/learning";
import { Button } from "@/components/ui/Button";
import { Input, Label, Badge } from "@/components/ui/FormElements";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Progress } from "@/components/ui/Progress";
import { DifficultyBadge, SkillTagInput } from "@/components/common/Tags";
import { WeekCardSkeleton } from "@/components/common/Skeleton";
import { ErrorState } from "@/components/common/States";
import { getErrorMessage, getResourceTypeIcon } from "@/utils";

const schema = z.object({
  career_goal: z.string().min(3, "Career goal is required"),
});

function WeekCard({ module, index, completed, onToggle }) {
  const [open, setOpen] = useState(index === 0);

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.04, type: "spring", damping: 25, stiffness: 200 }}
    >
      <Card
        variant={completed ? "outline" : "elevated"}
        className={`overflow-hidden ${completed ? "border-success/20" : ""}`}
      >
        {/* Header */}
        <button
          onClick={() => setOpen((v) => !v)}
          className="flex w-full items-center gap-4 p-5 text-left hover:bg-primary-light/30 transition-colors"
        >
          <motion.div
            whileHover={{ scale: 1.1 }}
            className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-sm font-bold transition-all duration-300 ${
              completed
                ? "bg-success text-white shadow-soft"
                : "gradient-primary text-white shadow-soft"
            }`}
          >
            {completed ? <CheckCircle className="h-5 w-5" /> : module.week}
          </motion.div>

          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-bold text-dark text-sm">{module.skill}</span>
              <DifficultyBadge difficulty={module.difficulty} />
              <Badge variant="muted" className="text-[10px]">
                <Clock className="h-3 w-3 mr-1" />
                {module.estimated_hours}h
              </Badge>
            </div>
            <p className="text-xs text-muted mt-0.5 truncate">{module.objective}</p>
          </div>

          <motion.div
            animate={{ rotate: open ? 180 : 0 }}
            transition={{ duration: 0.2 }}
          >
            <ChevronDown className="h-5 w-5 text-muted-light shrink-0" />
          </motion.div>
        </button>

        <AnimatePresence>
          {open && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: "auto", opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.2 }}
              className="overflow-hidden"
            >
              <div className="px-5 pb-5 space-y-5 border-t border-border-light">
                {/* Topics */}
                <div className="pt-4">
                  <div className="flex items-center gap-1.5 mb-2.5">
                    <ListChecks className="h-3.5 w-3.5 text-primary" />
                    <p className="text-xs font-bold text-muted uppercase tracking-wider">
                      Topics
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {module.topics.map((t) => (
                      <span
                        key={t}
                        className="rounded-lg bg-primary-light/50 border border-primary/10 px-2.5 py-1 text-xs font-medium text-primary"
                      >
                        {t}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Resources */}
                {module.resources?.length > 0 && (
                  <div>
                    <div className="flex items-center gap-1.5 mb-2.5">
                      <BookOpen className="h-3.5 w-3.5 text-accent" />
                      <p className="text-xs font-bold text-muted uppercase tracking-wider">
                        Resources
                      </p>
                    </div>
                    <div className="space-y-1.5">
                      {module.resources.map((r, i) => (
                        <div
                          key={i}
                          className="flex items-center gap-2.5 rounded-lg bg-surface border border-border px-3 py-2 text-sm hover:border-primary/30 transition-colors"
                        >
                          <span className="text-base">{getResourceTypeIcon(r.type)}</span>
                          <span className="text-muted flex-1">{r.title}</span>
                          {r.url && (
                            <a
                              href={r.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-muted-light hover:text-primary transition-colors"
                            >
                              <ExternalLink className="h-3.5 w-3.5" />
                            </a>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Practice */}
                {module.practice?.length > 0 && (
                  <div>
                    <div className="flex items-center gap-1.5 mb-2.5">
                      <Play className="h-3.5 w-3.5 text-secondary" />
                      <p className="text-xs font-bold text-muted uppercase tracking-wider">
                        Practice
                      </p>
                    </div>
                    <ul className="space-y-1.5">
                      {module.practice.map((p, i) => (
                        <li
                          key={i}
                          className="flex items-start gap-2.5 text-sm text-muted bg-secondary/5 rounded-lg px-3 py-2"
                        >
                          <span className="text-secondary mt-0.5 font-bold">•</span>
                          {p}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Mini Project */}
                {module.mini_project && (
                  <div className="rounded-xl bg-gradient-to-br from-primary/5 to-secondary/5 border border-primary/10 p-4">
                    <div className="flex items-center gap-1.5 mb-1.5">
                      <Trophy className="h-4 w-4 text-secondary" />
                      <p className="text-xs font-bold text-primary uppercase tracking-wider">
                        Mini Project
                      </p>
                    </div>
                    <p className="text-sm text-dark font-medium">{module.mini_project}</p>
                  </div>
                )}

                {/* Motivational Tip */}
                {module.motivational_tip && (
                  <div className="flex items-start gap-2.5 rounded-xl bg-gradient-to-br from-secondary/5 to-danger/5 border border-secondary/10 p-4">
                    <Lightbulb className="h-5 w-5 text-secondary shrink-0 mt-0.5" />
                    <div>
                      <p className="text-xs font-bold text-secondary uppercase tracking-wider mb-0.5">
                        Tip
                      </p>
                      <p className="text-sm text-dark">{module.motivational_tip}</p>
                    </div>
                  </div>
                )}

                {/* Mark complete */}
                <Button
                  variant={completed ? "outline" : "gradient"}
                  size="sm"
                  onClick={() => onToggle(module.week)}
                  className="w-full"
                >
                  {completed ? "Mark Incomplete" : "Mark as Complete"}
                </Button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </Card>
    </motion.div>
  );
}

export function LearningPathPage() {
  const { user } = useAuth();
  const [currentSkills, setCurrentSkills] = useState(user?.skills ?? []);
  const [missingSkills, setMissingSkills] = useState([]);
  const [roadmap, setRoadmap] = useState(null);
  const [completedWeeks, setCompletedWeeks] = useState(new Set());
  const [error, setError] = useState("");
  const [loadingExisting, setLoadingExisting] = useState(true);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm({ resolver: zodResolver(schema) });

  useEffect(() => {
    if (!user?.id) return;
    learningService.getByUser(user.id).then((data) => {
      if (data) {
        setRoadmap(data);
        setValue("career_goal", data.career_goal);
      }
    }).finally(() => setLoadingExisting(false));
  }, [user?.id, setValue]);

  const mutation = useMutation({
    mutationFn: (data) =>
      learningService.generate({
        user_id: user?.id ?? 1,
        career_goal: data.career_goal,
        current_skills: currentSkills,
        missing_skills: missingSkills,
      }),
    onSuccess: (data) => {
      setRoadmap(data);
      setError("");
      setCompletedWeeks(new Set());
    },
    onError: (err) => setError(getErrorMessage(err)),
  });

  const progressMutation = useMutation({
    mutationFn: ({ moduleId, completed, percentage }) =>
      learningService.updateProgress({
        user_id: user?.id ?? 1,
        module_id: moduleId,
        completed,
        percentage,
      }),
  });

  const toggleWeek = (week) => {
    setCompletedWeeks((prev) => {
      const next = new Set(prev);
      const nowCompleted = !next.has(week);
      nowCompleted ? next.add(week) : next.delete(week);
      const moduleId = roadmap?.roadmap?.find((m) => m.week === week)?.week ?? week;
      progressMutation.mutate({
        moduleId,
        completed: nowCompleted,
        percentage: next.size / (roadmap?.roadmap?.length ?? 1),
      });
      return next;
    });
  };

  const completedCount = completedWeeks.size;
  const totalWeeks = roadmap?.roadmap?.length ?? 0;
  const progressPct = totalWeeks > 0 ? Math.round((completedCount / totalWeeks) * 100) : 0;

  return (
    <div className="p-4 md:p-6 lg:p-8 max-w-4xl mx-auto space-y-6 md:space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center gap-3 mb-1">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl gradient-primary shadow-soft">
            <BookOpen className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-2xl md:text-3xl font-extrabold text-dark">
              Learning Path Planner
            </h1>
            <p className="text-sm text-muted">
              AI-powered week-by-week roadmap tailored to your goals
            </p>
          </div>
        </div>
      </motion.div>

      {/* Form */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1, duration: 0.4 }}
      >
        <Card variant="elevated">
          <CardHeader className="pb-4">
            <CardTitle className="flex items-center gap-2 text-base">
              <Sparkles className="h-5 w-5 text-secondary" />
              Generate Your Roadmap
            </CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
              <div className="space-y-1.5">
                <Label>Career Goal</Label>
                <Input
                  placeholder="e.g. Full Stack Developer"
                  {...register("career_goal")}
                />
                {errors.career_goal && (
                  <p className="text-xs text-danger font-medium">
                    {errors.career_goal.message}
                  </p>
                )}
              </div>

              <div className="space-y-1.5">
                <Label>Current Skills</Label>
                <SkillTagInput
                  skills={currentSkills}
                  onAdd={(s) => setCurrentSkills((p) => [...p, s])}
                  onRemove={(s) => setCurrentSkills((p) => p.filter((x) => x !== s))}
                  placeholder="Type a skill and press Enter"
                />
              </div>

              <div className="space-y-1.5">
                <Label>Skills to Learn</Label>
                <SkillTagInput
                  skills={missingSkills}
                  onAdd={(s) => setMissingSkills((p) => [...p, s])}
                  onRemove={(s) => setMissingSkills((p) => p.filter((x) => x !== s))}
                  placeholder="Type a skill and press Enter"
                />
                {missingSkills.length === 0 && (
                  <p className="text-xs text-muted-light">
                    Add at least one skill to learn
                  </p>
                )}
              </div>

              {error && (
                <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-danger font-medium">
                  {error}
                </div>
              )}

              <Button
                type="submit"
                variant="gradient"
                loading={mutation.isPending}
                disabled={missingSkills.length === 0}
                className="w-full gap-2"
                size="lg"
              >
                <Sparkles className="h-4 w-4" />
                {mutation.isPending ? "Generating with AI…" : "Generate Roadmap"}
              </Button>
            </form>
          </CardContent>
        </Card>
      </motion.div>

      {/* Loading */}
      {mutation.isPending && (
        <div className="space-y-3">
          {Array(3)
            .fill(0)
            .map((_, i) => (
              <WeekCardSkeleton key={i} />
            ))}
        </div>
      )}

      {/* Error */}
      {mutation.isError && !mutation.isPending && (
        <ErrorState
          title="Generation failed"
          description={error}
          onRetry={() => mutation.reset()}
        />
      )}

      {/* Results */}
      {roadmap && !mutation.isPending && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4 }}
          className="space-y-5"
        >
          {/* Summary */}
          <Card variant="elevated">
            <CardContent className="p-5 md:p-6">
              <div className="flex items-center justify-between flex-wrap gap-4">
                <div className="flex items-center gap-3">
                  <div className="flex h-12 w-12 items-center justify-center rounded-xl gradient-primary shadow-soft">
                    <Target className="h-6 w-6 text-white" />
                  </div>
                  <div>
                    <h2 className="font-bold text-lg text-dark">{roadmap.career_goal}</h2>
                    <p className="text-sm text-muted">
                      {roadmap.estimated_duration} &middot; {totalWeeks} modules
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-3xl font-extrabold gradient-text">{progressPct}%</p>
                  <p className="text-xs text-muted font-medium">
                    {completedCount}/{totalWeeks} completed
                  </p>
                </div>
              </div>
              <Progress value={progressPct} className="mt-4" size="lg" />
            </CardContent>
          </Card>

          {/* Weekly cards */}
          <div className="space-y-3">
            {roadmap.roadmap.map((module, i) => (
              <WeekCard
                key={module.week}
                module={module}
                index={i}
                completed={completedWeeks.has(module.week)}
                onToggle={toggleWeek}
              />
            ))}
          </div>
        </motion.div>
      )}
    </div>
  );
}
