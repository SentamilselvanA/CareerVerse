import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { motion } from "framer-motion";
import {
  Briefcase, MapPin, DollarSign, ExternalLink, Bookmark,
  Sparkles, Search, Building2, Star, Filter,
} from "lucide-react";
import { useMutation } from "@tanstack/react-query";
import { useAuth } from "@/store/authContext";
import { jobsService } from "@/services/jobs";
import { Button } from "@/components/ui/Button";
import { Input, Label, Badge } from "@/components/ui/FormElements";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { CircularProgress } from "@/components/ui/Progress";
import { SkillTagInput } from "@/components/common/Tags";
import { JobCardSkeleton } from "@/components/common/Skeleton";
import { ErrorState, EmptyState } from "@/components/common/States";
import { getErrorMessage, getMatchColor, getMatchLabel, formatSalary } from "@/utils";

const schema = z.object({
  career_goal: z.string().min(3, "Career goal is required"),
  experience: z.enum(["Fresher", "Junior", "Mid", "Senior"]),
  preferred_location: z.string().min(2, "Location is required"),
});

function JobCard({ job, index, onBookmark }) {
  const color = getMatchColor(job.match_percentage);
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.04, type: "spring", damping: 25, stiffness: 200 }}
    >
      <Card variant="elevated" className="group">
        <CardContent className="p-5">
          <div className="flex items-start gap-4">
            {/* Company avatar placeholder */}
            <div className="hidden sm:flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-primary/10 to-secondary/10 border border-primary/10">
              <Building2 className="h-6 w-6 text-primary" />
            </div>

            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <h3 className="font-bold text-dark text-sm leading-tight truncate">
                    {job.position}
                  </h3>
                  <p className="text-sm text-muted mt-0.5 font-medium">{job.company}</p>
                </div>
                <div className="relative shrink-0">
                  <CircularProgress value={job.match_percentage} size={56} strokeWidth={5} color={color}>
                    <span
                      className="text-[11px] font-extrabold"
                      style={{ color }}
                    >
                      {Math.round(job.match_percentage)}%
                    </span>
                  </CircularProgress>
                </div>
              </div>

              <div className="flex flex-wrap gap-3 mt-3 text-xs text-muted">
                <span className="flex items-center gap-1.5 bg-border-light/50 px-2 py-1 rounded-lg">
                  <MapPin className="h-3.5 w-3.5 text-muted-light" />
                  {job.location}
                </span>
                <span className="flex items-center gap-1.5 bg-border-light/50 px-2 py-1 rounded-lg">
                  <DollarSign className="h-3.5 w-3.5 text-muted-light" />
                  {formatSalary(job.salary)}
                </span>
                <Badge
                  variant={
                    job.match_percentage >= 80
                      ? "success"
                      : job.match_percentage >= 60
                      ? "warning"
                      : "muted"
                  }
                >
                  {getMatchLabel(job.match_percentage)}
                </Badge>
              </div>

              {job.reason && (
                <p className="text-xs text-muted mt-3 leading-relaxed line-clamp-2 bg-primary-light/20 rounded-lg px-3 py-2 border border-primary/5">
                  {job.reason}
                </p>
              )}

              {job.missing_skills?.length > 0 && (
                <div className="mt-3">
                  <p className="text-[10px] font-bold text-muted uppercase tracking-wider mb-1.5">
                    Skills to gain
                  </p>
                  <div className="flex flex-wrap gap-1">
                    {job.missing_skills.slice(0, 5).map((s) => (
                      <span
                        key={s}
                        className="rounded-lg bg-danger/5 border border-danger/20 px-2 py-0.5 text-[10px] font-semibold text-danger"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex gap-2 mt-4">
                <a
                  href={job.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex-1"
                >
                  <Button
                    variant="gradient"
                    size="sm"
                    className="w-full gap-1.5"
                  >
                    Apply Now <ExternalLink className="h-3.5 w-3.5" />
                  </Button>
                </a>
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => onBookmark(job)}
                  className="gap-1.5 group/btn"
                >
                  <Bookmark className="h-3.5 w-3.5 transition-all group-hover/btn:fill-primary group-hover/btn:text-primary" />
                </Button>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}

export function JobsPage() {
  const { user } = useAuth();
  const [skills, setSkills] = useState(user?.skills ?? []);
  const [jobs, setJobs] = useState([]);
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: { experience: "Fresher", preferred_location: "Remote", career_goal: user?.career_goal ?? "" },
  });

  const mutation = useMutation({
    mutationFn: (data) =>
      jobsService.match({
        user_id: user?.id ?? 1,
        career_goal: data.career_goal,
        skills,
        experience: data.experience,
        preferred_location: data.preferred_location,
      }),
    onSuccess: (data) => {
      setJobs(data.recommended_jobs ?? []);
      setError("");
    },
    onError: (err) => setError(getErrorMessage(err)),
  });

  const bookmarkMutation = useMutation({
    mutationFn: (job) => jobsService.bookmark(user?.id ?? 1, job.id),
  });

  const filtered = jobs.filter(
    (j) =>
      !search ||
      j.position.toLowerCase().includes(search.toLowerCase()) ||
      j.company.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="p-4 md:p-6 lg:p-8 max-w-6xl mx-auto space-y-6 md:space-y-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center gap-3 mb-1">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl gradient-secondary shadow-soft">
            <Briefcase className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-2xl md:text-3xl font-extrabold text-dark">
              Job Matching
            </h1>
            <p className="text-sm text-muted">
              AI-powered matching across RemoteOK, Adzuna & Jooble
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
              Match Your Profile
            </CardTitle>
          </CardHeader>
          <CardContent>
            <form
              onSubmit={handleSubmit((d) => mutation.mutate(d))}
              className="space-y-4"
            >
              <div className="grid sm:grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <Label>Career Goal</Label>
                  <Input
                    placeholder="e.g. Backend Developer"
                    {...register("career_goal")}
                  />
                  {errors.career_goal && (
                    <p className="text-xs text-danger font-medium">
                      {errors.career_goal.message}
                    </p>
                  )}
                </div>
                <div className="space-y-1.5">
                  <Label>Preferred Location</Label>
                  <Input
                    placeholder="e.g. Remote, New York"
                    {...register("preferred_location")}
                  />
                  {errors.preferred_location && (
                    <p className="text-xs text-danger font-medium">
                      {errors.preferred_location.message}
                    </p>
                  )}
                </div>
              </div>

              <div className="space-y-1.5">
                <Label>Experience Level</Label>
                <select
                  {...register("experience")}
                  className="flex h-10 w-full rounded-xl border border-border bg-surface px-3 py-2 text-sm text-dark focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary transition-all duration-200"
                >
                  {["Fresher", "Junior", "Mid", "Senior"].map((v) => (
                    <option key={v} value={v}>
                      {v}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1.5">
                <Label>Your Skills</Label>
                <SkillTagInput
                  skills={skills}
                  onAdd={(s) => setSkills((p) => [...p, s])}
                  onRemove={(s) => setSkills((p) => p.filter((x) => x !== s))}
                  placeholder="Type a skill and press Enter"
                />
              </div>

              {error && (
                <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-danger font-medium">
                  {error}
                </div>
              )}

              <Button
                type="submit"
                variant="gradient-secondary"
                loading={mutation.isPending}
                disabled={skills.length === 0}
                className="w-full gap-2"
                size="lg"
              >
                <Sparkles className="h-4 w-4" />
                {mutation.isPending ? "Searching & Ranking Jobs…" : "Match Jobs"}
              </Button>
            </form>
          </CardContent>
        </Card>
      </motion.div>

      {/* Loading */}
      {mutation.isPending && (
        <div className="grid sm:grid-cols-2 gap-4">
          {Array(4)
            .fill(0)
            .map((_, i) => (
              <JobCardSkeleton key={i} />
            ))}
        </div>
      )}

      {/* Results */}
      {jobs.length > 0 && !mutation.isPending && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4 }}
          className="space-y-4"
        >
          {/* Toolbar */}
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center gap-2">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg gradient-primary">
                <Star className="h-4 w-4 text-white" />
              </div>
              <p className="text-sm font-bold text-dark">
                {filtered.length} job{filtered.length !== 1 ? "s" : ""} found
              </p>
            </div>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-light" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search jobs…"
                className="h-9 pl-9 pr-3 rounded-xl border border-border bg-surface text-sm text-dark focus:outline-none focus:ring-2 focus:ring-primary w-48 placeholder:text-muted-light transition-all"
              />
            </div>
          </div>

          {filtered.length === 0 ? (
            <EmptyState
              title="No results"
              description="Try a different search term."
              icon={Filter}
            />
          ) : (
            <div className="grid sm:grid-cols-2 gap-4">
              {filtered.map((job, i) => (
                <JobCard
                  key={`${job.company}-${job.position}`}
                  job={job}
                  index={i}
                  onBookmark={() => bookmarkMutation.mutate(job)}
                />
              ))}
            </div>
          )}
        </motion.div>
      )}

      {mutation.isError && !mutation.isPending && (
        <ErrorState
          title="Matching failed"
          description={error}
          onRetry={() => mutation.reset()}
        />
      )}
    </div>
  );
}
