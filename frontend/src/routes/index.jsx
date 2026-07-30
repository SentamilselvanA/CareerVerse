import { createBrowserRouter, Navigate } from "react-router-dom";
import { AppLayout } from "@/layouts/AppLayout";
import { ProtectedRoute } from "./ProtectedRoute";
import { LandingPage } from "@/pages/Landing";
import { LoginPage } from "@/pages/Login";
import { RegisterPage } from "@/pages/Register";
import { DashboardPage } from "@/pages/Dashboard";
import { LearningPathPage } from "@/pages/LearningPath";
import { JobsPage } from "@/pages/Jobs";
import { ProfilePage } from "@/pages/Profile";
import { SettingsPage } from "@/pages/Settings";
import { NotFoundPage } from "@/pages/NotFound";

export const router = createBrowserRouter([
  { path: "/",        element: <LandingPage /> },
  { path: "/login",   element: <LoginPage /> },
  { path: "/register",element: <RegisterPage /> },
  {
    element: <ProtectedRoute />,
    children: [{
      element: <AppLayout />,
      children: [
        { path: "/dashboard",    element: <DashboardPage /> },
        { path: "/learning-path",element: <LearningPathPage /> },
        { path: "/jobs",         element: <JobsPage /> },
        { path: "/profile",      element: <ProfilePage /> },
        { path: "/settings",     element: <SettingsPage /> },
      ],
    }],
  },
  { path: "/404", element: <NotFoundPage /> },
  { path: "*",    element: <Navigate to="/404" replace /> },
]);
