import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React from "react";
import { ActivityIndicator, Pressable, Text, View } from "react-native";
import { Badge, Card, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

export default function StudentDashboard() {
  const c = usePalette();
  const router = useRouter();
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["student-dashboard"],
    queryFn: async () => (await api.get("/student/dashboard")).data,
  });

  if (isLoading || !data) {
    return (
      <Screen>
        <ActivityIndicator size="large" color={c.primary} style={{ marginTop: 40 }} />
      </Screen>
    );
  }

  return (
    <Screen>
      <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
        <View style={{ gap: 2 }}>
          <Text style={{ fontSize: 12, fontWeight: "700", color: c.accent }}>
            {data.profile.regulation} • SEM {data.profile.current_semester}
          </Text>
          <Text style={{ fontSize: 24, fontWeight: "900", color: c.text }}>{data.profile.full_name}</Text>
          <Text style={{ fontSize: 13, color: c.textMuted }}>
            {data.profile.roll_number} • {data.profile.department}
          </Text>
        </View>
        <Pressable onPress={() => refetch()}>
          <Badge label={`CGPA ${data.cgpa}`} tone="success" />
        </Pressable>
      </View>

      <Card style={{ gap: 10, backgroundColor: c.navy, borderColor: c.navy }}>
        <Text style={{ color: "#93C5FD", fontSize: 12, fontWeight: "700" }}>B.TECH CREDIT PROGRESSION</Text>
        <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "flex-end" }}>
          <Text style={{ color: "#FFFFFF", fontSize: 28, fontWeight: "900" }}>
            {data.credits.earned} <Text style={{ fontSize: 15, fontWeight: "600", color: "#CBD5E1" }}>/ {data.credits.required} Credits</Text>
          </Text>
          <Text style={{ color: "#2DD4BF", fontWeight: "800" }}>{data.credits.completion_percent}%</Text>
        </View>
        <View style={{ height: 8, backgroundColor: "#1E3A5F", borderRadius: 999, overflow: "hidden" }}>
          <View
            style={{
              width: `${Math.min(100, Math.max(6, data.credits.completion_percent))}%`,
              height: "100%",
              backgroundColor: "#14B8A6",
            }}
          />
        </View>
        <Text style={{ color: "#CBD5E1", fontSize: 12 }}>
          Currently enrolled in {data.credits.active} active credits this semester
        </Text>
      </Card>

      <SectionTitle title="Enrolled Courses" subtitle="Tap any course in Syllabus to explore concepts" />
      {data.enrolled_subjects.map((s: any) => (
        <Pressable key={s.subject_id} onPress={() => router.push("/(student)/syllabus")}>
          <Card style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <View style={{ flex: 1, gap: 4 }}>
              <Text style={{ fontSize: 12, fontWeight: "800", color: c.primary }}>
                {s.code} • {s.category} ({s.level})
              </Text>
              <Text style={{ fontSize: 15, fontWeight: "700", color: c.text }}>{s.title}</Text>
            </View>
            <Badge label={`${s.credits} Cr`} tone="accent" />
          </Card>
        </Pressable>
      ))}

      <SectionTitle title="Personalized Recommendations" subtitle="Linked to your detected learning gaps" />
      {data.recommendations.map((r: any) => (
        <Card key={r.id} style={{ gap: 6 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
            <Badge label={r.concept_name} tone="warning" />
            <Text style={{ fontSize: 12, fontWeight: "700", color: c.textMuted, textTransform: "uppercase" }}>
              {r.resource_type}
            </Text>
          </View>
          <Text style={{ fontSize: 15, fontWeight: "700", color: c.text }}>{r.resource_title}</Text>
          <Text style={{ fontSize: 13, color: c.textMuted }}>{r.rationale}</Text>
        </Card>
      ))}
    </Screen>
  );
}
