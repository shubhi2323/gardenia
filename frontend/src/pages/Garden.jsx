import React, { useEffect, useState } from "react";
import api from "../api.js";
import PlantCard from "../components/PlantCard.jsx";
import { Link } from "react-router-dom";
import { Plus } from "lucide-react";

export default function Garden() {
  const [plants, setPlants] = useState([]);

  const load = async () => {
    const { data } = await api.get("/api/plants");
    setPlants(data);
  };

  useEffect(() => { load(); }, []);

  return (
    <div className="pb-24"> {/* space so FAB doesn’t overlap bottom nav */} 

      <div className="flex items-center justify-between mb-3">
        <div className="text-lg font-semibold">My Garden</div>
      </div>

      <div className="grid grid-cols-1 gap-3">
        {plants.map((p) => (
          <PlantCard key={p.id} plant={p} />
        ))}
      </div>

      <div className="mt-6 p-3 text-xs text-gray-500 bg-emerald-50 border rounded-xl">
        Tip: tap a plant to see watering schedule, sunlight, and fertilizer info.
      </div>

      {/* Floating Add Plant Button INSIDE mobile screen */}
      <Link
        to="/add-plant"
        className="absolute bottom-24 right-4 bg-emerald-500 text-white px-5 py-3 rounded-full shadow-lg flex items-center gap-2"
        style={{ zIndex: 50 }}>
        <Plus size={20} /> Add Plant
      </Link>

    </div>
  );
}
