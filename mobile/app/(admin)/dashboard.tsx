import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React from "react";
import { Text, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

export default function AdminCoordinatorDashboard() {
  const c = usePalette();
  const router = useRouter();
  const clearSession = useAuthStore((s) => s.clearSession);

  const { data } = useQuery({
    queryKey: ["coordinator-analytics"],
    queryFn: async () => (await api.get("/coordinator/analytics")).data,
  });

  return (
    <Screen>
      <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
        <View style={{ flex: 1 }}>
          <Badge label="ACADEMIC COORDINATOR" tone="primary" />
          <Text style={{ fontSize: 20, fontWeight: "900", color: c.text, marginTop: 4 }}>
            {data?.department ?? "Department Analytics"}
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

      <View style={{ flexDirection: "row", gap: 10 }}>
        <Card style={{ flex: 1, gap: 4 }}>
          <Text style={{ fontSize: 12, color: c.textMuted, fontWeight: "700" }}>COURSES</Text>
          <Text style={{ fontSize: 26, fontWeight: "900", color: c.primary }}>
            {data?.total_courses_seeded ?? 0}
          </Text>
        </Card>
        <Card style={{ flex: 1, gap: 4 }}>
          <Text style={{ fontSize: 12, color: c.textMuted, fontWeight: "700" }}>INTERVENTIONS</Text>
          <Text style={{ fontSize: 26, fontWeight: "900", color: c.accent }}>
            {data?.total_interventions ?? 0}
          </Text>
        </Card>
        <Card style={{ flex: 1, gap: 4 }}>
          <Text style={{ fontSize: 12, color: c.textMuted, fontWeight: "700" }}>R24 TARGET</Text>
          <Text style={{ fontSize: 26, fontWeight: "900", color: c.text }}>
            {data?.regulation_credit_target ?? 160}
          </Text>
        </Card>
      </View>

      <SectionTitle title="Subject-Wise Friction Overview" subtitle="Aggregated department intelligence" />
      {data?.subject_friction_summary?.map((item: any, idx: number) => (
        <Card key={idx} style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: "800", color: c.primary, fontSize: 12 }}>{item.subject_code}</Text>
            <Text style={{ fontWeight: "700", color: c.text, fontSize: 15 }}>{item.concept}</Text>
          </View>
          <Badge
            label={`Score ${item.friction_score}`}
            tone={item.friction_score >= 60 ? "danger" : "warning"}
          />
        </Card>
      ))}
    </Screen>
  );
}
