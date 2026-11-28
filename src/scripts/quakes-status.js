// Verdict icons and labels, shared by the page (build time) and the charts.
// A signal is an arrow showing its direction, never a warning shape: a signal
// here can just as well be a decline.

export const STATUS = {
  noise: { icon: '●', label: 'Within noise' },
  unusual: { icon: '◆', label: 'Unusual' },
  signal: { icon: '↕', label: 'Signal' },
};

/** dir is 'high', 'low', or anything else when signals point both ways. */
export const statusIcon = (status, dir) =>
  status !== 'signal' ? STATUS[status].icon : dir === 'high' ? '↑' : dir === 'low' ? '↓' : '↕';

/** Direction shared by a region's most serious measures, or 'both'. */
export function regionDirection(r) {
  const dirs = new Set(r.gauges.filter((g) => g.status === r.status).map((g) => g.direction));
  return dirs.size === 1 ? [...dirs][0] : 'both';
}
