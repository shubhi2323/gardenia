import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api.js";

export default function AddPlant() {
  const nav = useNavigate();

  const [form, setForm] = useState({
    name: "",
    species: "",
    water_interval_days: 3,
    sunlight: "",
    fertilizer: "",
    notes: "",
  });

  const update = (k, v) => setForm({ ...form, [k]: v });

  const save = async () => {
    await api.post("/api/plants", form);
    nav("/");
  };

  return (
    <div className="space-y-4">

      <div className="text-xl font-bold">Add New Plant</div>

      <Input label="Name" value={form.name} onChange={(e) => update("name", e.target.value)} />
      <Input label="Species" value={form.species} onChange={(e) => update("species", e.target.value)} />
      <Input label="Water interval (days)" type="number" value={form.water_interval_days} onChange={(e) => update("water_interval_days", e.target.value)} />
      <Input label="Sunlight" value={form.sunlight} onChange={(e) => update("sunlight", e.target.value)} />
      <Input label="Fertilizer" value={form.fertilizer} onChange={(e) => update("fertilizer", e.target.value)} />
      <Input label="Notes" value={form.notes} onChange={(e) => update("notes", e.target.value)} />

      <button
        className="w-full bg-emerald-500 text-white py-2 rounded-xl font-semibold"
        onClick={save}>
        Save Plant
      </button>
    </div>
  );
}

function Input({ label, ...props }) {
  return (
    <div className="space-y-1">
      <div className="text-xs text-gray-500">{label}</div>
      <input
        {...props}
        className="w-full border p-2 rounded-xl bg-white"
      />
    </div>
  );
}
