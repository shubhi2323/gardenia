export function daysUntilNextWater(lastWateredISO, intervalDays = 3) {
  if (!lastWateredISO) return "Set last watered";
  const last = new Date(lastWateredISO);
  const next = new Date(last);
  next.setDate(last.getDate() + Number(intervalDays || 3));
  const diff = Math.ceil((next - new Date()) / (1000 * 60 * 60 * 24));
  if (diff <= 0) return "Water today";
  if (diff === 1) return "In 1 day";
  return `In ${diff} days`;
}
