import React from "react";

const demo = [
  { id: 1, user: "Aarav", text: "Swapped basil seeds! 🌿✨", img: "" },
  { id: 2, user: "Mira", text: "My pothos finally trailing 😍", img: "" },
];

export default function Community() {
  return (
    <div className="space-y-3">
      <div className="text-lg font-semibold">Community</div>
      {demo.map(p => (
        <div key={p.id} className="p-3 rounded-2xl border bg-white">
          <div className="text-sm font-semibold">{p.user}</div>
          <div className="text-sm">{p.text}</div>
        </div>
      ))}
      <div className="text-xs text-gray-500">
        
      </div>
    </div>
  );
}
