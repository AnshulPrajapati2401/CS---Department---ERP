import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function roleHomePath(role) {
  if (role === "ADMIN") return "/hod";
  if (role === "TEACHER") return "/teacher";
  return "/student";
}

export default function ProtectedRoute({ allowedRoles, children }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center text-slate-600">
        Loading CS Department ERP...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to={roleHomePath(user.role)} replace />;
  }

  return children;
}
