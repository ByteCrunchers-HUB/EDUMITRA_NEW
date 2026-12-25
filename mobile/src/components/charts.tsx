import React, { useState } from "react";
import { Pressable, Text, View } from "react-native";
import Svg, { Circle, Line, Path, Polyline, Text as SvgText } from "react-native-svg";
import { usePalette } from "./ui";

export function DonutProgressRing({
  percent,
  size = 92,
  stroke = 10,
  color = "#14B8A6",
  trackColor = "#1E3A5F",
  label,
  sublabel,
}: {
  percent: number;
  size?: number;
  stroke?: number;
  color?: string;
  trackColor?: string;
  label: string;
  sublabel?: string;
}) {
  const clamped = Math.max(0, Math.min(100, percent));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (clamped / 100) * circ;

  return (
    <View style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }}>
      <Svg width={size} height={size}>
        <Circle cx={size / 2} cy={size / 2} r={r} stroke={trackColor} strokeWidth={stroke} fill="none" />
        <Circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={color}
          strokeWidth={stroke}
          strokeDasharray={`${circ} ${circ}`}
          strokeDashoffset={offset}
          strokeLinecap="round"
          fill="none"
          rotation="-90"
          origin={`${size / 2}, ${size / 2}`}
        />
      </Svg>
      <View style={{ position: "absolute", alignItems: "center" }}>
        <Text style={{ color: "#FFFFFF", fontSize: 16, fontWeight: "900" }}>{label}</Text>
        {sublabel ? <Text style={{ color: "#CBD5E1", fontSize: 10, fontWeight: "600" }}>{sublabel}</Text> : null}
      </View>
    </View>
  );
}

export function ComparisonBarChart({
  items,
  labelKey,
  primaryKey,
  secondaryKey,
  primaryLabel = "You",
  secondaryLabel = "Class Avg",
  maxValue = 100,
}: {
  items: any[];
  labelKey: string;
  primaryKey: string;
  secondaryKey?: string;
  primaryLabel?: string;
  secondaryLabel?: string;
  maxValue?: number;
}) {
  const c = usePalette();
  const [selected, setSelected] = useState<number | null>(null);

  return (
    <View style={{ gap: 10 }}>
      <View style={{ flexDirection: "row", gap: 14 }}>
        <View style={{ flexDirection: "row", alignItems: "center", gap: 6 }}>
          <View style={{ width: 10, height: 10, borderRadius: 3, backgroundColor: c.primary }} />
          <Text style={{ fontSize: 12, color: c.textMuted, fontWeight: "600" }}>{primaryLabel}</Text>
        </View>
        {secondaryKey ? (
          <View style={{ flexDirection: "row", alignItems: "center", gap: 6 }}>
            <View style={{ width: 10, height: 10, borderRadius: 3, backgroundColor: c.accent }} />
            <Text style={{ fontSize: 12, color: c.textMuted, fontWeight: "600" }}>{secondaryLabel}</Text>
          </View>
        ) : null}
      </View>

      {items.map((item, idx) => {
        const pVal = Number(item[primaryKey] ?? 0);
        const sVal = secondaryKey ? Number(item[secondaryKey] ?? 0) : null;
        const pPct = Math.max(4, Math.min(100, (pVal / maxValue) * 100));
        const sPct = sVal !== null ? Math.max(4, Math.min(100, (sVal / maxValue) * 100)) : 0;
        const isOpen = selected === idx;
        return (
          <Pressable
            key={idx}
            onPress={() => setSelected(isOpen ? null : idx)}
            style={{
              gap: 5,
              padding: isOpen ? 8 : 2,
              borderRadius: 10,
              backgroundColor: isOpen ? c.surfaceAlt : "transparent",
            }}
          >
            <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
              <Text style={{ fontSize: 13, fontWeight: "700", color: c.text }}>{item[labelKey]}</Text>
              <Text style={{ fontSize: 12, fontWeight: "800", color: pVal < 65 ? c.danger : c.primary }}>
                {pVal}%{sVal !== null ? `  (Avg ${sVal}%)` : ""}
              </Text>
            </View>
            <View style={{ height: 9, backgroundColor: c.surfaceAlt, borderRadius: 999, overflow: "hidden" }}>
              <View
                style={{
                  width: `${pPct}%`,
                  height: "100%",
                  borderRadius: 999,
                  backgroundColor: pVal < 65 ? c.danger : c.primary,
                }}
              />
            </View>
            {sVal !== null ? (
              <View style={{ height: 5, backgroundColor: c.surfaceAlt, borderRadius: 999, overflow: "hidden" }}>
                <View style={{ width: `${sPct}%`, height: "100%", borderRadius: 999, backgroundColor: c.accent }} />
              </View>
            ) : null}
          </Pressable>
        );
      })}
    </View>
  );
}

