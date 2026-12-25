import { useQuery } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React from "react";
import { ActivityIndicator, Linking, Pressable, Text, View } from "react-native";
import { ComparisonBarChart, DonutProgressRing, TrendLineChart } from "../../src/components/charts";
import { Badge, Card, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

export default function StudentDashboard() {
  const c = usePalette();
  const router = useRouter();

  const { data, isLoading } = useQuery({
    queryKey: ["demo-student-analytics"],
    queryFn: async () => (await api.get("/demo/student/analytics")).data,
  });

  if (isLoading || !data) {
    return (
      <Screen>
        <ActivityIndicator size="large" color={c.primary} style={{ marginTop: 40 }} />
      </Screen>
    );
  }

  const st = data.student;
  const pct = Math.round((st.credits_earned / st.credits_required) * 100);

  return (
    <Screen>
      {/* Top Bar with 1-Tap Role Switch */}
      <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
        <Badge label="SAMPLE DATA • 100 Students / 4 Secs" tone="warning" />
        <Pressable
          onPress={() => router.replace("/(faculty)/dashboard")}
          style={{
            backgroundColor: c.primary + "18",
            paddingHorizontal: 10,
            paddingVertical: 5,
            borderRadius: 999,
            borderWidth: 1,
            borderColor: c.primary,
          }}
        >
          <Text style={{ color: c.primary, fontSize: 11, fontWeight: "800" }}>Switch to Faculty →</Text>
        </Pressable>
      </View>

      {/* Hero Navy Card */}
      <Card style={{ backgroundColor: c.navy, borderColor: c.navy, gap: 14 }}>
        <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <View style={{ flex: 1, gap: 4, paddingRight: 10 }}>
            <Text style={{ color: "#2DD4BF", fontSize: 11, fontWeight: "800", letterSpacing: 0.6 }}>
              ADITYA UNIVERSITY • B.TECH R24
            </Text>
            <Text style={{ color: "#FFFFFF", fontSize: 23, fontWeight: "900" }}>{st.name}</Text>
            <Text style={{ color: "#CBD5E1", fontSize: 12 }}>
              {st.roll} • Section {st.section} • Sem {st.semester}
            </Text>
            <View style={{ flexDirection: "row", gap: 8, marginTop: 6 }}>
              <View style={{ backgroundColor: "#1E3A5F", paddingHorizontal: 10, paddingVertical: 5, borderRadius: 8 }}>
                <Text style={{ color: "#FFFFFF", fontSize: 12, fontWeight: "800" }}>CGPA {st.cgpa}</Text>
              </View>
              <View style={{ backgroundColor: "#1E3A5F", paddingHorizontal: 10, paddingVertical: 5, borderRadius: 8 }}>
                <Text style={{ color: "#2DD4BF", fontSize: 12, fontWeight: "800" }}>
                  {st.credits_earned}/{st.credits_required} Cr
                </Text>
              </View>
            </View>
          </View>
          <DonutProgressRing percent={pct} label={`${pct}%`} sublabel="Credits" />
        </View>
      </Card>

      {/* Closed Learning Loop Stepper */}
      <Card style={{ gap: 8 }}>
        <Text style={{ fontSize: 13, fontWeight: "800", color: c.text }}>Closed Academic Learning Loop</Text>
        <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 6 }}>
          {data.learning_loop.map((l: any, i: number) => (
            <View
              key={l.step}
              style={{
                paddingHorizontal: 9,
                paddingVertical: 5,
                borderRadius: 999,
                backgroundColor:
                  l.status === "done"
                    ? c.success + "1A"
                    : l.status === "active"
                    ? c.primary + "22"
                    : c.surfaceAlt,
                borderWidth: l.status === "active" ? 1 : 0,
                borderColor: c.primary,
              }}
            >
              <Text
                style={{
                  fontSize: 11,
                  fontWeight: "700",
                  color: l.status === "done" ? c.success : l.status === "active" ? c.primary : c.textMuted,
                }}
              >
                {i + 1}. {l.step}
              </Text>
            </View>
          ))}
        </View>
      </Card>

      {/* Subject-Wise Performance Bar Chart */}
      <Card style={{ gap: 10 }}>
        <SectionTitle
          title="Subject-Wise Performance"
          subtitle="Deterministic analytics • Tap any bar to inspect"
        />
        <ComparisonBarChart
          items={data.subject_performance}
          labelKey="title"
          primaryKey="score"
          secondaryKey="class_avg"
          primaryLabel="Your Score"
          secondaryLabel="Class Avg"
        />
      </Card>

      {/* Progress Tracking Trend */}
      <Card style={{ gap: 8 }}>
        <SectionTitle title="Mastery Progress Trend" subtitle="Updates live after every targeted quiz" />
        <TrendLineChart data={data.progress_trend} />
      </Card>

      {/* Weak Topics + Concept Mistake Analysis */}
      <SectionTitle title="Concept-Level Mistake Analysis" subtitle="Why marks dropped & prerequisite links" />
      {data.concept_mistakes.map((m: any) => (
        <Card key={m.concept} style={{ gap: 6 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <Text style={{ fontSize: 15, fontWeight: "800", color: c.text, flex: 1 }}>{m.concept}</Text>
            <Badge
              label={`${m.error_rate}% err`}
              tone={m.error_rate >= 55 ? "danger" : m.error_rate >= 40 ? "warning" : "accent"}
            />
          </View>
          <Text style={{ fontSize: 12, color: c.primary, fontWeight: "700" }}>
            {m.subject} • Repeated {m.repeat_count}× • Prereq: {m.prerequisite}
          </Text>
          <Text style={{ fontSize: 13, color: c.textMuted }}>{m.mistake}</Text>
        </Card>
      ))}

      {/* Personalized Resources */}
      <SectionTitle title="Personalized Learning Resources" subtitle="Matched directly to your weak topics" />
      {data.resources.map((r: any, idx: number) => (
        <Pressable
          key={idx}
          onPress={() => {
            if (r.url) Linking.openURL(r.url);
          }}
        >
          <Card style={{ gap: 4 }}>
            <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
              <Badge label={r.concept} tone="accent" />
              <Text style={{ fontSize: 11, fontWeight: "700", color: c.textMuted, textTransform: "uppercase" }}>
                {r.type} • {r.duration}
              </Text>
            </View>
            <Text style={{ fontSize: 14, fontWeight: "700", color: c.text }}>{r.title}</Text>
          </Card>
        </Pressable>
      ))}

      {/* Quick Action Buttons */}
      <View style={{ flexDirection: "row", gap: 10 }}>
        <Pressable
          onPress={() => router.push("/(student)/profile")}
          style={{ flex: 1, backgroundColor: c.primary, padding: 14, borderRadius: 14, alignItems: "center" }}
        >
          <Text style={{ color: "#FFF", fontWeight: "800", fontSize: 14 }}>Take Targeted Quiz</Text>
        </Pressable>
        <Pressable
          onPress={() => router.push("/(student)/companion")}
          style={{ flex: 1, backgroundColor: c.accent, padding: 14, borderRadius: 14, alignItems: "center" }}
        >
          <Text style={{ color: "#FFF", fontWeight: "800", fontSize: 14 }}>Ask AI Tutor</Text>
        </Pressable>
      </View>
    </Screen>
  );
}
