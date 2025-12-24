import React from "react";

export default function PlantAvatar({ size = 64 }) {
  const s = size;
  return (
    <svg
      width={s}
      height={s}
      viewBox="0 0 100 100"
      className="drop-shadow-sm"
    >
      {/* pot */}
      <rect
        x="25"
        y="55"
        width="50"
        height="30"
        rx="8"
        fill="#fcd34d"
        stroke="#eab308"
        strokeWidth="3"
      />
      {/* plant stem */}
      <rect x="48" y="35" width="4" height="20" fill="#15803d" />
      {/* leaves */}
      <ellipse cx="40" cy="35" rx="12" ry="7" fill="#22c55e" />
      <ellipse cx="60" cy="35" rx="12" ry="7" fill="#22c55e" />
      {/* face */}
      <circle cx="40" cy="70" r="3" fill="#1f2937" />
      <circle cx="60" cy="70" r="3" fill="#1f2937" />
      <path
        d="M42 78 Q50 83 58 78"
        stroke="#1f2937"
        strokeWidth="3"
        fill="none"
        strokeLinecap="round"
      />
    </svg>
  );
}
