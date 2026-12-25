import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React from "react";
import { Text, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

export default function StudentProfileProgress() {
  const c = usePalette();
  const router = useRouter();
  const { theme, toggleTheme, clearSession } = useAuthStore();

  const { data } = useQuery({
    queryKey: ["student-performance"],
    queryFn: async () => (await api.get("/student/performance")).data,
  });

  return (
    <Screen>
      <SectionTitle title="Academic Performance Tracker" subtitle="IE1, IE2, LA & Course History" />

      {data?.assessment_breakdown?.map((a: any) => (
        <Card key={a.type} style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <View>
            <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>{a.type}</Text>
            <Text style={{ color: c.textMuted, fontSize: 12 }}>{a.subject}</Text>
          </View>
          <Badge label={`${a.obtained} / ${a.max}`} tone={a.obtained / a.max < 0.5 ? "danger" : "success"} />
        </Card>
      ))}

      <SectionTitle title="Course & Scheme History" />
      {data?.course_history?.map((ch: any) => (
        <Card key={ch.code} style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: "800", color: c.primary, fontSize: 12 }}>{ch.code} • {ch.scheme}</Text>
            <Text style={{ fontWeight: "700", color: c.text, fontSize: 14 }}>{ch.title}</Text>
          </View>
          <Badge label={ch.grade} tone={ch.status === "passed" ? "success" : "primary"} />
        </Card>
      ))}

      <View style={{ gap: 10, marginTop: 8 }}>
        <PrimaryButton
          label={`Switch to ${theme === "light" ? "Dark" : "Light"} Mode`}
          variant="outline"
          onPress={toggleTheme}
        />
        <PrimaryButton
          label="Sign Out"
          variant="accent"
          onPress={async () => {
            await clearSession();
            router.replace("/(auth)/welcome");
          }}
        />
      </View>
    </Screen>
  );
}
