import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React, { useState } from "react";
import { Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

export default function ProctorDashboard() {
  const c = usePalette();
  const router = useRouter();
  const clearSession = useAuthStore((s) => s.clearSession);

  const { data } = useQuery({
    queryKey: ["proctor-mentees"],
    queryFn: async () => (await api.get("/proctor/mentees")).data,
  });

  const firstId = data?.mentees?.[0]?.student_id;
  const { data: detail, refetch } = useQuery({
    queryKey: ["proctor-mentee-detail", firstId],
    enabled: Boolean(firstId),
    queryFn: async () => (await api.get(`/proctor/mentees/${firstId}`)).data,
  });

  const [guidance, setGuidance] = useState("Scheduled 1-on-1 check-in on Data Structures tree traversals.");
  const [saving, setSaving] = useState(false);

  async function saveGuidance() {
    if (!firstId) return;
    setSaving(true);
    try {
      await api.post("/faculty/interventions", {
        student_id: firstId,
        action_type: "proctor_mentoring",
        notes: guidance,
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
          <Badge label="ACADEMIC PROCTORING" tone="accent" />
          <Text style={{ fontSize: 22, fontWeight: "900", color: c.text, marginTop: 4 }}>
            {data?.proctor_name ?? "Proctor"}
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

      <SectionTitle title="Assigned Mentees" subtitle="Access strictly scoped to assigned students" />
      {data?.mentees?.map((m: any) => (
        <Card key={m.student_id} style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <View>
            <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>{m.full_name}</Text>
            <Text style={{ color: c.textMuted, fontSize: 12 }}>
              {m.roll_number} • Sem {m.current_semester} • {m.courses_count} courses
            </Text>
          </View>
          <Badge label="Needs Guidance" tone="warning" />
        </Card>
      ))}

      {detail ? (
        <Card style={{ gap: 8 }}>
          <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>
            Guidance Log — {detail.full_name}
          </Text>
          {detail.interventions?.map((i: any) => (
            <Text key={i.id} style={{ fontSize: 13, color: c.textMuted }}>
              • [{i.status}] {i.notes}
            </Text>
          ))}
          <TextInput
            multiline
            value={guidance}
            onChangeText={setGuidance}
            style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 10, color: c.text }}
          />
          <PrimaryButton label="Add Proctor Follow-up" onPress={saveGuidance} loading={saving} />
        </Card>
      ) : null}
    </Screen>
  );
}
