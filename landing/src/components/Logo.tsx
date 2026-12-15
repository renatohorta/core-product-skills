type LogoProps = { className?: string; showWord?: boolean };

const bars = [
  { x: 4, h: 12 },
  { x: 15, h: 21 },
  { x: 26, h: 32 },
];

export function LogoMark({ className, animated = true, loading = false }: { className?: string; animated?: boolean; loading?: boolean }) {
  return (
    <svg viewBox="0 0 36 36" className={`logo-mark ${loading ? "logo-loading" : ""} ${className ?? ""}`} aria-hidden="true">
      {bars.map((b, i) => (
        <rect
          key={b.x}
          x={b.x}
          y={34 - b.h}
          width="7"
          height={b.h}
          rx="2"
          className={`${i === 2 ? "fill-primary" : "fill-current"} ${animated ? "bar-rise" : ""}`}
          style={{ animationDelay: loading ? "0ms" : `${i * 360}ms` }}
        />
      ))}
    </svg>
  );
}

export function LogoLoading({ className, label = "Carregando" }: { className?: string; label?: string }) {
  return (
    <span role="status" className={`inline-flex items-center ${className ?? ""}`}>
      <LogoMark loading className="h-8 w-8 text-foreground" />
      <span className="sr-only">{label}</span>
    </span>
  );
}

export function Logo({ className, showWord = true }: LogoProps) {
  return (
    <span className={`logo-interactive inline-flex items-center gap-2.5 ${className ?? ""}`} aria-label="Core Product">
      <LogoMark className="h-8 w-8 shrink-0 text-foreground" />
      {showWord && <span className="font-display text-xl font-bold tracking-tight">Core Product</span>}
    </span>
  );
}
