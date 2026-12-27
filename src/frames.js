// Pure helpers: which records are on a frame, and how dates read. No map code here, so node can test it.
export const LAST_YEAR = 1947;

const on = (f, year) => f.properties.from <= year && year <= f.properties.to;

/** Records in force in a year, largest first. Curated records replace base records of the same polity. */
export function recordsForYear(base, curated, year) {
  const fixed = curated.filter(f => f.geometry && on(f, year));
  const replaced = new Set(fixed.map(f => f.properties.polity));
  const kept = base.filter(f => {
    const p = f.properties;
    return on(f, year) && !p.aggregate && p.type === 'POLITY' && !replaced.has(p.polity);
  });
  return [...kept, ...fixed].sort((a, b) => (b.properties.km2 ?? 0) - (a.properties.km2 ?? 0));
}

export function formatYear(y) {
  if (y <= 0) return `${y === 0 ? 1 : -y} BCE`;
  return y < 1000 ? `${y} CE` : `${y}`;
}

export function formatSpan(from, to) {
  const about = from < 1775 ? 'c. ' : '';
  const end = to > LAST_YEAR ? `after ${LAST_YEAR}` : formatYear(to);
  const start = from < 0 && to <= 0 ? `${-from}` : formatYear(from);
  return `${about}${start} to ${end}`;
}
