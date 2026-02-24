import { BrowserRouter, Routes, Route } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "@/contexts/AuthContext";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import { Layout } from "@/components/Layout";
import { LoginPage } from "@/pages/LoginPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { SamplesPage } from "@/pages/SamplesPage";
import { EquipmentPage } from "@/pages/EquipmentPage";
import ReportsPage from "@/pages/ReportsPage";
import TestsPage from "@/pages/TestsPage";
import PersonnelPage from "@/pages/PersonnelPage";
import NonconformancePage from "@/pages/NonconformancePage";
import ProficiencyTestingPage from "@/pages/ProficiencyTestingPage";
import AuditPage from "@/pages/AuditPage";

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route
              element={
                <ProtectedRoute>
                  <Layout />
                </ProtectedRoute>
              }
            >
              <Route path="/" element={<DashboardPage />} />
              <Route path="/samples" element={<SamplesPage />} />
              <Route path="/equipment" element={<EquipmentPage />} />
              <Route path="/tests" element={<TestsPage />} />
              <Route path="/reports" element={<ReportsPage />} />
              <Route path="/personnel" element={<PersonnelPage />} />
              <Route path="/nonconformances" element={<NonconformancePage />} />
              <Route path="/proficiency-testing" element={<ProficiencyTestingPage />} />
              <Route path="/audit" element={<AuditPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}

export default App
