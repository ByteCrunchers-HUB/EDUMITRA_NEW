import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React, { useState } from "react";
import { ActivityIndicator, Pressable, Text, TextInput, View } from "react-native";
import { ComparisonBarChart, ConceptHeatmap } from "../../src/components/charts";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

export default function FacultyDashboard() {
  const c = usePalette();
  const router = useRouter();
  const [actionText, setActionText] = useState("Conduct 15-min live recursion-to-stack trace demo in Sec C & B.");
  const [selectedConcept, setSelectedConcept] = useState("Inorder Traversal");
  const [saving, setSaving] = useState(false);

  const { data, isLoading, refetch } = useQuery({
    queryKey: ["demo-faculty-analytics"],
    queryFn: async () => (await api.get("/demo/faculty/analytics")).data,
  });

  async function addIntervention(concept?: string, section?: string, action?: string) {
    setSaving(true);
    try {
      await api.post("/demo/interventions", {
        concept: concept ?? selectedConcept,
        section: section ?? "All Sections",
        action: action ?? actionText,
      });
      await refetch();
    } finally {
      setSaving(false);
    }
  }

  if (isLoading || !data) {
    return (
      <Screen>
        <ActivityIndicator size="large" color={c.primary} style={{ marginTop: 40 }} />
      </Screen>
    );
  }

  return (
    <Screen>
      {/* Top Bar with 1-Tap Switch back to Student */}
      <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
        <Badge label="SAMPLE DATA • 100 Students / 4 Secs" tone="warning" />
        <Pressable
          onPress={() => router.replace("/(student)/dashboard")}
          style={{
            backgroundColor: c.accent + "18",
            paddingHorizontal: 10,
            paddingVertical: 5,
            borderRadius: 999,
            borderWidth: 1,
            borderColor: c.accent,
          }}
        >
          <Text style={{ color: c.accent, fontSize: 11, fontWeight: "800" }}>← Switch to Student</Text>
        </Pressable>
      </View>

      {/* Navy Hero */}
      <Card style={{ backgroundColor: c.navy, borderColor: c.navy, gap: 6 }}>
        <Text style={{ color: "#2DD4BF", fontSize: 11, fontWeight: "800", letterSpacing: 0.6 }}>
          FACULTY CLASSROOM INTELLIGENCE • AU R24
        </Text>
        <Text style={{ color: "#FFFFFF", fontSize: 22, fontWeight: "900" }}>
          Dr. Priya Nair — CSE Cohort
        </Text>
        <Text style={{ color: "#CBD5E1", fontSize: 12 }}>
          Top Friction: {data.kpis.top_friction_concept} • Deterministic analytics across Sections A–D
        </Text>
      </Card>

      {/* 4 KPI Tiles */}
      <View style={{ flexDirection: "row", gap: 8 }}>
        <Card style={{ flex: 1, padding: 12, gap: 2 }}>
          <Text style={{ fontSize: 10, fontWeight: "800", color: c.textMuted }}>STUDENTS</Text>
          <Text style={{ fontSize: 22, fontWeight: "900", color: c.primary }}>{data.kpis.total_students}</Text>
        </Card>
        <Card style={{ flex: 1, padding: 12, gap: 2 }}>
          <Text style={{ fontSize: 10, fontWeight: "800", color: c.textMuted }}>CLASS AVG</Text>
          <Text style={{ fontSize: 22, fontWeight: "900", color: c.accent }}>{data.kpis.class_average}%</Text>
        </Card>
        <Card style={{ flex: 1, padding: 12, gap: 2 }}>
          <Text style={{ fontSize: 10, fontWeight: "800", color: c.textMuted }}>AT RISK</Text>
          <Text style={{ fontSize: 22, fontWeight: "900", color: c.danger }}>{data.kpis.students_at_risk}</Text>
        </Card>
        <Card style={{ flex: 1, padding: 12, gap: 2 }}>
          <Text style={{ fontSize: 10, fontWeight: "800", color: c.textMuted }}>FEEDBACK</Text>
          <Text style={{ fontSize: 22, fontWeight: "900", color: c.text }}>{data.kpis.feedback_count}</Text>
        </Card>
      </View>

      {/* Interactive Concept x Section Heatmap */}
      <Card style={{ gap: 10 }}>
        <SectionTitle
          title="Concept-Level Heatmap (Sections A–D)"
          subtitle="Error % per concept across 25 students in each section"
        />
        <ConceptHeatmap rows={data.heatmap} />
      </Card>

      {/* Section-Wise Comparison */}
      <Card style={{ gap: 10 }}>
        <SectionTitle
          title="Section-Wise Comparison"
          subtitle="Overall average vs Data Structures (241CS003)"
        />
        <ComparisonBarChart
          items={data.section_comparison}
          labelKey="section"
          primaryKey="avg"
          secondaryKey="ds_avg"
          primaryLabel="Overall Avg"
          secondaryLabel="DS (241CS003)"
        />
      </Card>

      {/* Recurring Mistakes */}
      <SectionTitle title="Recurring Mistakes (Deterministic)" subtitle="Ranked by affected students out of 100" />
      {data.recurring_mistakes.map((m: any) => (
        <Card key={m.concept} style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: "800", color: c.text, fontSize: 14 }}>{m.concept}</Text>
            <Text style={{ fontSize: 12, color: c.textMuted }}>
              {m.subject} • {m.affected_students} / 100 students missed this
            </Text>
          </View>
          <Badge label={`${m.error_pct}%`} tone={m.error_pct >= 50 ? "danger" : "warning"} />
        </Card>
      ))}

      {/* Anonymous Feedback Topic Clusters */}
      <SectionTitle title="Anonymous Feedback Insights (NLP)" subtitle="Clustered recurring difficulties" />
      {data.feedback_clusters.map((cl: any) => (
        <Card key={cl.theme} style={{ gap: 5 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <Text style={{ fontWeight: "800", color: c.text, fontSize: 14, flex: 1 }}>{cl.theme}</Text>
            <Badge label={`${cl.mentions} mentions`} tone="accent" />
          </View>
          {cl.sample_quotes.map((q: string, i: number) => (
            <Text key={i} style={{ fontSize: 12, color: c.textMuted, fontStyle: "italic" }}>
              "{q}"
            </Text>
          ))}
        </Card>
      ))}

      {/* AI Teaching Intervention Recommendations */}
      <SectionTitle title="Recommended Teaching Interventions" subtitle="1-tap to adopt into your class plan" />
      {data.teaching_recommendations.map((rec: any, i: number) => (
        <Card key={i} style={{ gap: 8 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
            <Badge label={rec.priority} tone={rec.priority === "HIGH" ? "danger" : "warning"} />
            <Text style={{ fontSize: 11, fontWeight: "700", color: c.primary }}>{rec.target}</Text>
          </View>
          <Text style={{ fontWeight: "800", color: c.text, fontSize: 14 }}>{rec.concept}</Text>
          <Text style={{ fontSize: 13, color: c.textMuted }}>{rec.action}</Text>
          <PrimaryButton
            label="Adopt Intervention"
            variant="outline"
            loading={saving}
            onPress={() => addIntervention(rec.concept, rec.target, rec.action)}
          />
        </Card>
      ))}

      {/* Custom Intervention Logger */}
      <Card style={{ gap: 10 }}>
        <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>Log Custom Intervention</Text>
        <TextInput
          value={selectedConcept}
          onChangeText={setSelectedConcept}
          placeholder="Concept name"
          placeholderTextColor={c.textMuted}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 10, color: c.text }}
        />
        <TextInput
          multiline
          value={actionText}
          onChangeText={setActionText}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 10, color: c.text, minHeight: 60 }}
        />
        <PrimaryButton label="Save Intervention" onPress={() => addIntervention()} loading={saving} variant="accent" />
      </Card>

      {/* Active Interventions */}
      <SectionTitle title="Active Interventions Log" />
      {data.interventions.map((item: any) => (
        <Card key={item.id} style={{ gap: 4 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
            <Text style={{ fontWeight: "800", color: c.primary, fontSize: 12 }}>
              {item.concept} • {item.section}
            </Text>
            <Badge label={item.status} tone="success" />
          </View>
          <Text style={{ fontSize: 13, color: c.text }}>{item.action}</Text>
        </Card>
      ))}
    </Screen>
  );
}
