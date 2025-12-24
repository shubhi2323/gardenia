import React from "react";
import { Link, useLocation } from "react-router-dom";
import { Home, Camera, Users } from "lucide-react";

export default function PhoneShell({ children }) {
  const { pathname } = useLocation();

  const tabs = [
    { to: "/", label: "Garden", icon: <Home size={20} /> },
    { to: "/upload", label: "Scan", icon: <Camera size={20} /> },
    { to: "/community", label: "Community", icon: <Users size={20} /> },
  ];

  return (
    <div className="w-full min-h-screen flex items-center justify-center p-4 bg-emerald-50">
      <div className="bg-white w-full max-w-[420px] h-[820px] rounded-[2.5rem] shadow-2xl border border-emerald-100 overflow-hidden flex flex-col">

        {/* Header */}
        <div className="bg-gradient-to-r from-emerald-400 to-green-500 text-white py-5 px-4">
          <div className="text-center font-bold text-2xl tracking-wide">🌱 Gardenia</div>
          <div className="text-center text-xs opacity-90">Your plant care buddy</div>
        </div>

        {/* Scrollable Content (NOW RELATIVE) */}
        <div className="flex-1 overflow-y-auto bg-gradient-to-b from-white to-emerald-50 p-4 relative">
          {children}
        </div>

        {/* Bottom Navigation */}
        <div className="h-[70px] border-t bg-white flex items-center justify-around rounded-b-[2.5rem]">
          {tabs.map((t) => (
            <Link
              key={t.to}
              to={t.to}
              className={`flex flex-col items-center text-sm transition-colors ${
                pathname === t.to ? "text-emerald-600" : "text-gray-400"
              }`}>
              {t.icon}
              <span>{t.label}</span>
            </Link>
          ))}
        </div>

      </div>
    </div>
  );
}
