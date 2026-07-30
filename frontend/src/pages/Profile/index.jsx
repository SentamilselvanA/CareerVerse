import { useState } from "react";
import { motion } from "framer-motion";
import { User, Mail, Briefcase, BookOpen, Award, Sparkles, Save } from "lucide-react";
import { useAuth } from "@/store/authContext";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { CircularProgress, Progress } from "@/components/ui/Progress";
import { Badge, Input, Label } from "@/components/ui/FormElements";
import { Button } from "@/components/ui/Button";
import { SkillTag, SkillTagInput } from "@/components/common/Tags";
import { authService } from "@/services/auth";
import { getInitials, getErrorMessage } from "@/utils";

const mockAchievements = [
  { icon: "🎯", label: "First Roadmap", desc: "Generated your first learning path" },
  { icon: "💼", label: "Job Explorer", desc: "Matched your first 10 jobs" },
  { icon: "✅", label: "Week Warrior", desc: "Completed 3 learning modules" },
];

const mockProgress = [
  { label: "React", val: 100 },
  { label: "Node.js", val: 60 },
  { label: "Docker", val: 20 },
];

const fadeUp = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
};

export function ProfilePage() {
  const { user, updateUser } = useAuth();
  const [skills, setSkills] = useState(user?.skills ?? []);
  const [careerGoal, setCareerGoal] = useState(user?.career_goal ?? "");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    setError("");
    setSaved(false);
    try {
      const updated = await authService.updateProfile({ skills, career_goal: careerGoal || null });
      updateUser(updated);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="ambient-glow ambient-primary w-96 h-96 top-[-15%] right-[-15%] opacity-[0.06]" />
      <div className="ambient-glow ambient-secondary w-80 h-80 bottom-[-15%] left-[-15%] opacity-[0.06]" />

      <div className="relative z-10 p-6 max-w-4xl mx-auto space-y-6">
        <motion.div {...fadeUp} transition={{ duration: 0.4 }}>
          <h1 className="text-2xl font-extrabold text-dark">Profile</h1>
        </motion.div>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* User card */}
          <motion.div {...fadeUp} transition={{ duration: 0.4 }}>
            <Card variant="glass" className="h-full">
              <CardContent className="p-6 flex flex-col items-center text-center">
                <div className="flex h-20 w-20 items-center justify-center rounded-full gradient-primary text-white text-2xl font-bold mb-4 shadow-soft ring-4 ring-primary/20">
                  {user ? getInitials(user.full_name) : "U"}
                </div>
                <h2 className="font-bold text-dark text-lg">{user?.full_name}</h2>
                <p className="text-sm text-muted mt-0.5">{user?.email}</p>
                <Badge variant="success" className="mt-2 gap-1">
                  <span className="h-1.5 w-1.5 rounded-full bg-white" />
                  Active
                </Badge>

                <div className="w-full mt-6 space-y-3">
                  {[
                    { icon: Briefcase, label: "Career Goal", val: user?.career_goal || "Not set" },
                    { icon: BookOpen, label: "Skills", val: `${user?.skills?.length ?? 0} skills` },
                    { icon: Mail, label: "Email", val: user?.email ?? "—" },
                  ].map(({ icon: Icon, label, val }) => (
                    <div key={label} className="flex items-center gap-3 text-left">
                      <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary-light/30">
                        <Icon className="h-4 w-4 text-primary" />
                      </div>
                      <div>
                        <p className="text-[10px] text-muted-light uppercase tracking-wide">{label}</p>
                        <p className="text-sm font-semibold text-dark truncate max-w-[140px]">{val}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </motion.div>

          <div className="lg:col-span-2 space-y-6">
            {/* Career Goal & Skills Editor */}
            <motion.div {...fadeUp} transition={{ delay: 0.1, duration: 0.4 }}>
              <Card variant="elevated">
                <CardHeader className="pb-3">
                  <CardTitle className="text-base flex items-center gap-2">
                    <Award className="h-4 w-4 text-secondary" /> Edit Profile
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-5">
                  <div className="space-y-1.5">
                    <Label>Career Goal</Label>
                    <Input
                      placeholder="e.g. Full Stack Developer"
                      value={careerGoal}
                      onChange={(e) => setCareerGoal(e.target.value)}
                      icon={<Briefcase className="h-4 w-4" />}
                    />
                  </div>

                  <div className="space-y-1.5">
                    <Label>Skills</Label>
                    <SkillTagInput
                      skills={skills}
                      onAdd={(s) => setSkills((p) => [...p, s])}
                      onRemove={(s) => setSkills((p) => p.filter((x) => x !== s))}
                      placeholder="Type a skill and press Enter"
                    />
                    <p className="text-xs text-muted-light">
                      {skills.length} skill{skills.length !== 1 ? "s" : ""} added
                    </p>
                  </div>

                  {error && (
                    <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-sm text-danger font-medium">
                      {error}
                    </div>
                  )}

                  <Button
                    variant="gradient"
                    size="sm"
                    loading={saving}
                    onClick={handleSave}
                    className="gap-2"
                  >
                    <Save className="h-4 w-4" />
                    {saving ? "Saving…" : saved ? "Saved!" : "Save Changes"}
                  </Button>
                </CardContent>
              </Card>
            </motion.div>

            {/* Progress */}
            <motion.div {...fadeUp} transition={{ delay: 0.15, duration: 0.4 }}>
              <Card variant="elevated">
                <CardHeader className="pb-3">
                  <CardTitle className="text-base flex items-center gap-2">
                    <Sparkles className="h-4 w-4 text-secondary" /> Learning Progress
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-col sm:flex-row items-center gap-6">
                    <CircularProgress value={45} size={88}>
                      <span className="text-sm font-bold text-dark">45%</span>
                    </CircularProgress>
                    <div className="flex-1 w-full space-y-3">
                      {mockProgress.map(({ label, val }) => (
                        <div key={label}>
                          <div className="flex justify-between text-xs mb-1">
                            <span className="text-muted">{label}</span>
                            <span className="font-semibold text-dark">{val}%</span>
                          </div>
                          <Progress value={val} />
                        </div>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>

            {/* Achievements */}
            <motion.div {...fadeUp} transition={{ delay: 0.2, duration: 0.4 }}>
              <Card variant="elevated">
                <CardHeader className="pb-3">
                  <CardTitle className="text-base flex items-center gap-2">
                    <Award className="h-4 w-4 text-primary" /> Achievements
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid sm:grid-cols-3 gap-3">
                    {mockAchievements.map(({ icon, label, desc }) => (
                      <div key={label} className="rounded-xl border border-border bg-primary-light/20 p-3 text-center hover:shadow-card-hover hover:-translate-y-0.5 transition-all duration-200">
                        <div className="text-2xl mb-1.5">{icon}</div>
                        <p className="text-xs font-bold text-dark">{label}</p>
                        <p className="text-[10px] text-muted-light mt-0.5">{desc}</p>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
}
