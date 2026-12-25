import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React, { useState } from "react";
import { Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

export default function FacultyDashboard() {
  const c = usePalette();
  const router = useRouter();
  const clearSession = useAuthStore((s) => s.clearSession);

  const { data, refetch } = useQuery({
    queryKey: ["faculty-dashboard"],
    queryFn: async () => (await api.get("/faculty/dashboard")).data,
  });

  const [note, setNote] = useState("Conduct 15-min live trace demo on iterative inorder stack.");
  const [saving, setSaving] = useState(false);

  async function logIntervention() {
    setSaving(true);
    try {
      await api.post("/faculty/interventions", {
        action_type: "class_remedial_demo",
        notes: note,
      });
      refetch();
    } finally {
      setSaving(false);
    }
  }

  return (
    <Screen>
      <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
        <View>
          <Badge label="FACULTY INTELLIGENCE" tone="primary" />
          <Text style={{ fontSize: 22, fontWeight: "900", color: c.text, marginTop: 4 }}>
            {data?.faculty_name ?? "Faculty"}
          </Text>
        </View>
        <PrimaryButton
          label="Sign Out"
          variant="outline"
          onPress={async () => {
            await clearSession();
            router.replace("/(auth)/welcome");
          }}
        />
      </View>

      <SectionTitle title="Class-Level Concept Heatmap" subtitle="Ranked by transparent friction score" />
      {data?.concept_heatmap?.map((item: any, idx: number) => (
        <Card key={idx} style={{ gap: 6 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <Text style={{ fontWeight: "800", color: c.text, fontSize: 15, flex: 1 }}>
              {item.subject_code}: {item.concept}
            </Text>
            <Badge
              label={`${item.friction_score}`}
              tone={item.friction_score >= 60 ? "danger" : "warning"}
            />
          </View>
          <Text style={{ fontSize: 12, color: c.textMuted }}>
            Error Rate: {item.error_rate_percent}% • Confidence: {item.confidence_band}
          </Text>
          {item.suggested_intervention ? (
            <Text style={{ fontSize: 12, color: c.accent, fontWeight: "600" }}>
              AI Suggestion: {item.suggested_intervention}
            </Text>
          ) : null}
        </Card>
      ))}

      <SectionTitle title="Log Class Intervention" />
      <Card style={{ gap: 10 }}>
        <TextInput
          multiline
          value={note}
          onChangeText={setNote}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 12, color: c.text }}
        />
        <PrimaryButton label="Record Intervention" onPress={logIntervention} loading={saving} variant="accent" />
      </Card>
    </Screen>
  );
}
