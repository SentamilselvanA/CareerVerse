import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  BookOpen, Briefcase, CheckCircle, TrendingUp,
  ArrowRight, Sparkles, Target, Zap, GraduationCap,
} from "lucide-react";
import { useAuth } from "@/store/authContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Progress, CircularProgress } from "@/components/ui/Progress";
import { getInitials } from "@/utils";

const fadeUp = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
};

const stagger = {
  animate: { transition: { staggerChildren: 0.07 } },
};

function StatCard({ icon: Icon, label, value, color, bg, delay = 0 }) {
  return (
    <motion.div
      variants={fadeUp}
      transition={{ delay, duration: 0.4 }}
    >
      <Card variant="elevated" className="group hover:-translate-y-0.5 cursor-default">
        <CardContent className="p-5">
          <div className="flex items-center justify-between mb-3">
            <div
              className="flex h-10 w-10 items-center justify-center rounded-xl transition-transform duration-300 group-hover:scale-110"
              style={{ backgroundColor: bg }}
            >
              <Icon className="h-5 w-5" style={{ color }} />
            </div>
            <Sparkles className="h-4 w-4 text-muted-light opacity-0 group-hover:opacity-100 transition-opacity" />
          </div>
          <p className="text-2xl font-extrabold text-dark">{value}</p>
          <p className="text-xs text-muted mt-0.5 font-medium">{label}</p>
        </CardContent>
      </Card>
    </motion.div>
  );
}

function ModuleRow({ skill, week, pct }) {
  return (
    <div className="group">
      <div className="flex items-center justify-between mb-1.5">
        <div className="flex items-center gap-2">
          <div
            className={`h-2 w-2 rounded-full transition-transform duration-300 group-hover:scale-150 ${
              pct === 100 ? "bg-success" : "bg-primary"
            }`}
          />
          <span className="text-sm font-semibold text-dark">{skill}</span>
          <span className="text-xs text-muted-light">Week {week}</span>
        </div>
        <span className="text-xs font-bold text-muted">{pct}%</span>
      </div>
      <Progress value={pct} color={pct === 100 ? "#10b981" : undefined} />
    </div>
  );
}

const stats = [
  { icon: BookOpen, label: "Learning Paths", value: "1", color: "#6366f1", bg: "#eef2ff" },
  { icon: Briefcase, label: "Jobs Matched", value: "10", color: "#8b5cf6", bg: "#f5f3ff" },
  { icon: CheckCircle, label: "Completed", value: "3", color: "#10b981", bg: "#ecfdf5" },
  { icon: TrendingUp, label: "Top Match", value: "92%", color: "#f59e0b", bg: "#fffbeb" },
];

const modules = [
  { skill: "React", week: 1, pct: 100 },
  { skill: "Node.js", week: 2, pct: 60 },
  { skill: "Docker", week: 3, pct: 20 },
];

const insightMetrics = [
  { label: "Skill Match", val: 75 },
  { label: "Job Readiness", val: 60 },
  { label: "Path Progress", val: 45 },
];

export function DashboardPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="p-4 md:p-6 lg:p-8 max-w-6xl mx-auto space-y-6 md:space-y-8">
      {/* Greeting */}
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <h1 className="text-2xl md:text-3xl font-extrabold text-dark">
                Good morning{user?.full_name ? `, ${user.full_name.split(" ")[0]}` : ""}
              </h1>
              <span className="text-2xl md:text-3xl">☀️</span>
            </div>
            <p className="text-sm text-muted">Here's your career progress overview.</p>
          </div>
          <motion.div
            whileHover={{ scale: 1.05 }}
            className="flex h-14 w-14 items-center justify-center rounded-2xl gradient-primary text-white font-bold text-lg shadow-soft"
          >
            {user ? getInitials(user.full_name) : "U"}
          </motion.div>
        </div>
      </motion.div>

      {/* Stats row */}
      <motion.div
        variants={stagger}
        initial="initial"
        animate="animate"
        className="grid grid-cols-2 lg:grid-cols-4 gap-3 md:gap-4"
      >
        {stats.map((s, i) => (
          <StatCard key={s.label} {...s} delay={i * 0.06} />
        ))}
      </motion.div>

      {/* Main grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Learning Progress */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2, duration: 0.5 }}
          className="lg:col-span-2"
        >
          <Card variant="elevated">
            <CardHeader className="pb-4">
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2 text-base">
                  <GraduationCap className="h-5 w-5 text-primary" />
                  Learning Progress
                </CardTitle>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => navigate("/learning-path")}
                  className="text-xs gap-1"
                >
                  View all <ArrowRight className="h-3 w-3" />
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-5">
              {modules.map((m) => (
                <ModuleRow key={m.skill} {...m} />
              ))}
            </CardContent>
          </Card>
        </motion.div>

        {/* AI Insights */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3, duration: 0.5 }}
        >
          <Card variant="elevated" className="h-full">
            <CardHeader className="pb-4">
              <CardTitle className="flex items-center gap-2 text-base">
                <Sparkles className="h-5 w-5 text-secondary" />
                AI Insights
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-5">
              <div className="flex justify-center py-2">
                <CircularProgress value={68} size={110}>
                  <div className="text-center">
                    <p className="text-2xl font-extrabold text-dark">68%</p>
                    <p className="text-[10px] text-muted font-medium">Overall</p>
                  </div>
                </CircularProgress>
              </div>
              <div className="space-y-3">
                {insightMetrics.map(({ label, val }) => (
                  <div key={label}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-muted font-medium">{label}</span>
                      <span className="font-bold text-dark">{val}%</span>
                    </div>
                    <Progress value={val} size="sm" />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Quick Actions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4, duration: 0.5 }}
      >
        <Card variant="elevated">
          <CardHeader className="pb-4">
            <CardTitle className="flex items-center gap-2 text-base">
              <Zap className="h-5 w-5 text-secondary" />
              Quick Actions
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-3">
              <Button
                variant="gradient"
                onClick={() => navigate("/learning-path")}
                className="gap-2"
                size="lg"
              >
                <BookOpen className="h-4 w-4" />
                Generate Learning Path
              </Button>
              <Button
                variant="gradient-secondary"
                onClick={() => navigate("/jobs")}
                className="gap-2"
                size="lg"
              >
                <Briefcase className="h-4 w-4" />
                Match Jobs
              </Button>
              <Button
                variant="outline"
                onClick={() => navigate("/profile")}
                className="gap-2"
                size="lg"
              >
                <Target className="h-4 w-4" />
                Update Profile
              </Button>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  );
}
