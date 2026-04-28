import { ArrowUpRight, ArrowDownRight } from "lucide-react";

export function MetricCard({
  label,
  value,
  unit,
  meta,
  delta,
  tone = "default",
}: {
  label: string;
  value: string | number;
  unit?: string;
  meta?: string;
  delta?: { value: string; positive: boolean };
  tone?: "default" | "purple" | "cyan";
}) {
  const accentColor =
    tone === "purple"
      ? "var(--color-accent-purple)"
      : tone === "cyan"
      ? "var(--color-accent-cyan)"
      : "var(--color-primary)";
  return (
    <article className="card" aria-label={label}>
      <div className="card__header">
        <span className="card__label">{label}</span>
        {delta && (
          <span className={`badge ${delta.positive ? "badge--success" : "badge--error"}`}>
            {delta.positive ? <ArrowUpRight size={12} /> : <ArrowDownRight size={12} />}
            {delta.value}
          </span>
        )}
      </div>
      <p className="card__value" style={{ background: `linear-gradient(180deg, var(--color-text-primary), ${accentColor})`, WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
        {value}
        {unit && <span className="card__unit">{unit}</span>}
      </p>
      {meta && <p className="card__meta">{meta}</p>}
    </article>
  );
}