export function TrendLineChart({
  data,
}: {
  data: { label: string; score: number }[];
}) {
  const c = usePalette();
  const [activeIdx, setActiveIdx] = useState<number>(data.length - 1);
  if (!data || data.length < 2) return null;

  const w = 310;
  const h = 135;
  const padX = 24;
  const padY = 18;
  const innerW = w - padX * 2;
  const innerH = h - padY * 2 - 14;

  const points = data.map((d, i) => {
    const x = padX + (i / (data.length - 1)) * innerW;
    const y = padY + (1 - Math.max(0, Math.min(100, d.score)) / 100) * innerH;
    return { x, y, ...d };
  });

  const linePts = points.map((p) => `${p.x},${p.y}`).join(" ");
  const areaPath =
    `M ${points[0].x} ${padY + innerH} ` +
    points.map((p) => `L ${p.x} ${p.y}`).join(" ") +
    ` L ${points[points.length - 1].x} ${padY + innerH} Z`;

  const current = points[Math.min(activeIdx, points.length - 1)];

  return (
    <View style={{ alignItems: "center", gap: 6 }}>
      <Svg width="100%" height={h} viewBox={`0 0 ${w} ${h}`}>
        {[25, 50, 75, 100].map((v) => {
          const gy = padY + (1 - v / 100) * innerH;
          return <Line key={v} x1={padX} y1={gy} x2={w - padX} y2={gy} stroke={c.border} strokeDasharray="3,3" strokeWidth="1" />;
        })}
        <Path d={areaPath} fill={c.accent + "22"} />
        <Polyline points={linePts} fill="none" stroke={c.accent} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
        {points.map((p, i) => (
          <React.Fragment key={i}>
            <Circle
              cx={p.x}
              cy={p.y}
              r={i === activeIdx ? 6 : 4}
              fill={i === activeIdx ? c.primary : "#FFFFFF"}
              stroke={i === activeIdx ? "#FFFFFF" : c.accent}
              strokeWidth="2"
              onPress={() => setActiveIdx(i)}
            />
            <SvgText x={p.x} y={h - 6} fontSize="10" fill={c.textMuted} textAnchor="middle" fontWeight="600">
              {p.label}
            </SvgText>
          </React.Fragment>
        ))}
      </Svg>
      <Text style={{ fontSize: 12, fontWeight: "700", color: c.primary }}>
        Selected: {current.label} — {current.score}% mastery
      </Text>
    </View>
  );
}

export function ConceptHeatmap({
  rows,
}: {
  rows: {
    concept: string;
    subject: string;
    sections: Record<string, number>;
    overall_error_pct: number;
  }[];
}) {
  const c = usePalette();
  const [selected, setSelected] = useState<{ concept: string; section: string; pct: number } | null>(null);
  const secs = ["A", "B", "C", "D"];

  const heatColor = (pct: number) => {
    if (pct >= 60) return "#DC2626";
    if (pct >= 45) return "#EA580C";
    if (pct >= 30) return "#D97706";
    return "#0D9488";
  };

  return (
    <View style={{ gap: 8 }}>
      <View style={{ flexDirection: "row", alignItems: "center", paddingBottom: 4 }}>
        <Text style={{ flex: 1.9, fontSize: 11, fontWeight: "800", color: c.textMuted }}>CONCEPT</Text>
        {secs.map((s) => (
          <Text key={s} style={{ flex: 0.7, fontSize: 11, fontWeight: "800", color: c.textMuted, textAlign: "center" }}>
            {s}
          </Text>
        ))}
      </View>

      {rows.map((r) => (
        <View key={r.concept} style={{ flexDirection: "row", alignItems: "center", gap: 4 }}>
          <View style={{ flex: 1.9 }}>
            <Text style={{ fontSize: 12, fontWeight: "700", color: c.text }} numberOfLines={1}>
              {r.concept}
            </Text>
            <Text style={{ fontSize: 10, color: c.textMuted }}>{r.subject}</Text>
          </View>
          {secs.map((sec) => {
            const pct = r.sections[sec] ?? 0;
            const isSel = selected?.concept === r.concept && selected?.section === sec;
            return (
              <Pressable
                key={sec}
                onPress={() => setSelected({ concept: r.concept, section: sec, pct })}
                style={{
                  flex: 0.7,
                  paddingVertical: 9,
                  borderRadius: 8,
                  backgroundColor: heatColor(pct),
                  alignItems: "center",
                  borderWidth: isSel ? 2.5 : 0,
                  borderColor: c.navy,
                }}
              >
                <Text style={{ color: "#FFFFFF", fontSize: 11, fontWeight: "900" }}>{pct}%</Text>
              </Pressable>
            );
          })}
        </View>
      ))}

      {selected ? (
        <View style={{ backgroundColor: c.surfaceAlt, padding: 10, borderRadius: 10, marginTop: 4 }}>
          <Text style={{ fontSize: 12, color: c.text, fontWeight: "700" }}>
            Section {selected.section} • {selected.concept}: {selected.pct}% error rate (~{Math.round(selected.pct * 0.25)} of 25 students struggled)
          </Text>
        </View>
      ) : (
        <Text style={{ fontSize: 11, color: c.textMuted }}>
          Tap any heatmap cell to inspect section-level student impact.
        </Text>
      )}

      <View style={{ flexDirection: "row", gap: 10, flexWrap: "wrap", marginTop: 2 }}>
        {[
          { label: "<30% Low", color: "#0D9488" },
          { label: "30–44% Mod", color: "#D97706" },
          { label: "45–59% High", color: "#EA580C" },
          { label: "60%+ Critical", color: "#DC2626" },
        ].map((l) => (
          <View key={l.label} style={{ flexDirection: "row", alignItems: "center", gap: 4 }}>
            <View style={{ width: 9, height: 9, borderRadius: 2, backgroundColor: l.color }} />
            <Text style={{ fontSize: 10, color: c.textMuted, fontWeight: "600" }}>{l.label}</Text>
          </View>
        ))}
      </View>
    </View>
  );
}
