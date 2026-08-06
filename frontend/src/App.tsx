import { Route, Routes } from "react-router-dom";
import { Header } from "@/components/layout/Header";
import { Sidebar } from "@/components/layout/Sidebar";
import { DashboardPage } from "@/pages/DashboardPage";
import { RakesPage } from "@/pages/RakesPage";

export default function App() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex flex-1 flex-col">
        <Header />
        <main className="flex-1 space-y-6 p-6">
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/rakes" element={<RakesPage />} />
            {/* TODO(dev B/C): add /simulation and /recommendation routes */}
          </Routes>
        </main>
      </div>
    </div>
  );
}