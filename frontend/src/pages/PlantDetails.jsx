import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../api.js";
import PlantAvatar from "../components/PlantAvatar.jsx";
import { daysUntilNextWater } from "../utils/date.js";

export default function PlantDetails() {
  const { id } = useParams();
  const nav = useNavigate();
  const [plant, setPlant] = useState(null);

  const load = async () => {
    try {
      const { data } = await api.get(`/api/plants/${id}`);
      setPlant(data);
    } catch {
      nav("/");
    }
  };

  useEffect(() => { load(); }, [id]);

  const markWatered = async () => {
    const today = new Date().toISOString().slice(0, 10);
    const { data } = await api.put(`/api/plants/${id}`, { last_watered: today });
    setPlant(data);
  };

  const remove = async () => {
    await api.delete(`/api/plants/${id}`);
    nav("/");
  };

  if (!plant) return <div>Loading...</div>;

  return (
    <div className="space-y-4 pb-24">

      <div className="flex items-center gap-4">
        <PlantAvatar size={80} />
        <div>
          <div className="text-xl font-bold">{plant.name}</div>
          <div className="text-sm text-gray-500">{plant.species}</div>
        </div>
      </div>

      <div className="grid gap-3">
        <Info label="Water" value={`${plant.water_interval_days} day interval`} sub={daysUntilNextWater(plant.last_watered, plant.water_interval_days)} />
        <Info label="Sunlight" value={plant.sunlight} />
        <Info label="Fertilizer" value={plant.fertilizer} />
        <Info label="Last watered" value={plant.last_watered || "Not set"} />
        {plant.notes && <Info label="Notes" value={plant.notes} />}
      </div>

      <button
        onClick={markWatered}
        className="w-full bg-emerald-500 text-white py-3 rounded-xl font-semibold">
        Mark Watered
      </button>

      <button
        onClick={remove}
        className="w-full text-red-600 text-sm mt-2">
        Delete Plant
      </button>

    </div>
  );
}

function Info({ label, value, sub }) {
  return (
    <div className="p-3 rounded-xl border bg-white">
      <div className="text-xs text-gray-500">{label}</div>
      <div className="font-medium">{value}</div>
      {sub && <div className="text-xs text-emerald-700 mt-1">{sub}</div>}
    </div>
  );
}
