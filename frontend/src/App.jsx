import React from "react";
import { Routes, Route, Navigate, useLocation } from "react-router-dom";

import PhoneShell from "./components/PhoneShell";
import Garden from "./pages/Garden";
import PlantDetails from "./pages/PlantDetails";
import Upload from "./pages/Upload";
import Community from "./pages/Community";
import AddPlant from "./pages/AddPlant";   // ⭐ NEW PAGE



export default function App() {
  const location = useLocation();
  const isGardenPage = location.pathname === "/";

  return (
    <PhoneShell>
      <Routes>
        <Route path="/" element={<Garden />} />
        <Route path="/plant/:id" element={<PlantDetails />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/community" element={<Community />} />
        <Route path="/add-plant" element={<AddPlant />} />  {/* ⭐ NEW ROUTE */}
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>

      
    </PhoneShell>
  );
}
