// src/components/PlantCard.jsx
import React from "react";
import { Link } from "react-router-dom";
import PlantAvatar from "./PlantAvatar.jsx";
import { daysUntilNextWater } from "../utils/date.js";

export default function PlantCard({ plant }) {
  return (
    <Link
      to={`/plant/${plant.id}`}
      className="p-4 rounded-2xl bg-gradient-to-br from-emerald-50 to-green-100 border border-emerald-200 hover:shadow-xl hover:-translate-y-1 transition-all"
    >
      <div className="flex items-center gap-4">
        <PlantAvatar size={60} />
        <div className="flex-1">
          <div className="font-semibold text-emerald-800 text-base">
            {plant.name}
          </div>
          <div className="text-xs text-gray-500">
            {plant.species || "Unknown species"}
          </div>
          <div className="mt-1 inline-block text-xs px-2 py-0.5 bg-white rounded-full border border-emerald-200 text-emerald-700">
            💧 {daysUntilNextWater(plant.last_watered, plant.water_interval_days)}
          </div>
        </div>
      </div>
    </Link>
  );
}
