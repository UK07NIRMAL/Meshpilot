/**
 * The Mesh, rebuilt without a 3D library.
 *
 * Originally a react-three-fiber scene; replaced with plain SVG + CSS
 * animation because @react-three/fiber pulled in a genuinely heavy,
 * fragile dependency chain (three.js, a custom React reconciler) that
 * caused repeated bundler/React-version conflicts. This keeps the
 * same visual idea — a planner node connected to six specialist
 * nodes — at a fraction of the weight: no WebGL context, no extra
 * packages, animates via CSS only (respects prefers-reduced-motion
 * automatically through Tailwind's motion-reduce: variant).
 */

const AGENT_COUNT = 6;
const RADIUS = 130;
const CENTER = 160;

const NODES = Array.from({ length: AGENT_COUNT }, (_, i) => {
  const angle = (i / AGENT_COUNT) * Math.PI * 2 - Math.PI / 2;
  return {
    x: CENTER + Math.cos(angle) * RADIUS,
    y: CENTER + Math.sin(angle) * RADIUS,
  };
});

export function MeshGraphic({ className }: { className?: string }) {
  return (
    <div className={className}>
      <svg
        viewBox="0 0 320 320"
        className="h-full w-full motion-safe:animate-mesh-spin"
        style={{ transformOrigin: "160px 160px" }}
        role="img"
        aria-label="Animated diagram of a central planner node connected to six specialist agent nodes"
      >
        <defs>
          <radialGradient id="meshGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#5EEAD4" stopOpacity="0.35" />
            <stop offset="100%" stopColor="#5EEAD4" stopOpacity="0" />
          </radialGradient>
        </defs>

        <circle cx={CENTER} cy={CENTER} r="150" fill="url(#meshGlow)" />

        {NODES.map((n, i) => (
          <line
            key={`line-${i}`}
            x1={CENTER}
            y1={CENTER}
            x2={n.x}
            y2={n.y}
            stroke="#2DD4BF"
            strokeOpacity="0.35"
            strokeWidth="1"
          />
        ))}

        {NODES.map((n, i) => (
          <circle
            key={`node-${i}`}
            cx={n.x}
            cy={n.y}
            r="6"
            fill="#E7EAF0"
            stroke="#5EEAD4"
            strokeWidth="1.5"
            className="motion-safe:animate-mesh-pulse"
            style={{ animationDelay: `${i * 0.3}s`, transformOrigin: `${n.x}px ${n.y}px` }}
          />
        ))}

        <circle cx={CENTER} cy={CENTER} r="14" fill="#5EEAD4" />
      </svg>
    </div>
  );
}
